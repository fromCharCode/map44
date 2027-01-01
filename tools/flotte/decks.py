"""Begehbare Decks der Weißen Flotte: aus den feinen Schiffsnetzen je Säule von 10 cm die Standhöhen bestimmen (Kopffreiheit,
Abstand zu Wänden, Bänken und Reling), zu Decks zusammenfassen und durch Türen und Treppen verbinden.
Aufruf: python3 decks.py <ordner mit glb und json> <ziel.json> [ordner für Kontrollbilder] (braucht numpy, für Bilder Pillow)
Koordinaten im Spielmodell: x = Steuerbord, y = Höhe über Wasser, z = achtern (Bug bei -L/2). t = Meter ab Vorsteven.
Je Schiff: x0, z0, nx, nz, lagen und zwei gepackte Bytefelder: hoehe (5 cm, 0 = nicht begehbar) und deck (Nummer des Decks)."""
import base64, json, os, struct, sys, zlib
import numpy as np

C, DZ, R, HOCH, STUFE = .1, .05, .24, 1.72, .42
SCHIFFE = ['wehlen', 'diesbar', 'meissen', 'pillnitz', 'krippen', 'rathen', 'pirna', 'dresden', 'leipzig', 'august', 'cosel']
# Treppen, die im Netz stehen: Fuß und Kopf (t, y, Höhe) auf festem Deck; sonst führt sie 1,6 m hinter dem Oberdeck hinauf (flotte_alt.py)
TREPPEN = {'dresden': [((61.8, 0, 1.75), (51.7, 0, 3.65))], 'leipzig': [((64.8, 0, 1.9), (54.7, 0, 3.95))]}
# Durchgänge zwischen Decks, die weiter auseinanderliegen: am Achtersalon entlang der Bänke zum Heck
GANG = {'dresden': [((54.6, 0, 1.6), (61.6, 0, 1.75))], 'leipzig': [((57.0, 0, 1.7), (64.5, 0, 1.9))]}
SALON = [((25.4, 4.76, 1.8), (30.2, 4.4, 4.3)), ((25.4, -4.76, 1.8), (30.2, -4.4, 4.3)), ((64.0, 4.75, 3.5), (59.8, 4.4, 6.1)), ((64.0, -4.75, 3.5), (59.8, -4.4, 6.1)), ((38.2, 3.6, 4.3), (41.6, 4.0, 6.1)), ((41.6, 1.6, 6.1), (27.6, 1.6, 6.5))]


def netz(datei):
    b = open(datei, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); b = b[28 + n:]; out = []
    def feld(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); c = {'SCALAR': 1, 'VEC3': 3}[a['type']]
        t = np.dtype({5126: '<f4', 5123: '<u2', 5125: '<u4', 5121: 'u1'}[a['componentType']]); s = v.get('byteStride') or t.itemsize * c
        return np.lib.stride_tricks.as_strided(np.frombuffer(b, 'u1', s * (a['count'] - 1) + t.itemsize * c, o), (a['count'], t.itemsize * c), (s, 1)).copy().view(t)
    for k in j['nodes']:
        if k.get('name') == 'L0':
            for p in j['meshes'][k['mesh']]['primitives']: out.append(feld(p['attributes']['POSITION']).astype(float)[feld(p['indices']).reshape(-1, 3).astype(int)])
    return np.concatenate(out)


def abtasten(T, d=.035):
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); fl = np.linalg.norm(n, axis=1) / 2 + 1e-12
    kl = np.sqrt(np.max(np.stack([((T[:, i] - T[:, (i + 1) % 3]) ** 2).sum(1) for i in range(3)]), 0)); k = np.maximum(np.ceil(fl / (d * d) * 3).astype(int), np.ceil(kl / d).astype(int) * 2) + 1
    idx = np.repeat(np.arange(len(T)), k); r = np.random.default_rng(1).random((len(idx), 2)); m = r.sum(1) > 1; r[m] = 1 - r[m]; A = T[idx]
    return A[:, 0] + (A[:, 1] - A[:, 0]) * r[:, :1] + (A[:, 2] - A[:, 0]) * r[:, 1:], (n[:, 1] / (2 * fl))[idx]


def decks(s, D, bilder=None):
    d = json.load(open(D + s + '.json')); L = d['laenge']; h2 = L / 2; P, up = abtasten(netz(D + s + '.glb')); salon = d['rad'] is None
    x0, z0 = -7.5, float(np.floor(P[:, 2].min()) - .5); NX = 150; NZ = int((P[:, 2].max() - z0) / C) + 8; NY = int(11 / DZ)
    m = (P[:, 1] > .3) & (P[:, 1] < 10.9); P, up = P[m], up[m]; I = [((P[:, 0] - x0) / C).astype(int), ((P[:, 2] - z0) / C).astype(int), (P[:, 1] / DZ).astype(int)]
    V = np.zeros((NX, NZ, NY), bool); V[tuple(I)] = True; B = np.zeros_like(V); g = up > .75; B[tuple(i[g] for i in I)] = True
    W = np.zeros_like(V); rr = 3
    for a in range(-rr, rr + 1):
        for b in range(-rr, rr + 1):
            if (a * a + b * b) * C * C <= R * R + .002: W |= np.roll(np.roll(V, a, 0), b, 1)
    S = np.cumsum(W, 2); lo, hi = int(STUFE / DZ) + 1, int(HOCH / DZ); N = NY - hi - 2; G = B[..., :N] & ((S[..., hi:hi + N] - S[..., lo:lo + N]) == 0)
    # Welche Flächen sind Decks und welche nur Dächer oder Radkästen?
    X = (np.arange(NX) + .5) * C + x0; TT = (np.arange(NZ) + .5) * C + z0 + h2; Y = (np.arange(N) + .5) * DZ; xx, tt, yy = np.meshgrid(X, TT, Y, indexing='ij'); f = d['fuehrer']; o = d.get('oberdeck')
    if salon: E = ((yy > .8) & (yy < np.where(tt > 61, 4.03, 4.6))) | ((yy > 6.0) & (yy < 6.35) & (tt > 40.6) & (tt < 63.2)) | ((abs(tt - f[0] + .6) < 3.4) & (abs(xx) < 3.0) & (yy > 6.2) & (yy < 7.0))
    else:
        E = (yy > .9) & (yy < 2.65); a = o[0] if o else 1e9
        if o: E |= (abs(yy - o[2]) < .16) & (tt > o[0] - .4) & (tt < o[1] + .15) & (abs(xx) < o[3] + .25)
        E |= (abs(yy - f[2]) < .16) & (tt > f[0] - 4.4) & (tt < min(f[0] + 2.2, a + .3)) & (abs(xx) < 6.0)
    if not salon: E &= ~((abs(tt - d['rad'][0]) < 1.0 + R) & (abs(xx) < .95 + R) & (yy < 2.65))      # hier steht die Dampfmaschine (dampfer_maschine.gd)
    G &= E; sp = {}; kn = []
    for a, b, c in np.argwhere(G):
        l = sp.setdefault((a, b), [])
        if l and c - l[-1][0] <= 8: l[-1][0] = c
        else: l.append([c, 0])
    for q, l in sp.items():
        for e in l: e[1] = len(kn); kn.append((q[0], q[1], e[0]))
    par = list(range(len(kn)))
    def fi(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for (a, b), l in sp.items():
        for n in ((a + 1, b), (a, b + 1)):
            for c, i in l:
                for c2, j in sp.get(n, ()):
                    if abs(c - c2) * DZ <= STUFE: par[fi(i)] = fi(j)
    kn = np.array(kn); wz = np.array([fi(i) for i in range(len(kn))]); u, zahl = np.unique(wz, return_counts=True)
    ort = lambda k: np.stack([kn[k, 1] * C + C / 2 + z0 + h2, kn[k, 0] * C + C / 2 + x0, kn[k, 2] * DZ + DZ / 2], -1); O = ort(np.arange(len(kn))); ein = np.array(d['einstieg'], float)
    teile = [(np.flatnonzero(wz == w)) for w, c in zip(u, zahl) if c * C * C > (.10 if np.min(np.hypot(O[wz == w][:, 0] - ein[0], abs(O[wz == w][:, 1]) - ein[1])) < 1.4 else 1.4)]; teile.sort(key=lambda k: -len(k))
    def weg(k):                                                   # Beiboote und die Salondächer vor der Brücke
        q = O[k]; return (abs(q[:, 1]).mean() > 3.2 and len(k) < 760 and np.hypot(q[:, 0] - ein[0], abs(q[:, 1]) - ein[1]).min() > 2) or (not salon and q[:, 2].mean() > 3 and q[:, 0].max() < f[0] - 1)
    teile = [k for k in teile if not weg(k)]
    # Verbindungen: Treppen fest, sonst die kürzesten Lücken zwischen benachbarten Decks, bis alles zusammenhängt
    def kopfwand(p, q):
        for v in np.linspace(.15, .85, 15):
            r = p + (q - p) * v; i, k = int((r[1] - x0) / C), int((r[0] - h2 - z0) / C); c = int((max(p[2], q[2]) + 1.35) / DZ)
            if V[i - 1:i + 2, k - 1:k + 2, c:c + 7].any(): return True
        return False
    tr = [(np.array(a, float), np.array(b, float)) for a, b in (SALON if salon else TREPPEN.get(s, [((o[1] + 1.95, 0, 1.6), (o[1] - .5, 0, o[2]))] if o else []))]; tore = []; gr = list(range(len(teile)))
    def wurzel(a):
        while gr[a] != a: a = gr[a]
        return a
    def nah(p, hoehe=.5):
        be = (9, 0, 0)
        for i, k in enumerate(teile): e = np.hypot(*(O[k][:, :2] - p[:2]).T) + 9 * (abs(O[k][:, 2] - p[2]) > hoehe); j = int(e.argmin()); be = min(be, (float(e[j]), i, int(k[j])))
        return be
    for a, b in tr:
        p, q = nah(a), nah(b)
        if p[0] > 2.5 or q[0] > 2.5 or p[1] == q[1]: print('  ', s, 'Treppe ohne Deck', a, b, p[0], q[0]); continue
        tore.append((O[p[2]], O[q[2]], 'treppe', p[1], q[1])); gr[wurzel(p[1])] = wurzel(q[1])
    for a, b in GANG.get(s, []):
        p, q = nah(np.array(a, float)), nah(np.array(b, float)); tore.append((O[p[2]], O[q[2]], 'tuer', p[1], q[1])); gr[wurzel(p[1])] = wurzel(q[1])
    kand = []
    for i in range(len(teile)):
        for j in range(i):
            A, B_ = O[teile[i]], O[teile[j]]
            if A[:, 0].min() > B_[:, 0].max() + 4 or B_[:, 0].min() > A[:, 0].max() + 4: continue
            be = None
            for k in range(0, len(A), 400):
                D2 = A[k:k + 400, None, :] - B_[None]; w = np.hypot(D2[..., 0], D2[..., 1]) + abs(D2[..., 2]) * .8 + (abs(D2[..., 2]) > 2.6) * 50 + abs(A[k:k + 400, None, 1]) * .02; e = np.unravel_index(w.argmin(), w.shape)
                if be is None or w[e] < be[0]: be = (float(w[e]), A[k + e[0]], B_[e[1]])
            kand.append((be[0] + (2.0 if abs(be[1][2] - be[2][2]) > 1.2 else 0), i, j, be[1], be[2]))
    for w, i, j, p, q in sorted(kand, key=lambda k: k[0]):
        if w > 8 or wurzel(i) == wurzel(j): continue
        gr[wurzel(i)] = wurzel(j); tore.append((p, q, 'treppe' if abs(p[2] - q[2]) > .7 else ('tuer' if kopfwand(p, q) or w > 2 else 'schritt'), i, j))
    e = nah(np.array([ein[0], ein[1], 1.6]), .8); e2 = nah(np.array([ein[0], -ein[1], 1.6]), .8); r = nah(np.array([f[0], f[1], f[2]]), .5); haupt = wurzel(e[1]); da = [i for i in range(len(teile)) if wurzel(i) == haupt]
    while True:                                                   # Nischen zwischen den Tischen, die nirgends hinführen
        ast = [i for i in da if len(teile[i]) < 260 and i not in (e[1], e2[1], r[1]) and sum(i in t[3:] for t in tore) < 2]
        if not ast: break
        da = [i for i in da if i not in ast]; tore = [t for t in tore if t[3] in da and t[4] in da]
    # Niedergang der Besatzung: vom Maschinenraum hinauf zur Brücke, nur auf Tastendruck
    a, b = nah(np.array([f[0] + 2.5, 0, 1.6 if not salon else 1.8])), nah(np.array([f[0] + 2.4, .9 if not salon else 0, f[2] if not salon else 6.45]), .4)
    if a[0] < 3 and b[0] < 3 and a[1] in da and b[1] in da: tore.append((O[a[2]], O[b[2]], 'bruecke', a[1], b[1]))
    else: print('  ', s, 'kein Niedergang', a[0], b[0])
    print('%-9s %d Decks, %.0f m², Einstieg %.2f und %.2f m vom Deck, Ruder %.2f m, verbunden %s' % (s, len(teile), sum(len(teile[i]) for i in da) * C * C, e[0], e2[0], r[0], wurzel(r[1]) == haupt and e2[1] in da))
    lagen = 1; H = np.zeros((4, NX, NZ), 'u1'); K = np.zeros_like(H)
    for n, i in enumerate(da):
        for a, b, c in kn[teile[i]]:
            l = 0
            while H[l, a, b]: l += 1
            H[l, a, b] = c + 1; K[l, a, b] = n + 1; lagen = max(lagen, l + 1)
    pack = lambda a: base64.b64encode(zlib.compress(a[:lagen].tobytes(), 9)).decode(); mod = lambda p: [round(float(p[1]), 2), round(float(p[2]), 2), round(float(p[0] - h2), 2)]
    if bilder:
        from PIL import Image, ImageDraw
        im = np.zeros((2 * NX, NZ, 3), 'u1'); fa = np.random.default_rng(4).integers(90, 255, (len(da) + 1, 3))
        for a in range(2):
            z = (0, 60, 999) if not salon else (0, 80, 999); m = V[..., (20, 85)[a]:(60, 130)[a]].any(2); im[a * NX:(a + 1) * NX][m] = 45
            for l in range(lagen): m = (H[l] > z[a]) & (H[l] <= z[a + 1]); im[a * NX:(a + 1) * NX][m] = fa[K[l][m]]
        im = Image.fromarray(im).resize((NZ * 2, NX * 4), 0); dr = ImageDraw.Draw(im); px = lambda p: ((p[0] - h2 - z0) / C * 2, ((p[1] - x0) / C + (NX if p[2] > (3 if not salon else 4) else 0)) * 2)
        for p, q, art, _i, _j in tore: dr.line([px(p), px(q)], fill={'treppe': (255, 60, 60), 'tuer': (255, 255, 0), 'schritt': (0, 255, 255), 'bruecke': (255, 140, 0)}[art], width=3)
        for p, c in (((ein[0], ein[1], 1), 'white'), ((f[0], f[1], f[2]), 'red')): a, b = px(p); dr.ellipse([a - 5, b - 5, a + 5, b + 5], outline=c, width=2)
        dr.text((4, 4), s, fill='white'); im.save(bilder + '/deck_' + s + '.png')
    return dict(x0=x0, z0=z0, nx=NX, nz=NZ, lagen=lagen, hoehe=pack(H), deck=pack(K), tore=[dict(a=mod(p), b=mod(q), art=art) for p, q, art, _i, _j in tore])


if __name__ == '__main__':
    D = sys.argv[1].rstrip('/') + '/'; aus = {s: decks(s, D, sys.argv[3] if len(sys.argv) > 3 else None) for s in SCHIFFE}
    json.dump(aus, open(sys.argv[2], 'w'), separators=(',', ':')); print(os.path.getsize(sys.argv[2]) // 1024, 'KB')
