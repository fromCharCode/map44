"""Spaltprobe: sucht in einem fertigen Modell (GLB) nach Ritzen, durch die der Himmel oder das Hohle hinter der Wand zu sehen ist.

Typische Funde: Laibungen, die erst hinter der Wandfläche beginnen, offene Traufen, Gebälke ohne Unterseite, stumpf gestoßene Bögen.
Rechnet ohne Grafikkarte und ohne Godot, wenige Sekunden je Modell. Braucht numpy und Pillow.

    spaltprobe.py modell.glb bild.png                               acht Blicke rundum und acht steile Blicke von unten
    spaltprobe.py modell.glb bild.png x,z,gier,neigung,höhe,fov …   eigene Blicke in Modellkoordinaten (Winkel in Grad, Gier 0 = nach -z)

Schalter: --ohne grob,weit,kollision   Netze mit diesen Namensanfängen weglassen (Vorgabe siehe OHNE)
          --boden 0.0                  Geländehöhe im Modell, Vorgabe ist die Höhe 0
          --einseitig Glas,Rahmen      Werkstoffe, die das Spiel nur von vorn zeichnet
Im Bild ist die Nähe hell, Himmel blau, ein Fund rot. Harmlos sind einzelne Punkte sowie Docken, Gitter und
Lücken zwischen Figurengliedern, dort sieht man zu Recht hindurch. Verdächtig sind Linien an Fenstern, Traufen, Bögen und Gesimsen.
"""
import json
import math
import struct
import sys

import numpy as np
from PIL import Image

OHNE = 'grob,weit,fern,kollision,Kollision,schatten'
BB, HH = 1280, 720
TYP = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}
ZAHL = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def drehung(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def lade(pfad, ohne=()):
    """Dreiecke in Modellkoordinaten: [(Netz, Werkstoff, n x 3 x 3)]"""
    b = open(pfad, 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    J = json.loads(b[20:20 + n])
    B = memoryview(b)[28 + n:]

    def feld(i):
        a = J['accessors'][i]
        v = J['bufferViews'][a['bufferView']]
        c = ZAHL[a['type']]
        g = np.dtype(TYP[a['componentType']])
        o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        s = v.get('byteStride', g.itemsize * c)
        if s == g.itemsize * c:
            return np.frombuffer(B, g, a['count'] * c, o).reshape(-1, c)
        return np.lib.stride_tricks.as_strided(np.frombuffer(B, g, (a['count'] - 1) * s // g.itemsize + c, o), (a['count'], c), (s, g.itemsize))
    aus = []

    def geh(i, M):
        k = J['nodes'][i]
        if 'matrix' in k:
            L = np.array(k['matrix'], float).reshape(4, 4).T
        else:
            L = np.eye(4)
            L[:3, :3] = drehung(k.get('rotation', [0, 0, 0, 1])) * np.array(k.get('scale', [1, 1, 1]), float)
            L[:3, 3] = k.get('translation', [0, 0, 0])
        M = M @ L
        name = k.get('name', '?')
        if 'mesh' in k and not name.startswith(tuple(ohne)):
            for p in J['meshes'][k['mesh']]['primitives']:
                if p.get('mode', 4) != 4:
                    continue
                P = feld(p['attributes']['POSITION']).astype(float) @ M[:3, :3].T + M[:3, 3]
                I = feld(p['indices']).ravel().astype(int) if 'indices' in p else np.arange(len(P))
                aus.append((name, J['materials'][p['material']].get('name', '-') if 'material' in p else '-', P[I.reshape(-1, 3)]))
        for c in k.get('children', []):
            geh(c, M)
    for i in J['scenes'][J.get('scene', 0)]['nodes']:
        geh(i, np.eye(4))
    return aus


def puffer(T, cam, zwei):
    """Tiefenpuffer (Kehrwert der Tiefe, 0 = Himmel); zwei = Dreieck wird von beiden Seiten gezeichnet"""
    x, z, gier, neig, h, fov = cam
    y, p = math.radians(gier), math.radians(neig)
    f = np.array([-math.sin(y) * math.cos(p), math.sin(p), -math.cos(y) * math.cos(p)])
    r = np.array([math.cos(y), 0, -math.sin(y)])
    u = np.cross(r, f)
    br = HH / 2 / math.tan(math.radians(fov / 2))
    P = T.reshape(-1, 3) - np.array([x, h, z])
    a, b, t = ((P @ q).reshape(-1, 3) for q in (r, u, f))
    k = (t > .15).all(1)
    a, b, t, zwei = a[k], b[k], t[k], zwei[k]
    X, Y = BB / 2 + a / t * br, HH / 2 - b / t * br
    F = (X[:, 1] - X[:, 0]) * (Y[:, 2] - Y[:, 0]) - (X[:, 2] - X[:, 0]) * (Y[:, 1] - Y[:, 0])
    k = ((F < -1e-9) | (zwei & (F > 1e-9))) & (X.max(1) > 0) & (X.min(1) < BB) & (Y.max(1) > 0) & (Y.min(1) < HH)
    X, Y, t, F = X[k], Y[k], 1 / t[k], F[k]
    Z = np.zeros(BB * HH)
    x0, x1 = (np.clip(q, 0, BB - 1).astype(int) for q in (np.floor(X.min(1) - .5), np.ceil(X.max(1) - .5)))
    y0, y1 = (np.clip(q, 0, HH - 1).astype(int) for q in (np.floor(Y.min(1) - .5), np.ceil(Y.max(1) - .5)))
    w = x1 - x0 + 1
    n = w * (y1 - y0 + 1)
    # Dreiecke nach Kastengröße bündeln, damit alles in Feldern gerechnet wird
    o = np.argsort(n)
    c = np.cumsum(n[o])
    s = 0
    while s < len(o):
        e = max(s + 1, int(np.searchsorted(c, (c[s - 1] if s else 0) + 4_000_000)))
        m = n[o[s:e]]
        i = np.repeat(o[s:e], m)
        q = np.arange(len(i)) - np.repeat(np.r_[0, np.cumsum(m)[:-1]], m)
        px, py = x0[i] + q % w[i], y0[i] + q // w[i]
        g = [((X[i, l] - X[i, j]) * (py + .5 - Y[i, j]) - (Y[i, l] - Y[i, j]) * (px + .5 - X[i, j])) / F[i] for j, l in ((1, 2), (2, 0), (0, 1))]
        d = (g[0] >= -1e-6) & (g[1] >= -1e-6) & (g[2] >= -1e-6)
        np.maximum.at(Z, (py * BB + px)[d], (g[0] * t[i, 0] + g[1] * t[i, 1] + g[2] * t[i, 2])[d])
        s = e
    return Z.reshape(HH, BB)


def weiten(M, r):
    M = M.copy()
    for ax in (0, 1):
        q = M.copy()
        for k in range(1, r + 1):
            q |= np.roll(M, k, ax) | np.roll(M, -k, ax)
        M = q
    return M


def loecher(Z, weite=45.0):
    """schmale Stellen, an denen beidseits Nahes liegt und dazwischen mindestens das Zweieinhalbfache der Entfernung oder nichts"""
    H = np.zeros(Z.shape, bool)
    fern = np.zeros(Z.shape, bool)
    for ax in (0, 1):
        l, r = (np.max([np.roll(Z, s * k, ax) for k in (1, 2, 3, 4)], 0) for s in (1, -1))
        m = np.minimum(l, r)
        H |= (Z < m / 2.5) & (m > 1 / weite) & (np.maximum(l, r) < m * 1.12)
        fern |= Z < np.maximum(l, r) / 2.5
    # An Umrissen gegen den freien Himmel sind Einschnitte natürlich: Was an eine breite ferne Fläche grenzt, zählt nicht
    him = Z < 1e-9
    breit = weiten(~weiten(~him, 3), 5)
    H &= ~breit
    H[:5] = H[-5:] = False
    H[:, :5] = H[:, -5:] = False
    return H


def rundum(A, boden):
    """acht Blicke aus 14 m Abstand vom Umriss und acht steile aus 5 m"""
    m = A.reshape(-1, 3)
    m = m[m[:, 1] > boden + .5][:, [0, 2]]
    c = (m.min(0) + m.max(0)) / 2
    aus = []
    for ab, neig, fov in ((14.0, 22.0, 70.0), (5.0, 48.0, 75.0)):
        for i in range(8):
            w = 2 * math.pi * (i + (.5 if ab < 10 else 0)) / 8
            d = np.array([math.cos(w), math.sin(w)])
            # Standpunkt: äußerster Punkt in einem schmalen Streifen dieser Richtung, dazu der Abstand
            q = m - c
            k = np.abs(q @ np.array([-d[1], d[0]])) < 1.5
            r = (q[k] @ d).max() if k.any() else 0
            x, z = c + d * (max(r, 0) + ab)
            aus.append((x, z, math.degrees(math.atan2(d[0], d[1])), neig, boden + 1.7, fov))
    return aus


def main(arg):
    opt = {'ohne': OHNE, 'boden': '0.0', 'einseitig': ''}
    frei = []
    i = 0
    while i < len(arg):
        if arg[i].startswith('--') and arg[i][2:] in opt:
            opt[arg[i][2:]] = arg[i + 1]
            i += 2
        else:
            frei.append(arg[i])
            i += 1
    if len(frei) < 2:
        print(__doc__)
        return 2
    ein = set(opt['einseitig'].split(','))
    N = lade(frei[0], [q for q in opt['ohne'].split(',') if q])
    A = np.concatenate([q[2] for q in N])
    zwei = np.concatenate([np.full(len(q[2]), q[1] not in ein) for q in N])
    boden = float(opt['boden'])
    K = [tuple(map(float, q.split(','))) for q in frei[2:]] or rundum(A, boden)
    print('%d Dreiecke in %d Netzen' % (len(A), len(N)))
    B = []
    for c in K:
        Z = puffer(A, c, zwei)
        H = loecher(Z)
        g = weiten(H, 2)
        im = np.repeat((60 + 160 * np.clip(Z / max(np.percentile(Z[Z > 0], 95) if (Z > 0).any() else 1, 1e-6), 0, 1) ** .5)[..., None], 3, 2)
        im[Z == 0] = (120, 150, 200)
        im[g] = (255, 40, 40)
        B.append(Image.fromarray(im.astype(np.uint8)).resize((BB // 2, HH // 2) if len(K) > 1 else (BB, HH)))
        print('Blick %2d  %s  Fundpunkte %d' % (len(B), ','.join('%.2f' % q for q in c), H.sum()))
    sp = min(4, len(B))
    W = Image.new('RGB', (B[0].width * sp, B[0].height * ((len(B) + sp - 1) // sp)))
    for i, b in enumerate(B):
        W.paste(b, (b.width * (i % sp), b.height * (i // sp)))
    W.save(frei[1])
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
