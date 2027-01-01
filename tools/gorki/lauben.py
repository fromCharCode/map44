"""Lauben der Gartensparten an der Hans-Sachs-Straße aus dem Oberflächenmodell messen.

  lauben.py <dom1.npy oder .tif> <terrain.f32> <osm.json> <luftbild-ordner> <ausgabe.json>

Eine Laube ist im DOM1 (1 m Raster) eine ebene Fläche 1,7 bis 4,3 m über dem Gelände mit scharfem Rand. Bäume und Sträucher sind rau.
Bereiche mit stetiger Höhe werden zusammengefasst, je Bereich ein Rechteck gesucht, dessen Achse zur Anlage passt. Dachform aus der Neigung
der Fläche, Dachfarbe aus dem Luftbild der Stadt (2025/26). Das Raster lässt Seiten auf rund 0,5 m genau erkennen.
Quellen: © GeoSN DOM1 (dl-de/by-2-0), Landeshauptstadt Dresden Orthophoto (dl-de/by-2-0), Flächen © OpenStreetMap-Mitwirkende (ODbL).
"""
import io
import json
import math
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image

X0, Z0 = -1000, -5800                 # Nordwestecke der Kachel 410_5660
BASIS = 112.77
ANLAGEN = {25392057: "Vergissmeinnicht", 43662690: "Es geht weiter", 256120515: "Es geht weiter", 256120517: "Es geht weiter", 256120518: "Hubertus 1905",
           256121054: "Hubertus 1905", 225414064: "Mariengaerten", 256259406: "Am Weinberg", 256259415: "Am Weinberg"}
WMS = "https://kommisdd.dresden.de/net3/public/ogc.ashx?NodeId=59&Service=WMS&"
PPM = 5
RAU, SPRUNG = 0.22, 0.42            # m, geeicht am Augenschein im Luftbild


def innen(poly, x, z):
    """Punkte (Felder x, z) im Vieleck"""
    c = np.zeros(np.shape(x), bool)
    for (x1, z1), (x2, z2) in zip(poly, poly[1:] + poly[:1]):
        if z1 == z2:
            continue
        c ^= ((z1 > z) != (z2 > z)) & (x < (x2 - x1) * (z - z1) / (z2 - z1) + x1)
    return c


def luftbild(ordner, x0, z0, x1, z1):
    datei = Path(ordner) / f"l_{x0}_{z0}_{x1}_{z1}.jpg"
    if not datei.exists():
        w, h = (x1 - x0) * PPM, (z1 - z0) * PPM
        im = Image.new("RGB", (w, h))
        for ix in range(0, w, 1500):
            for iy in range(0, h, 1500):
                ww, hh = min(1500, w - ix), min(1500, h - iy)
                e0, n1 = 411000 + x0 + ix / PPM, 5656200 - z0 - iy / PPM
                q = dict(REQUEST="GetMap", VERSION="1.1.1", LAYERS="L40:2026", STYLES="", SRS="EPSG:25833", FORMAT="image/png", WIDTH=ww, HEIGHT=hh,
                         BBOX=f"{e0},{n1 - hh / PPM},{e0 + ww / PPM},{n1}")
                r = urllib.request.urlopen(urllib.request.Request(WMS + urllib.parse.urlencode(q), headers={"User-Agent": "map-viewer/1.0"}), timeout=90)
                im.paste(Image.open(io.BytesIO(r.read())).convert("RGB"), (ix, iy))
        im.save(datei, quality=92)
    return np.asarray(Image.open(datei).convert("RGB")).astype("f4")


def ebenheit(h):
    """Größter Rest nach Abzug der Ausgleichsebene im 3x3-Fenster"""
    p = np.pad(h, 1, mode="edge")
    f = np.stack([p[1 + dz:p.shape[0] - 1 + dz, 1 + dx:p.shape[1] - 1 + dx] for dz in (-1, 0, 1) for dx in (-1, 0, 1)])
    m = f.mean(0)
    gx = (f[2] + f[5] + f[8] - f[0] - f[3] - f[6]) / 6
    gz = (f[6] + f[7] + f[8] - f[0] - f[1] - f[2]) / 6
    k = 0
    r = []
    for dz in (-1, 0, 1):
        for dx in (-1, 0, 1):
            r.append(f[k] - m - gx * dx - gz * dz)
            k += 1
    return np.sqrt((np.stack(r) ** 2).mean(0)), gx, gz


def bereiche(h, gut, sprung):
    """Zusammenhängende Bereiche, in denen Nachbarn höchstens um sprung abweichen"""
    nr = np.zeros(h.shape, int)
    n = 0
    for z, x in zip(*np.nonzero(gut)):
        if nr[z, x]:
            continue
        n += 1
        nr[z, x] = n
        st = [(z, x)]
        while st:
            a, b = st.pop()
            for c, d in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                if 0 <= c < h.shape[0] and 0 <= d < h.shape[1] and gut[c, d] and not nr[c, d] and abs(h[c, d] - h[a, b]) < sprung:
                    nr[c, d] = n
                    st.append((c, d))
    return nr, n


def rechteck(px, pz, achse):
    """Bestes Rechteck um die Zellen: Winkel nahe der Achse der Anlage, größte Füllung"""
    best = None
    for dw in range(-15, 16, 3):
        w = achse + math.radians(dw)
        u = px * math.cos(w) + pz * math.sin(w)
        v = -px * math.sin(w) + pz * math.cos(w)
        u0, u1 = np.quantile(u, [0.04, 0.96]) + [-0.45, 0.45]
        v0, v1 = np.quantile(v, [0.04, 0.96]) + [-0.45, 0.45]
        fl = (u1 - u0) * (v1 - v0)
        f = len(px) / fl - abs(dw) * 0.002
        if best is None or f > best[0]:
            best = (f, w, u0, u1, v0, v1)
    f, w, u0, u1, v0, v1 = best
    cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
    return f, w, cu * math.cos(w) - cv * math.sin(w), cu * math.sin(w) + cv * math.cos(w), u1 - u0, v1 - v0


def lin(rgb):
    c = np.asarray(rgb, float) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def main():
    dom, ter, osm, bilder, aus = sys.argv[1:6]
    d = np.load(dom) if dom.endswith(".npy") else np.asarray(Image.open(dom)).astype("f4")
    t = np.fromfile(ter, "<f4").reshape(2000, 2000)
    nd = d - BASIS - t
    flaechen = {e["id"]: [tuple(p) for p in e["pts"]] for e in json.load(open(osm)) if e["id"] in ANLAGEN and "pts" in e}
    res = []
    for oid, poly in flaechen.items():
        xs, zs = [p[0] for p in poly], [p[1] for p in poly]
        x0, x1, z0, z1 = math.floor(min(xs)) - 2, math.ceil(max(xs)) + 2, math.floor(min(zs)) - 2, math.ceil(max(zs)) + 2
        h = nd[z0 - Z0:z1 - Z0, x0 - X0:x1 - X0]
        zz, xx = np.mgrid[z0:z1, x0:x1] + 0.5
        drin = innen(poly, xx, zz)
        rest, gx, gz = ebenheit(h)
        rand = np.minimum.reduce([np.roll(h, 1, 0), np.roll(h, -1, 0), np.roll(h, 1, 1), np.roll(h, -1, 1)])
        gut = drin & (h > 1.45) & (h < 4.6) & ((rest < RAU) | (h - rand > 0.8))
        nr, n = bereiche(h, gut, SPRUNG)
        bild = luftbild(bilder, x0, z0, x1, z1)
        achse = math.radians(-70.0) if oid != 225414064 else math.radians(-67.0)
        for k in range(1, n + 1):
            m = nr == k
            if m.sum() < 5:
                continue
            f, w, cx, cz, b, l = rechteck(xx[m], zz[m], achse)
            kern = m & (rest < 0.13)
            if f < 0.56 or min(b, l) < 1.8 or max(b, l) > 14 or kern.sum() < 0.15 * m.sum():
                continue
            hh = h[m]
            # Bildausschnitt des Dachs
            iu, iv = np.meshgrid(np.linspace(-0.32, 0.32, 9) * b, np.linspace(-0.32, 0.32, 9) * l)
            bx = cx + iu * math.cos(w) - iv * math.sin(w)
            bz = cz + iu * math.sin(w) + iv * math.cos(w)
            pix = bild[np.clip(((bz - z0) * PPM).astype(int), 0, bild.shape[0] - 1), np.clip(((bx - x0) * PPM).astype(int), 0, bild.shape[1] - 1)].reshape(-1, 3)
            ton = np.median(pix, 0)
            streu = float(pix.mean(1).std())
            gruen = float(ton[1] - (ton[0] + ton[2]) / 2)
            if gruen > 9 and streu > 13 or streu > 42:
                continue
            # Dachform: Ausgleichsebene über den Kern, dazu Dachfirst als Betrag der Querlage
            u = (xx[m] - cx) * math.cos(w) + (zz[m] - cz) * math.sin(w)
            v = -(xx[m] - cx) * math.sin(w) + (zz[m] - cz) * math.cos(w)
            i_ = (np.abs(u) < b / 2 - 0.55) & (np.abs(v) < l / 2 - 0.55)
            form, steig, first = 2, 0.0, 0
            if i_.sum() >= 6:
                A = np.c_[np.ones(i_.sum()), u[i_], v[i_]]
                s1, *_ = np.linalg.lstsq(A, hh[i_], rcond=None)
                r1 = np.sqrt(((A @ s1 - hh[i_]) ** 2).mean())
                r = [r1]
                for q in (u, v):
                    B = np.c_[A, np.abs(q[i_])]
                    s2, *_ = np.linalg.lstsq(B, hh[i_], rcond=None)
                    r.append(np.sqrt(((B @ s2 - hh[i_]) ** 2).mean()) if s2[3] < -0.12 else 9.0)
                if min(r[1:]) < 0.6 * r1:
                    form, first = 0, 1 + int(np.argmin(r[1:]) == 1)      # 1: First längs v, 2: First längs u
                elif math.hypot(s1[1], s1[2]) > 0.05:
                    form = 1
                    steig = float(math.atan2(s1[2], s1[1]))
            res.append({"o": oid, "x": round(cx, 2), "z": round(cz, 2), "w": round(w, 4), "b": round(b, 1), "l": round(l, 1), "h": [round(float(q), 2) for q in np.quantile(hh, [0.1, 0.5, 0.93])],
                        "form": form, "first": first, "steig": round(steig, 2), "ton": [int(q) for q in ton], "f": round(f, 2), "streu": round(streu)})
    # doppelte Anlagen teilen sich Ränder
    json.dump(res, open(aus, "w"))
    print(len(res), {o: sum(r["o"] == o for r in res) for o in flaechen}, "Formen", [sum(r["form"] == k for r in res) for k in (0, 1, 2)])


if __name__ == "__main__":
    main()
