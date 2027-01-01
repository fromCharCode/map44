"""Grenzen der Elbe für das selbst gesteuerte Schiff: Ufer links und rechts alle 10 m und die Öffnungen der Brücken.
Aufruf: python3 ufer.py <datenordner> <fahrrinne.json> <ziel.json> (braucht numpy). Koordinaten s, n wie in fahrrinne.py.
Brücken: Lage, Mitte und halbe lichte Breite der Schiffsöffnung, halbe Länge der Pfeiler längs des Flusses."""
import json, os, sys
import numpy as np
D = sys.argv[1].rstrip('/') + '/'; R = json.load(open(sys.argv[2])); E0, N0 = 411000.0, 5656200.0
A = np.array(R['achse']); s0, ds = R['s0'], R['ds']; sf = np.arange(s0, s0 + ds * (len(A) - 1) + .1, 10.0); g = s0 + ds * np.arange(len(A))
Q = np.stack([np.interp(sf, g, A[:, 0]), np.interp(sf, g, A[:, 1])], 1); T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1)
key = lambda x, z: '%d_%d' % (int((x + E0) // 2000) * 2, int((N0 - z) // 2000) * 2)
seg = []
for k in sorted({key(p[0] + dx, p[1] + dz) for p in Q[::5] for dx in (-90, 0, 90) for dz in (-90, 0, 90)}):
    if not os.path.exists(D + 'tiles/' + k): continue
    edge = {}                                                     # Uferkanten: ohne Kachelränder und ohne Stöße zwischen Wasserflächen
    for q in json.load(open(D + 'tiles/' + k + '/city.json'))['water']:
        for r in q['rings']:
            for a, b in zip(r, r[1:] + r[:1]):
                if a != b: edge.setdefault(tuple(sorted(((round(a[0] * 20), round(a[1] * 20)), (round(b[0] * 20), round(b[1] * 20))))), []).append((a, b))
    rand = lambda u, v, o: abs(u - v) < .02 and min(abs((u - o) % 2000 - .5), abs((u - o) % 2000 - 1999.5)) < .03
    seg += [(*l[0][0], *l[0][1]) for l in edge.values() if len(l) == 1 and not rand(l[0][0][0], l[0][1][0], 1000) and not rand(l[0][0][1], l[0][1][1], 200)]
seg = np.array(seg); li, re = np.full(len(sf), -60.0), np.full(len(sf), 60.0)
for i in range(len(sf)):
    a, b = seg[:, :2] - Q[i], seg[:, 2:] - Q[i]; ta, tb = a @ T[i], b @ T[i]; m = (ta * tb <= 0) & (ta != tb)
    if m.any():
        f = ta[m] / (ta[m] - tb[m]); x = (a[m] @ N[i]) * (1 - f) + (b[m] @ N[i]) * f; x = x[abs(x) < 140]
        if (x > 5).any(): re[i] = x[x > 5].min()
        if (x < -5).any(): li[i] = x[x < -5].max()
# Buhnen und Slipanlagen: die engste Stelle im Umkreis von 10 m zählt
li = np.maximum(li, np.maximum(np.r_[li[1:], li[-1]], np.r_[li[0], li[:-1]])); re = np.minimum(re, np.minimum(np.r_[re[1:], re[-1]], np.r_[re[0], re[:-1]]))
# Name, s, Mitte, halbe Breite der Schiffsöffnung, halbe Länge der Pfeiler; gemessen im Spiel mit scripts/dev/dampfer_test.gd (Schritt „pfeiler“)
BRUECKEN = [('Niederwartha', 6902, -2.7, 28.5, 14), ('Autobahnbrücke', 13540, 0, 40, 18), ('Flügelwegbrücke', 15363, 0, 40, 14), ('Marienbrücke', 20070, 3, 11, 48), ('Augustusbrücke', 20965, -7, 18, 17), ('Königin-Carola-Brücke', None, None, 26, 17),
            ('Albertbrücke', 22145, 0, 14, 13), ('Waldschlößchenbrücke', 23919, 0, 60, 14), ('Blaues Wunder', 26788, 5, 50, 7)]
C = np.array([1183.93, -439.30]); i = ((Q - C) ** 2).sum(1).argmin(); c = float(sf[i] + (C - Q[i]) @ T[i]), float((C - Q[i]) @ N[i]); print('Carolabrücke', c)
br = [dict(name=n, s=round(c[0], 1) if s is None else s, mitte=round(c[1], 1) if m is None else m, halb=h, lang=l) for n, s, m, h, l in BRUECKEN]
json.dump(dict(s0=float(s0), ds=10.0, links=[round(float(x), 1) for x in li], rechts=[round(float(x), 1) for x in re], oeffnungen=br), open(sys.argv[3], 'w'), separators=(',', ':'), ensure_ascii=False)
for k, l in R['liegeplaetze'].items():
    i = int((l['s'] - s0) / 10); print(k, 'n %.0f, Ufer %.0f..%.0f' % (l['n'], li[i], re[i]), end=' | ')
for b in br: i = int((b['s'] - s0) / 10); print('\n', b, 'Ufer %.0f..%.0f' % (li[i], re[i]), end='')
