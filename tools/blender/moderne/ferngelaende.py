"""Elbhang und Schönfelder Hochland als grobes Ferngelände: der Boden unter dem Fernsehturm, wenn seine Kachel nicht geladen ist.

  python3 tools/blender/moderne/ferngelaende.py <Kachelordner> [Ziel.glb]

Liest nur Geländehöhen, Bewuchs, Bäume, Gebäude und Gewässer der Karte. Je Kachel ein Netz mit 50 m Weite, die Höhe enthält die
Baumkronen, weil am Horizont die Baumkante steht und nicht der Boden. Farben linear nach Flächenanteilen in den Eckpunkten,
Kanal A = Wasseranteil,
UV = Anteil bebauter Fläche und Wald. Rechnet ohne Blender.
"""
import json
import os
import struct
import sys
import numpy as np
from PIL import Image, ImageDraw

HIER = os.path.dirname(os.path.abspath(__file__))
KACHELN = {5660: (416, 418, 420), 5658: (414, 416, 418, 420, 422, 424), 5656: (414, 416, 418, 420, 422, 424),
           5654: (416, 418, 420, 422, 424), 5652: (418, 420, 422, 424), 5650: (420, 422, 424)}
WEITE, N = 50.0, 40
PX = 10.0                               # Rasterweite der Flächenanteile

WALD = np.array([.030, .050, .017])
WIESE = np.array([.095, .125, .045])
ACKER = np.array([.150, .135, .080])
DACH = np.array([.200, .105, .070])
GRAU = np.array([.170, .165, .155])
WASSER = np.array([.020, .028, .026])


def ecke(k):
    a, b = map(int, k.split('_'))
    return a * 1000 - 411000, -(b * 1000 - 5656200) - 2000


def main(quelle, ziel):
    K = [f'{a}_{b}' for b, A in KACHELN.items() for a in A if os.path.exists(f'{quelle}/{a}_{b}/terrain.f32')]
    E = [ecke(k) for k in K]
    x0, z0 = min(e[0] for e in E), min(e[1] for e in E)
    nx, nz = (int((max(e[i] for e in E) + 2000 - o) / WEITE) + 1 for i, o in ((0, x0), (1, z0)))
    f = int(WEITE / PX)
    H = np.full((nz, nx), np.nan)
    R = {n: np.zeros(((nz - 1) * f, (nx - 1) * f), np.float32) for n in ('wald', 'wiese', 'haus', 'wasser')}
    krone, hausdach = np.zeros((nz, nx)), np.zeros((nz, nx))
    for k, (ex, ez) in zip(K, E):
        d = f'{quelle}/{k}/'
        h = np.fromfile(d + 'terrain.f32', np.float32).reshape(2000, 2000)
        i, j = int((ez - z0) / WEITE), int((ex - x0) / WEITE)
        s = int(WEITE)
        # Mittel um den Eckpunkt, damit kein Graben oder Damm zufällig die ganze Masche verschiebt
        for a in range(N + 1):
            for b in range(N + 1):
                za, xb = min(a * s, 1999), min(b * s, 1999)
                v = float(h[max(0, za - 6):za + 7, max(0, xb - 6):xb + 7].mean())
                H[i + a, j + b] = v if np.isnan(H[i + a, j + b]) else (H[i + a, j + b] + v) / 2
        m = int(2000 / PX)
        ii, jj = i * f, j * f
        c = np.asarray(Image.open(d + 'cover.png').convert('RGB').resize((m, m), Image.BOX), np.float32) / 255
        R['wiese'][ii:ii + m, jj:jj + m], R['wald'][ii:ii + m, jj:jj + m] = c[..., 0], c[..., 1]
        city = json.load(open(d + 'city.json'))
        for n, ringe in (('haus', [q['rings'][0] for q in city['buildings']]), ('wasser', [q['rings'][0] for q in city['water']])):
            im = Image.new('L', (m * 2, m * 2))
            dr = ImageDraw.Draw(im)
            for r in ringe:
                if len(r) > 2:
                    dr.polygon([((p[0] - ex) / PX * 2, (p[1] - ez) / PX * 2) for p in r], fill=255)
            R[n][ii:ii + m, jj:jj + m] = np.asarray(im.resize((m, m), Image.BOX), np.float32) / 255
        t = np.array([q[:4] for q in city['trees']], float).reshape(-1, 4)
        a, b = np.round((t[:, 1] - z0) / WEITE).astype(int), np.round((t[:, 0] - x0) / WEITE).astype(int)
        ok = (a >= 0) & (a < nz) & (b >= 0) & (b < nx)
        L = {}
        for p, q, hh in zip(a[ok], b[ok], t[ok, 3]):
            L.setdefault((p, q), []).append(hh)
        for (p, q), v in L.items():
            krone[p, q] = max(krone[p, q], np.percentile(v, 75) * min(1.0, len(v) / 14.0) ** .5)
        for q in city['buildings']:
            r = q['rings'][0]
            p, b_ = int(round((r[0][1] - z0) / WEITE)), int(round((r[0][0] - x0) / WEITE))
            if 0 <= p < nz and 0 <= b_ < nx:
                hausdach[p, b_] = max(hausdach[p, b_], min(q['eave'], 25.0) * .5)
    # Flächenanteile um jeden Eckpunkt
    A = {}
    for n, r in R.items():
        g = np.zeros((nz, nx))
        w = np.zeros((nz, nx))
        rr = r.reshape(nz - 1, f, nx - 1, f).mean((1, 3))
        for da in (0, 1):
            for db in (0, 1):
                g[da:nz - 1 + da, db:nx - 1 + db] += rr
                w[da:nz - 1 + da, db:nx - 1 + db] += 1
        A[n] = g / w
    wald = np.clip(A['wald'] + np.clip(krone / 40, 0, .5), 0, 1)
    hoch = np.where(np.isnan(H), 0, H) + np.maximum(krone * np.clip(wald * 1.4, .35, 1), hausdach) * (A['wasser'] < .3)
    haus = np.clip(A['haus'] * 1.6, 0, 1)
    grund = WIESE * A['wiese'][..., None] + ACKER * (1 - A['wiese'][..., None])
    bebaut = np.clip(haus * 2.2, 0, 1)[..., None]
    grund = grund * (1 - bebaut) + (DACH * .55 + GRAU * .45) * bebaut
    farbe = grund * (1 - wald[..., None]) + WALD * wald[..., None]
    wa = np.clip(A['wasser'] * 1.5 - .25, 0, 1)
    farbe = farbe * (1 - wa[..., None]) + WASSER * wa[..., None]
    gz, gx = np.gradient(hoch, WEITE)
    nrm = np.stack([-gx, np.ones_like(gx), -gz], -1)
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    lampen = {}
    for k, (ex, ez) in zip(K, E):
        # Laternen als Punkte knapp über dem Netz, nur wo Häuser stehen: Im Wald verdecken die Kronen das Licht
        L = np.array([q[:3] for q in json.load(open(f'{quelle}/{k}/city.json'))['lamps']], float).reshape(-1, 3)
        u, v = (L[:, 0] - x0) / WEITE, (L[:, 1] - z0) / WEITE
        a, b = np.clip(v.astype(int), 0, nz - 2), np.clip(u.astype(int), 0, nx - 2)
        fu, fv = u - b, v - a
        y = hoch[a, b] * (1 - fu) * (1 - fv) + hoch[a, b + 1] * fu * (1 - fv) + hoch[a + 1, b] * (1 - fu) * fv + hoch[a + 1, b + 1] * fu * fv
        ok = bebaut[a, b, 0] > .12
        lampen['l_' + k] = ((ex + 1000, ez + 1000), np.stack([L[:, 0] - ex - 1000, np.maximum(y + 2.0, L[:, 2] + 6.0), L[:, 1] - ez - 1000], -1)[ok])
    netze = {}
    for k, (ex, ez) in zip(K, E):
        i, j = int((ez - z0) / WEITE), int((ex - x0) / WEITE)
        s = np.s_[i:i + N + 1, j:j + N + 1]
        Z, X = np.meshgrid(np.arange(N + 1) * WEITE - 1000, np.arange(N + 1) * WEITE - 1000, indexing='ij')
        V = np.stack([X, hoch[s], Z], -1)
        a, b = np.meshgrid(np.arange(N), np.arange(N), indexing='ij')
        q = (a * (N + 1) + b).ravel()
        w = N + 1
        F = np.concatenate([np.stack([q, q + w, q + w + 1], 1), np.stack([q, q + w + 1, q + 1], 1)])
        # Farben liegen als Wurzel in den 8 Bit, der Shader quadriert: sonst fehlten dem dunklen Wald die Stufen
        C = np.concatenate([np.sqrt(farbe[s]), wa[s][..., None]], -1)
        netze['t_' + k] = ((ex + 1000, ez + 1000), V.reshape(-1, 3), nrm[s].reshape(-1, 3), C.reshape(-1, 4), F, np.stack([bebaut[s][..., 0] * (1 - wald[s] * .7), wald[s]], -1).reshape(-1, 2))
    schreibe(ziel, netze, lampen)
    print(f'{len(K)} Kacheln, {sum(len(v[4]) for v in netze.values())} Dreiecke, {sum(len(v[1]) for v in lampen.values())} Laternen, {os.path.getsize(ziel) / 1e6:.2f} MB, Höhe {np.nanmin(hoch):.0f} bis {np.nanmax(hoch):.0f}')
    return netze


def schreibe(ziel, netze, lampen):
    buf, views, accs, js_m, nodes = bytearray(), [], [], [], []

    def acc(a, ct, ty, target, norm=False):
        while len(buf) % 4:
            buf.append(0)
        views.append({"buffer": 0, "byteOffset": len(buf), "byteLength": a.nbytes, "target": target})
        buf.extend(a.tobytes())
        d = {"bufferView": len(views) - 1, "componentType": ct, "count": a.size if ty == 'SCALAR' else len(a), "type": ty}
        if norm:
            d["normalized"] = True
        if ty == 'VEC3' and ct == 5126:
            d["min"], d["max"] = a.min(0).tolist(), a.max(0).tolist()
        accs.append(d)
        return len(accs) - 1
    for nm, ((x, z), V, Nr, C, F, U) in netze.items():
        at = {"POSITION": acc(V.astype(np.float32), 5126, 'VEC3', 34962), "NORMAL": acc(Nr.astype(np.float32), 5126, 'VEC3', 34962),
              "TEXCOORD_0": acc(U.astype(np.float32), 5126, 'VEC2', 34962),
              "COLOR_0": acc(np.clip(np.round(C * 255), 0, 255).astype(np.uint8), 5121, 'VEC4', 34962, True)}
        js_m.append({"name": nm, "primitives": [{"attributes": at, "indices": acc(F.astype(np.uint16).ravel(), 5123, 'SCALAR', 34963), "material": 0}]})
        nodes.append({"name": nm, "mesh": len(js_m) - 1, "translation": [float(x), 0.0, float(z)]})
    for nm, ((x, z), V) in lampen.items():
        if len(V):
            js_m.append({"name": nm, "primitives": [{"mode": 0, "attributes": {"POSITION": acc(V.astype(np.float32), 5126, 'VEC3', 34962)}, "material": 0}]})
            nodes.append({"name": nm, "mesh": len(js_m) - 1, "translation": [float(x), 0.0, float(z)]})
    js = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": list(range(len(nodes)))}], "nodes": nodes, "meshes": js_m,
          "materials": [{"name": "FernGelaende"}], "accessors": accs, "bufferViews": views, "buffers": [{"byteLength": len(buf)}]}
    j = json.dumps(js, separators=(',', ':')).encode()
    j += b' ' * (-len(j) % 4)
    while len(buf) % 4:
        buf.append(0)
    with open(ziel, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 20 + len(j) + 8 + len(buf)))
        f.write(struct.pack('<II', len(j), 0x4E4F534A) + j)
        f.write(struct.pack('<II', len(buf), 0x004E4942) + bytes(buf))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else os.path.join(HIER, '..', '..', '..', 'godot', 'assets', 'models', 'moderne', 'ferngelaende.glb'))
