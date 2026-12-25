"""Fahrrinne der Weißen Flotte: aus Elbachse, Wasserflächen und Brücken der Kacheldaten je zwei Kurslinien (berg- und talwärts),
Liegeplätze und Wendestellen berechnen. Aufruf: python3 fahrrinne.py <datenordner> <ziel.json> (braucht numpy)
Koordinaten: s = Meter entlang der Elbachse (elbe.json, flussaufwärts), n = Meter quer, positiv zum linken Ufer (Altstadtseite)."""
import json, os, sys
import numpy as np
D, ZIEL = sys.argv[1].rstrip('/') + '/', sys.argv[2]
E0, N0 = 411000.0, 5656200.0
S0, S1, DS = 5000.0, 38800.0, 20.0
# Anlegestege aus OpenStreetMap (man_made=pier): Uferpunkt, Pontonmitte
STEGE = {'1': ((702.5, -371.9), (707.1, -386.5)), '2': ((780.1, -351.1), (782.6, -366.3)), '3': ((841.6, -341.1), (843.5, -356.5)), '4': ((928.3, -334.6), (929.5, -349.5)), '5': ((1023.4, -332.2), (1023.7, -347.2)),
         '6': ((1090.2, -334.2), (1089.1, -350.2)), '7': ((1160.4, -343.2), (1156.2, -363.2)), '9': ((1256.0, -370.8), (1250.9, -383.4)), '10': ((1291.4, -381.7), (1285.9, -395.4)), '11': ((1330.5, -398.3), (1324.3, -411.9)),
         '12': ((1363.4, -417.1), (1357.9, -428.5)), '14': ((1441.1, -458.6), (1434.0, -471.3)), '15': ((1483.6, -481.6), (1474.7, -494.9)), '17': ((1561.0, -530.7), (1553.5, -542.8)), '20': ((1660.0, -594.1), (1651.3, -606.8)),
         'blasewitz': ((5598.1, -24.7), (5635.2, -46.7)), 'loschwitz': ((5690.5, -221.9), (5667.5, -209.2)), 'pillnitz': ((9948.6, 5098.4), (9926.7, 5113.4)), 'pillnitz2': ((9966.1, 5136.6), (9949.9, 5148.9)), 'radebeul': ((-7503.8, -6017.1), (-7505.5, -6001.4))}
# Durchfahrten: Lage der Brücke, Mitte und halbe Breite der Schiffsöffnung, lichte Höhe über dem Wasserspiegel (aus den Brückennetzen gemessen)
BRUECKEN = [('Niederwartha', 6902, 0, 40, 7.0), ('A4', 13540, 0, 40, 11.0), ('Flügelweg', 15363, 0, 40, 10.0), ('Marienbrücken', 20070, 3, 11, 9.0), ('Augustusbrücke', 20965, -7, 19, 9.0), ('Albertbrücke', 22145, 0, 14, 10.5),
            ('Waldschlößchen', 23919, 0, 60, 14.0), ('Loschwitzer Brücke', 26788, 5, 50, 11.3)]
el = json.load(open(D + 'elbe.json')); P = np.array(el['pts'], float)[:, :2]; cum = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
sf = np.arange(0, cum[-1] + .1, 10.0); Q = np.stack([np.interp(sf, cum, P[:, 0]), np.interp(sf, cum, P[:, 1])], 1)
for _ in range(6): Q[1:-1] = (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4
T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1)


def key(x, z): return '%d_%d' % (int((x + E0) // 2000) * 2, int((N0 - z) // 2000) * 2)


ks = sorted({key(p[0] + dx, p[1] + dz) for p in P for dx in (-90, 0, 90) for dz in (-90, 0, 90)}); ks = [k for k in ks if os.path.exists(D + 'tiles/' + k)]; seg = []
for k in ks:                                                      # Uferkanten: ohne Kachelränder und ohne Stöße zwischen Wasserflächen
    edge = {}
    for q in json.load(open(D + 'tiles/' + k + '/city.json'))['water']:
        for R in q['rings']:
            for a, b in zip(R, R[1:] + R[:1]):
                if a != b: edge.setdefault(tuple(sorted(((round(a[0] * 20), round(a[1] * 20)), (round(b[0] * 20), round(b[1] * 20))))), []).append((a, b))
    rand = lambda u, v, o: abs(u - v) < .02 and min(abs((u - o) % 2000 - .5), abs((u - o) % 2000 - 1999.5)) < .03
    seg += [(*l[0][0], *l[0][1]) for l in edge.values() if len(l) == 1 and not rand(l[0][0][0], l[0][1][0], 1000) and not rand(l[0][0][1], l[0][1][1], 200)]
seg = np.array(seg); li = np.full(len(sf), -60.0); re = np.full(len(sf), 60.0)
for i in range(len(sf)):
    a, b = seg[:, :2] - Q[i], seg[:, 2:] - Q[i]; ta, tb = a @ T[i], b @ T[i]; m = (ta * tb <= 0) & (ta != tb)
    if m.any():
        f = ta[m] / (ta[m] - tb[m]); x = (a[m] @ N[i]) * (1 - f) + (b[m] @ N[i]) * f; x = x[abs(x) < 130]
        if (x > 5).any(): re[i] = x[x > 5].min()
        if (x < -5).any(): li[i] = x[x < -5].max()


def sn(p): p = np.array(p, float); i = ((Q - p) ** 2).sum(1).argmin(); return float(sf[i] + (p - Q[i]) @ T[i]), float((p - Q[i]) @ N[i])


liege = {}
for k, (a, b) in STEGE.items():                                   # Ponton 1,2 m stromauf der Stegachse: daneben steht das Häuschen
    s, n = sn(b); t = T[int(round(s / 10))]
    if k.isdigit(): b = (b[0] + 1.2 * t[0], b[1] + 1.2 * t[1])
    liege[k] = dict(s=s, n=n, ufer=1 if n > 0 else -1, steg=[*a, *STEGE[k][1]], ponton=[round(float(v), 2) for v in (*b, *t)])
rf, lf = re - 19.0, li + 19.0                                     # Schiffsmitte bleibt 19 m vom Ufer
for k, l in liege.items():                                        # und 5 m neben festgemachten Schiffen
    m = abs(sf - l['s']) < 60; g = abs(l['n']) - 2.8 - 13.0 - 6.5 - 5.0
    if l['ufer'] > 0: rf[m] = np.minimum(rf[m], g)
    else: lf[m] = np.maximum(lf[m], -g)
    j = m.nonzero()[0]; l['frei'] = [float(li[j].max()), float(re[j].min())]
kurs = {}
for name, d in (('berg', 1), ('tal', -1)):
    ziel = np.clip((lf + rf) / 2 + 10.5 * d, lf, rf); lo, hi = lf.copy(), rf.copy()
    for _, s, c, h, _z in BRUECKEN:
        m = abs(sf - s) < 65; x = c + np.clip(h - 6.5 - 7.0, 0, 9.0) * d; lo[m] = hi[m] = x
    for _, s, c, h, _z in BRUECKEN:                               # vor und hinter der Öffnung höchstens 1:9 schräg anlaufen
        x = c + np.clip(h - 6.5 - 7.0, 0, 9.0) * d; w = np.maximum(abs(sf - s) - 65, 0) * .11; lo = np.maximum(lo, x - w); hi = np.minimum(hi, x + w)
    lo, hi = np.minimum(lo, hi), np.maximum(lo, hi); x = np.clip(ziel, lo, hi)
    for _ in range(90000):                                        # glätten: Biegung klein halten, Schranken einhalten, schwacher Zug zum Ziel
        y = np.pad(x, 2, mode='edge'); v = (-y[:-4] + 4 * y[1:-3] + 4 * y[3:-1] - y[4:]) / 6; x = np.clip(.55 * x + .45 * v + .00003 * (ziel - x), lo, hi)
    kurs[name] = x
# Wendestellen: Mitte des freien Wassers vor dem Liegeplatz, Platz für 75 m Länge
for k, l in liege.items():
    g = l['ufer'] * (abs(l['n']) - 2.8 - 13.0); a, b = (l['frei'][0], g) if l['ufer'] > 0 else (g, l['frei'][1]); l['wende'] = (a + b) / 2; l['wendebreite'] = b - a
g = np.arange(S0, S1 + 1, DS); X = lambda a: np.interp(g, sf, a)
aus = dict(s0=S0, ds=DS, achse=[[round(float(a), 2), round(float(b), 2)] for a, b in zip(X(Q[:, 0]), X(Q[:, 1]))], berg=[round(float(a), 2) for a in X(kurs['berg'])], tal=[round(float(a), 2) for a in X(kurs['tal'])],
           bruecken=[dict(name=n, s=s, hoehe=h) for n, s, _, _, h in BRUECKEN], liegeplaetze={k: {a: (round(b, 2) if isinstance(b, float) else b) for a, b in l.items() if a != 'frei'} for k, l in liege.items()}, karte=[6150, 36900])
json.dump(aus, open(ZIEL, 'w'), separators=(',', ':'), ensure_ascii=False)
print({k: (round(l['s']), round(l['n'], 1), round(l['wende'], 1), round(l['wendebreite'])) for k, l in liege.items()})
st = lambda a: np.abs(np.gradient(a, 10.0)).max(); print('größte Schräge', st(kurs['berg']), st(kurs['tal'])); d = kurs['berg'] - kurs['tal']; i = (sf > 6200) & (sf < 36900); print('Abstand der Kurse', d[i].min(), np.median(d[i]), 'Ufer', (re - kurs['berg'])[i].min(), (kurs['tal'] - li)[i].min())
for a, b in ((20800, 22300),):
    for j in range(int(a / 10), int(b / 10), 5): print(int(sf[j]), 'ufer %.0f %.0f berg %.1f tal %.1f' % (li[j], re[j], kurs['berg'][j], kurs['tal'][j]))
