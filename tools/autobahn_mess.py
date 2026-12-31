#!/usr/bin/env python3
"""Lage der Randlinien der Autobahnen aus dem Luftbild (GeoSN, DOP 20 cm, dl-de/by-2-0) entlang der Züge aus autobahn_netz.py.

Die Kartenachse liegt in der Mitte der durchgehenden Streifen und springt nicht, wenn ein Einfädelungsstreifen dazukommt. Wo genau
der linke Rand liegt, sagt erst das Bild. Ergebnis: tools/autobahn_mess.json, je Zug alle 5 m [Versatz linke Linie, Güte, Versatz
rechte Linie, Güte, Helligkeit der Fahrbahn, Helligkeit im Mittelstreifen].
Aufruf: autobahn_mess.py <Ordner für die Bilder>
"""
import sys, os, json
from concurrent.futures import ThreadPoolExecutor
import numpy as np, requests
from PIL import Image
from scipy.ndimage import map_coordinates, uniform_filter1d, gaussian_filter1d
import autobahn_netz as A
WMS = "https://geodienste.sachsen.de/wms_geosn_dop-rgb/guest"
G, PX = 400.0, 2000
O0, O1, DO = -14.0, 24.0, 0.1
SCHRITT = 5.0


def zelle(ordner, c):
    f = f"{ordner}/{c[0]}_{c[1]}.jpg"
    if not os.path.exists(f):
        e, n = 411000 + c[0] * G, 5656200 - (c[1] + 1) * G
        for _ in range(3):
            r = requests.get(WMS, params=dict(SERVICE="WMS", VERSION="1.3.0", REQUEST="GetMap", LAYERS="sn_dop_020", STYLES="", CRS="EPSG:25833",
                BBOX=f"{e},{n},{e+G},{n+G}", WIDTH=PX, HEIGHT=PX, FORMAT="image/jpeg"), timeout=90, headers={"User-Agent": "Mozilla/5.0"})
            if "image" in r.headers.get("content-type", ""):
                open(f, "wb").write(r.content)
                break
        else:
            return None
    return f


def achse(z, schritt=SCHRITT, weich=12.0):
    """Punkte und Richtung alle 5 m, Knicke der Karte geglättet"""
    s = np.arange(0.0, z.L, schritt)
    fein = np.arange(0.0, z.L + 1.0, 1.0)
    P = np.c_[np.interp(fein, z.sroh, z.roh[:, 0]), np.interp(fein, z.sroh, z.roh[:, 1])]
    Q = gaussian_filter1d(P, weich, axis=0, mode="nearest")
    T = np.gradient(Q, axis=0)
    T /= np.maximum(np.hypot(T[:, 0], T[:, 1]), 1e-6)[:, None]
    i = np.minimum(np.round(s).astype(int), len(fein) - 1)
    return s, P[i], T[i]


def main(ordner):
    os.makedirs(ordner, exist_ok=True)
    st = A.laden()
    Z = [z for z in A.zuege(st) if z.L > 60]
    lage, zellen = {}, set()
    off = np.arange(O0, O1 + 1e-6, DO)
    for z in Z:
        s, P, T = achse(z)
        X = P[:, 0:1] - T[:, 1:2] * off
        Y = P[:, 1:2] + T[:, 0:1] * off
        lage[z.nr] = (s, X, Y)
        cx, cz = np.floor(X / G).astype(int), np.floor(Y / G).astype(int)
        zellen |= set(map(tuple, np.unique(np.c_[cx.ravel(), cz.ravel()], axis=0)))
    print(len(zellen), "Bilder")
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(lambda c: zelle(ordner, c), sorted(zellen)))
    prof = {n: np.full(l[1].shape, np.nan, np.float32) for n, l in lage.items()}
    for c in sorted(zellen):
        f = zelle(ordner, c)
        if f is None:
            print("fehlt", c); continue
        im = np.asarray(Image.open(f).convert("L"), np.float32)
        for n, (s, X, Y) in lage.items():
            m = (np.floor(X / G) == c[0]) & (np.floor(Y / G) == c[1])
            if m.any():
                prof[n][m] = map_coordinates(im, [(Y[m] / G - c[1]) * PX - 0.5, (X[m] / G - c[0]) * PX - 0.5], order=1, mode="nearest")
    np.savez_compressed(ordner + "/profile.npz", **{str(n): p for n, p in prof.items()})
    erg = {}
    for z in Z:
        s, X, Y = lage[z.nr]
        p = np.nan_to_num(prof[z.nr], nan=100.0)
        m = lambda b: uniform_filter1d(p, max(int(round(b / DO)), 1), axis=1)
        k = int(0.55 / DO)
        seite = np.maximum(np.roll(m(0.4), k, 1), np.roll(m(0.4), -k, 1))      # Rand zu hellem Beton ist keine Linie
        r = np.clip((m(0.3) - seite) / 25.0, -0.3, 1.5)
        r = uniform_filter1d(r, 7, axis=0, mode="nearest")
        lanes = np.array([int(st[z.stueck(x)]["r"]["lanes"]) for x in s])
        def spur(lo, hi):
            """bester stetiger Verlauf im Fenster lo..hi (je Station)"""
            n, w = r.shape
            K = r.copy()
            K[(off[None] < lo[:, None]) | (off[None] > hi[:, None])] = -2.0
            D = K[0].copy(); zur = np.zeros((n, w), np.int16)
            for i in range(1, n):
                best, arg = D - 0.0, np.zeros(w, np.int16)
                for d in (-2, -1, 1, 2):
                    q = np.roll(D, d) - 0.12 * abs(d)
                    b = q > best
                    best = np.where(b, q, best); arg = np.where(b, d, arg)
                D = best + K[i]; zur[i] = arg
            j = int(D.argmax()); weg = np.zeros(n, int)
            for i in range(n - 1, -1, -1):
                weg[i] = j
                j = (j - zur[i, j]) % w
            return off[weg], r[np.arange(n), weg]
        br = np.array([float(st[z.stueck(x)]["r"]["width"]) for x in s])
        haupt = z.cls in ("motorway", "trunk")
        lw = 3.75 if haupt else 3.5
        L, gl = spur(-lw * lanes / 2 - 1.3, -lw * np.maximum(lanes - 2, 1 if haupt else 0.6) / 2 + 1.0)
        R, gr = spur(L + lw * lanes - 1.3, L + lw * lanes + 1.3)
        belag = np.array([np.median(p[i, (off > L[i] + 0.6) & (off < L[i] + 3.2)]) for i in range(len(s))])
        mitte = np.array([np.median(p[i, (off > L[i] - 2.6) & (off < L[i] - 1.0)]) for i in range(len(s))])
        erg[f"{z.roh[0][0]:.0f}_{z.roh[0][1]:.0f}"] = [[round(float(v), 2) for v in q] for q in zip(L, gl, R, gr, belag, mitte)]
    json.dump(erg, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "autobahn_mess.json"), "w"), separators=(",", ":"))


if __name__ == "__main__":
    main(sys.argv[1])
