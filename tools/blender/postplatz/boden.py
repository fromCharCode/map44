"""Boden am Postplatz und an der Freiberger Straße in den Datendateien der Kachel 410_5656 berichtigen.

    python boden.py            (mehrfach aufrufbar, ändert nur die unten genannten Flächen)

assets/strasse/gleis: Im Abschnitt zwischen den Überwegen liegen die Gleise laut Orthophoto 2025/26 in Rasen. Die Gleismaske sinkt dort unter
die Schwelle des Geländeshaders (0,5), der Schotter entfällt. Sie bleibt knapp darunter statt bei null: So stehen die Halme lichter als auf der
Wiese daneben. assets/strasse/belag: Klasse Rasen auf dem Gleis, Pflaster an Postmeilensäule und Käseglocke (Fotos: Kleinpflaster, die Karte
hatte Rasenflecken) und unter den Arkaden. Zwischen Gehweg-, Platz- und Hausflächen blieben schmale Streifen ohne Klasse, dort lag Kies und
glatter Boden im Pflaster: Auch sie werden Pflaster, ebenso zwei Rasenreste, die im Orthophoto gepflastert sind. Nach einem neuen Lauf von tools/gleispflaster.py oder tools/grundflaechen.py erneut aufrufen.
"""
import base64
import io
import json
import zlib
from pathlib import Path

import numpy as np
from PIL import Image

ORT = Path(__file__).resolve().parents[3] / "godot/assets/strasse"
KACHEL = "410_5656"
X0, Z0, N = -1000, -1800, 2000
VON, BIS = -282.5, -103.0
HALM = 76                                       # Gleismaske auf dem Rasengleis, 0,3 von 1
# Achsen der beiden Gleise aus city.json, Kennungen 28426804 und 358960659
GLEISE = [
    [(-97.24, -50.9), (-110.83, -49.05), (-157.38, -42.44), (-193.13, -37.43), (-208.6, -34.23), (-240.64, -27.51), (-260.78, -22.47), (-283.7, -15.67)],
    [(-284.95, -12.38), (-277.28, -14.5), (-252.87, -21.49), (-239.33, -24.66), (-211.54, -30.68), (-194.66, -33.79), (-165.3, -38.36), (-147.35, -40.96),
     (-111.33, -45.66), (-99.14, -47.64)],
]
RASEN, PFLASTER = 4, 8                          # Rotkanal: 4 * Klasse
# Arkaden: Außenkante von West nach Ost, Tiefe nach Süden
ARKADEN = [((-18.2, -36.4), (73.3, -41.9), 2.9), ((-52.6, -33.3), (-18.2, -36.4), 5.4)]
# Streifen ohne Klasse (x von, bis, z von, bis). Die Baumscheiben auf dem Platz haben auch keine Klasse und bleiben, darum einzeln genannt
LUECKEN = [
    (237, 255, -62, -56), (258, 280, -56, -48), (281, 288, -48, -46), (288, 293, -46, -44),                  # Nordseite Wilsdruffer Straße
    (200, 215, -124, -101), (206, 211, -80, -70), (223, 224, -82, -81), (177, 182, -78, -74),                # Gleisbogen, Käseglocke
    (70, 128, -72, -66), (26, 99, -85, -78), (-7, 23, -41, -37), (169, 171, -37, -36), (198, 204, -30, -28),  # entlang der Häuser
]
RASENRESTE = [(195, 206, -111, -84), (220, 230, -67, -62)]
KREISE = [(-57.3, -30.6, 8.0), (180.34, -71.6, 11.5)]

zz, xx = np.mgrid[0:N, 0:N].astype(np.float32)
xx += X0 + 0.5
zz += Z0 + 0.5


def abstand(linie):
    d = np.full((N, N), 1e9, np.float32)
    for (ax, az), (bx, bz) in zip(linie[:-1], linie[1:]):
        L = (bx - ax) ** 2 + (bz - az) ** 2
        t = np.clip(((xx - ax) * (bx - ax) + (zz - az) * (bz - az)) / L, 0, 1)
        d = np.minimum(d, np.hypot(xx - ax - t * (bx - ax), zz - az - t * (bz - az)))
    return d


gleis = np.minimum(abstand(GLEISE[0]), abstand(GLEISE[1]))
stueck = (xx > VON) & (xx < BIS)

p = ORT / "gleis" / (KACHEL + ".json")
j = json.loads(p.read_text())
runs = np.frombuffer(zlib.decompress(base64.b64decode(j["s"])), "<i4").reshape(-1, 2)
wert = np.frombuffer(zlib.decompress(base64.b64decode(j["v"])), "u1").copy()
punkte = np.concatenate([np.arange(a, a + n) for a, n in runs])
assert len(punkte) == len(wert)
m = (stueck & (gleis < 4.0)).ravel()[punkte] & (wert > HALM)
wert[m] = HALM
j["v"] = base64.b64encode(zlib.compress(wert.tobytes(), 9)).decode()
p.write_text(json.dumps(j, separators=(",", ":")))
print("Gleismaske:", int(m.sum()), "Punkte gesenkt")

p = ORT / "belag" / (KACHEL + ".json")
j = json.loads(p.read_text())
bild = Image.open(io.BytesIO(base64.b64decode(j["png"])))
A = np.array(bild)
alt = A.copy()
A[stueck & (gleis < 2.7), 0] = RASEN
for x, z, r in KREISE:
    k = (np.hypot(xx - x, zz - z) < r) & (A[..., 0] == RASEN)
    A[k, 0] = PFLASTER
for (ax, az), (bx, bz), tief in ARKADEN:
    L = np.hypot(bx - ax, bz - az)
    s = ((xx - ax) * (bx - ax) + (zz - az) * (bz - az)) / L
    q = ((zz - az) * (bx - ax) - (xx - ax) * (bz - az)) / L            # positiv nach Süden
    A[(s > -0.5) & (s < L + 0.5) & (q > -0.3) & (q < tief), 0] = PFLASTER
for flaechen, klasse in ((LUECKEN, 0), (RASENRESTE, RASEN)):
    for x0, x1, z0, z1 in flaechen:
        k = (xx > x0) & (xx < x1) & (zz > z0) & (zz < z1) & (A[..., 0] == klasse)
        A[k, 0] = PFLASTER
b = io.BytesIO()
Image.fromarray(A, bild.mode).save(b, "PNG", optimize=True)
j["png"] = base64.b64encode(b.getvalue()).decode()
p.write_text(json.dumps(j, separators=(",", ":")))
print("Belag:", int((A != alt).any(axis=-1).sum()), "Punkte geändert,", len(j["png"]) // 1024, "KB")
