"""Lage der hohen Auwiesen und der Zieranlagen für den Bodenbewuchs (godot/scripts/ground_cover.gd).

Aufruf:  python tools/elbwiesen.py <kartendaten> <ausgabe.json> [übersicht.png]
         kartendaten = Ordner mit elbe.json und tiles/, ausgabe = godot/assets/models/vegetation/elbwiesen.json

Höhe über dem Fluss und Abstand zum Ufer allein reichen nicht: Auch der Zwingerhof liegt nur sechs Meter über der Elbe.
Als Wiese gilt deshalb nur Gras, das ohne Unterbrechung durch Straßen oder Bebauung mit dem Ufer zusammenhängt.
Ergebnis je Kachel: PNG, 250 x 250 Bildpunkte (8 m), R = Auwiese, G = Zieranlage (kurz, ohne Klee und Kräuter),
B = Abstand zur Uferlinie (4 Stufen je Meter ab 8 m im Wasser, 32 = Uferlinie, 255 = ab 55 m oder kein Fluss).
Uferlinie ist das Wasserpolygon der Kartendaten, an dem auch der Steinstreifen liegt (godot/scripts/river_bank.gd). Aus der
Geländehöhe ließe sie sich nicht ablesen: Flache Wiesen liegen kaum höher als der Wasserspiegel.
"""
import base64
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.spatial import cKDTree

ORIGIN_E, ORIGIN_N = 411000.0, 5656200.0          # wie tile.gd
PX = 8
N = 2000 // PX
VORLAUF = 8                                       # Meter, die der Uferabstand ins Wasser reicht (grass.gdshader, ground_cover.gd)
MAX_UEBER, MAX_ABSTAND = 5.2, 950.0               # Meter über dem Wasserspiegel, Meter zur Flussmitte
# gepflegte Anlagen in Spielkoordinaten [x0, z0, x1, z1]
ZIER = [[130, -480, 1090, 80],                    # Zwinger, Theaterplatz, Schloss, Brühlsche Terrasse, Altmarkt
        [2080, 1240, 2460, 1640]]                 # Palais im Großen Garten
# schräg liegende Anlagen als Umriss; dort gilt auch keine Auwiese
ZIER_RING = [[(9500, 4692), (9592, 4596), (9655, 4578), (9725, 4642), (9800, 4715), (9872, 4790), (9862, 4872), (9838, 4906), (9790, 4900),
              (9620, 4792)],                      # Pillnitz: Heckengärten, Lustgarten und Fliederhof innerhalb der Ufermauer
             [(9828, 4504), (9908, 4456), (9926, 4466), (9890, 4514), (9836, 4514)]]      # Holländischer Garten vor dem Palmenhaus


def uferlinie(daten, keys, ufer, plane):
    """Punkte auf der Uferlinie alle 0,5 m und die Wasserpolygone der Elbe, Auswahl wie water.gd (is_elbe, shore)"""
    rand = lambda a, b, off: abs(a - b) <= .02 and (abs((a - off) % 2000 - .5) < .03 or abs((a - off) % 2000 - 1999.5) < .03)
    flaechen, kanten = [], {}
    baum = cKDTree(ufer)
    for k in keys:
        for w in json.loads((daten / "tiles" / k / "city.json").read_text()).get("water", []):
            ring = np.array([p[:2] for p in w["rings"][0]], float)
            m = ring.mean(0)
            if abs(w["level"] - (plane[0] * m[0] + plane[1] * m[1] + plane[2])) > 1 or baum.query(ring)[0].min() > 110:
                continue
            flaechen.append([[tuple(p[:2]) for p in r] for r in w["rings"]])
            for r in w["rings"]:
                for p, q in zip(r, r[1:] + r[:1]):
                    if rand(p[0], q[0], 1000) or rand(p[1], q[1], 200):
                        continue
                    a, b = sorted((tuple(np.round(np.array(e[:2], float) * 20).astype(int)) for e in (p, q)))
                    kanten.setdefault((a, b), []).append((p[:2], q[:2]))
    punkte = []
    for v in kanten.values():
        if len(v) == 1:                           # doppelte Kanten sind Schnitte zwischen zwei Polygonen
            p, q = np.array(v[0], float)
            punkte.append(p + (q - p) * np.linspace(0, 1, max(2, int(np.linalg.norm(q - p) / .5) + 1))[:, None])
    return np.concatenate(punkte), flaechen


def main():
    daten, aus = Path(sys.argv[1]), Path(sys.argv[2])
    elbe = json.loads((daten / "elbe.json").read_text())
    ufer = np.array([p[:2] for p in elbe["pts"]], float)
    a, b, c0 = elbe["plane"]
    keys = sorted(p.name for p in (daten / "tiles").iterdir() if "_" in p.name)
    ecke = {k: (int(k[:3]) * 1000 - ORIGIN_E, -((int(k[4:]) + 2) * 1000 - ORIGIN_N)) for k in keys}
    ox, oz = min(e[0] for e in ecke.values()), min(e[1] for e in ecke.values())
    w = int(max(e[0] for e in ecke.values()) + 2000 - ox) // PX
    h = int(max(e[1] for e in ecke.values()) + 2000 - oz) // PX
    gras, ueber = np.zeros((h, w), np.float32), np.full((h, w), 99, np.float32)
    fest, abstand = np.ones((h, w), np.float32), np.full((h, w), 9999, np.float32)
    mittel = lambda q: q.reshape(N, -1, N, q.shape[1] // N).mean((1, 3))
    for k in keys:
        x0, z0 = ecke[k]
        weit = np.hypot(np.maximum(abs(ufer[:, 0] - x0 - 1000) - 1000, 0), np.maximum(abs(ufer[:, 1] - z0 - 1000) - 1000, 0))
        if weit.min() > MAX_ABSTAND:
            continue
        i, j = int((z0 - oz) / PX), int((x0 - ox) / PX)
        s = np.s_[i:i + N, j:j + N]
        hoehe = np.fromfile(daten / "tiles" / k / "terrain.f32", "<f4").reshape(2000, 2000)
        bewuchs = np.asarray(Image.open(daten / "tiles" / k / "cover.png").convert("RGB")).astype(np.float32) / 255
        x, z = np.meshgrid(x0 + (np.arange(N) + .5) * PX, z0 + (np.arange(N) + .5) * PX)
        gras[s] = mittel(bewuchs[..., 0] * (bewuchs[..., 1] < .4))
        fest[s] = 1 - mittel(bewuchs[..., 2])
        ueber[s] = mittel(hoehe) - (a * x + b * z + c0)
        nah = ufer[weit < 1500]
        abstand[s] = np.sqrt(((x[..., None] - nah[:, 0]) ** 2 + (z[..., None] - nah[:, 1]) ** 2).min(-1))
    wasser = (ueber < .35) & (abstand < 220)
    gut = (gras > .42) & (ueber < MAX_UEBER) & (abstand < MAX_ABSTAND) & (fest < .6)
    punkte, flaechen = uferlinie(daten, keys, ufer, elbe["plane"])
    zz, xx = np.nonzero(abstand < 1200)
    linie = np.full((h, w), 9999, np.float32)
    linie[zz, xx] = cKDTree(punkte).query(np.column_stack([ox + (xx + .5) * PX, oz + (zz + .5) * PX]))[0]
    nass = Image.new("L", (w, h))
    stift = ImageDraw.Draw(nass)
    for ringe in flaechen:
        for i, r in enumerate(ringe):
            stift.polygon([((p[0] - ox) / PX - .5, (p[1] - oz) / PX - .5) for p in r], fill=int(i == 0))
    linie[np.asarray(nass) > 0] *= -1
    # über Trampelpfade und den Radweg hinweg verbinden, aber nicht über Straßen
    netz = nd.binary_opening(nd.binary_closing(gut) & (fest < .8), iterations=2)
    nr, _ = nd.label(netz, structure=np.ones((3, 3)))
    ok = np.unique(nr[nd.binary_dilation(wasser, iterations=4) & (nr > 0)])
    wiese = np.isin(nr, ok) & gut
    nr, n = nd.label(wiese)
    wiese = np.isin(nr, 1 + np.flatnonzero(nd.sum(wiese, nr, range(1, n + 1)) >= 40))
    weich = np.clip(nd.gaussian_filter(wiese.astype(np.float32), .8), 0, 1)
    out = {}
    for k in keys:
        x0, z0 = ecke[k]
        i, j = int((z0 - oz) / PX), int((x0 - ox) / PX)
        bild = np.zeros((N, N, 3), np.uint8)
        bild[..., 0] = (weich[i:i + N, j:j + N] * 255).astype(np.uint8)
        for q in ZIER:
            u = np.clip(((np.array(q, float) - [x0, z0, x0, z0]) / PX).astype(int), 0, N)
            bild[u[1]:u[3], u[0]:u[2], 1] = 255
        ring = Image.new("L", (N, N))
        for q in ZIER_RING:
            ImageDraw.Draw(ring).polygon([((x - x0) / PX - .5, (z - z0) / PX - .5) for x, z in q], fill=1)
        bild[np.asarray(ring) > 0, :2] = 0, 255
        hat = bild.any()
        # außerhalb der Wiesen unnötig: gleichförmig, damit das Bild klein bleibt
        bild[..., 2] = np.where(nd.maximum_filter(bild[..., 0], 5) > 0, np.clip((linie[i:i + N, j:j + N] + VORLAUF) * 4, 0, 255), 255)
        if hat:
            buf = io.BytesIO()
            Image.fromarray(bild).save(buf, "PNG", optimize=True)
            out[k] = base64.b64encode(buf.getvalue()).decode()
    aus.write_text(json.dumps(out))
    print(f"{wiese.sum() * PX * PX / 1e4:.0f} ha Auwiese, {len(out)} Kacheln, {aus.stat().st_size / 1024:.0f} KB")
    if len(sys.argv) > 3:
        im = np.zeros((h, w, 3), np.uint8) + 30
        im[gras > .4], im[wasser], im[wiese] = (80, 120, 55), (60, 90, 200), (240, 210, 60)
        Image.fromarray(im).save(sys.argv[3])


if __name__ == "__main__":
    main()
