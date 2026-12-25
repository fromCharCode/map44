"""Fehler des Höhenrasters auf befestigten Flächen suchen und als Korrekturliste ablegen.

Zwei Arten stehen in assets/strasse/boden.json, je Kachel:
  "band"  [x0, z0, y0, x1, z1, y1, halbe Breite]  Fahrbahn über einem Bachdurchlass oder mit einem schmalen Buckel: Das
          Raster zeigt dort das Bachbett. Zwischen beiden Punkten läuft die Fahrbahn gerade durch.
  "kreis" [x, z, Radius, y, Steigung x, Steigung z]  Buckel auf einer ebenen Platzfläche (Sockel, Bauzaun, Fahrzeug aus dem
          Laserscan): Alles über dieser Ebene wird gekappt.

Aufruf: python3 bodenkorrektur.py <Ordner tiles> <ziel.json>, braucht numpy und pillow.
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image


def fenster(a, k, f, ax):
    """gleitendes Minimum oder Maximum der Breite k entlang einer Achse"""
    r = k // 2
    cur = np.pad(a, [(r, r) if i == ax else (0, 0) for i in (0, 1)], mode="edge")
    teil = (lambda x, s, e: x[s:e]) if ax == 0 else (lambda x, s, e: x[:, s:e])
    w = 1
    while w * 2 <= k:
        n = cur.shape[ax]
        cur = f(teil(cur, 0, n - w), teil(cur, w, n))
        w *= 2
    if k > w:
        n = cur.shape[ax]
        cur = f(teil(cur, 0, n - k + w), teil(cur, k - w, n))
    return cur


def oeffnung(h, k):
    for f in (np.minimum, np.maximum):
        h = fenster(fenster(h, k, f, 0), k, f, 1)
    return h


def gruppen(m):
    seen = np.zeros_like(m)
    w = m.shape[0]
    for z, x in zip(*np.nonzero(m)):
        if seen[z, x]:
            continue
        seen[z, x] = True
        st, c = [(z, x)], []
        while st:
            a, b = st.pop()
            c.append((a, b))
            for q, r in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                if 0 <= q < w and 0 <= r < w and m[q, r] and not seen[q, r]:
                    seen[q, r] = True
                    st.append((q, r))
        yield np.array(c)


def kreise(h, hart, ox, oz):
    d = h - oeffnung(h, 17)
    out = []
    for c in gruppen((d > 0.35) & hart):
        if not 6 <= len(c) <= 160 or d[c[:, 0], c[:, 1]].max() < 0.6:
            continue
        mz, mx = c.mean(0)
        rad = float(np.hypot(c[:, 0] - mz, c[:, 1] - mx).max()) + 1.5
        if rad > 10.0:
            continue
        # Ebene durch den Ring um den Buckel; der Ring muss befestigt und eben sein
        z0, x0 = max(int(mz - rad - 4), 0), max(int(mx - rad - 4), 0)
        zz, xx = np.mgrid[z0:min(int(mz + rad + 5), h.shape[0]), x0:min(int(mx + rad + 5), h.shape[1])]
        r = np.hypot(zz - mz, xx - mx)
        ring = (r > rad) & (r < rad + 3)
        if hart[zz, xx][r < rad + 3].mean() < 0.9:
            continue
        y = h[zz, xx][ring]
        gut = np.abs(y - np.median(y)) < 0.5
        if gut.mean() < 0.8:
            continue
        a = np.c_[np.ones(ring.sum()), xx[ring] - mx, zz[ring] - mz][gut]
        p, *_ = np.linalg.lstsq(a, y[gut], rcond=None)
        if np.abs(a @ p - y[gut]).std() > 0.12:
            continue
        out.append([round(float(v), 3) for v in (ox + mx + 0.5, oz + mz + 0.5, rad, p[0] + 0.03, p[1], p[2])])
    return out


def kreuzt(city, eigen, a, b):
    """läuft ein anderer Verkehrsweg durch die Mitte der Strecke a-b, ohne an ihr zu enden?"""
    def seite(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    for r in city["roads"] + city.get("rails", []):
        if r is eigen or r.get("bridge") or min(math.hypot(p[0] - q[0], p[1] - q[1]) for p in eigen["pts"] for q in r["pts"]) < 0.5:
            continue
        for p, q in zip(r["pts"], r["pts"][1:]):
            if seite(a, b, p) * seite(a, b, q) < 0 and seite(p, q, a) * seite(p, q, b) < 0:
                return True
    return False


def baender(h, city, ox, oz):
    w = h.shape[0]
    enden = [q for r in city["roads"] if r.get("bridge") for q in (r["pts"][0], r["pts"][-1])]
    out = []
    for r in city["roads"]:
        if r.get("bridge") or r.get("tunnel") or (r.get("layer") or 0) != 0:
            continue
        p = np.array([q[:2] for q in r["pts"]], float)
        if len(p) < 2:
            continue
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        if s[-1] < 8:
            continue
        q = np.arange(0.5, s[-1], 1.0)
        x, z = np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])
        u, v = np.clip(x - ox - 0.5, 0, w - 1.001), np.clip(z - oz - 0.5, 0, w - 1.001)
        i, j = u.astype(int), v.astype(int)
        fu, fv = u - i, v - j
        y = (h[j, i] * (1 - fu) + h[j, i + 1] * fu) * (1 - fv) + (h[j + 1, i] * (1 - fu) + h[j + 1, i + 1] * fu) * fv
        k, n = 0, len(y)
        while k < n - 3:
            if abs(y[k + 1] - y[k]) < 0.3:
                k += 1
                continue
            best = None
            for a in range(max(0, k - 6), k + 1):
                for b in range(k + 2, min(n, a + 19)):
                    if abs(y[b] - y[a]) > 0.15 + 0.06 * (b - a) or max(abs(y[a] - y[max(a - 1, 0)]), abs(y[b] - y[min(b + 1, n - 1)])) > 0.12:
                        continue
                    ab = np.abs(y[a:b + 1] - np.linspace(y[a], y[b], b - a + 1)).max()
                    # kürzeste Spanne, die den Sprung ganz fasst
                    if ab > 0.4 and (best is None or (b - a) < best[1] - best[0]):
                        best = (a, b)
            if best is None:
                k += 1
                continue
            a, b = best
            k = b + 1
            if min([math.hypot(x[a] - e[0], z[a] - e[1]) for e in enden] or [99]) < 25:
                continue                      # Brückenende: Dort trägt das Brückennetz die Fahrbahn
            if not (0 < x[a] - ox < w and 0 < z[a] - oz < w):
                continue
            if (np.linspace(y[a], y[b], b - a + 1) - y[a:b + 1]).max() > 2.8 or kreuzt(city, r, (x[a], z[a]), (x[b], z[b])):
                continue                      # Unterführung ohne Brückenangabe: Der Weg darunter bleibt frei
            out.append([round(float(t), 2) for t in (x[a], z[a], y[a], x[b], z[b], y[b], r["width"] / 2 + 1.0)])
    return out


def main(tiles, ziel):
    res = {}
    for t in sorted(os.listdir(tiles)):
        d = os.path.join(tiles, t)
        if not os.path.exists(d + "/terrain.f32"):
            continue
        e, n = map(int, t.split("_"))
        ox, oz = e * 1000 - 411000.0, -(n * 1000 - 5656200.0) - 2000.0
        h = np.fromfile(d + "/terrain.f32", "<f4")
        w = int(round(len(h) ** 0.5))
        h = h.reshape(w, w)
        s = np.asarray(Image.open(d + "/splat0.png"))[::2, ::2]
        with open(d + "/city.json") as f:
            city = json.load(f)
        k = kreise(h, (s[..., 1] > 110) | (s[..., 2] > 110), ox, oz)
        b = baender(h, city, ox, oz)
        if k or b:
            res[t] = {"kreis": k, "band": b}
    with open(ziel, "w") as f:
        f.write("{\n" + ",\n".join('"%s": %s' % (t, json.dumps(v)) for t, v in res.items()) + "\n}\n")
    print("Kacheln %d, Buckel %d, Fahrbahnstellen %d" % (len(res), sum(len(v["kreis"]) for v in res.values()), sum(len(v["band"]) for v in res.values())))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
