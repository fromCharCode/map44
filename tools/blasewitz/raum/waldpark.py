"""Waldpark Blasewitz: Kiefern und Laubbäume nach dem Winterluftbild (März 2026) unterscheiden.

    python waldpark.py <Luftbild> <Kachelordner>

Das Bild deckt x 4050 bis 5000, z -860 bis -330 ab (WMS der Landeshauptstadt Dresden, Fees none). Im März sind nur Nadelbäume grün.
Die Kartendaten raten die Art aus Höhe und Lage. Ergebnis: assets/models/blasewitz/raum/waldpark.json mit den Stämmen (halbe Meter),
deren Art dem Bild widerspricht oder die sicher Kiefern sind. Rasen unter kahlen Kronen ist heller und gelber als Nadeln.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

ZIEL = Path(__file__).resolve().parent / "../../../godot/assets/models/blasewitz/raum/waldpark.json"
X0, Z0, X1, Z1 = 4050, -860, 5000, -330
# Grenze des Waldparks samt Rand zu Goetheallee und Vogesenweg
PARK = np.array([[4060, -775], [4130, -752], [4300, -728], [4345, -728], [4480, -700], [4560, -665], [4660, -615], [4745, -560], [4800, -500],
                 [4815, -480], [4760, -430], [4690, -375], [4640, -345], [4060, -400]], np.float32)


def main():
    im = cv2.imread(sys.argv[1]).astype(np.float32)
    s = im.shape[1] / (X1 - X0)
    b, g, r = (cv2.GaussianBlur(im[..., i], (0, 0), 1.1 * s) for i in range(3))
    gruen = 3 * (g - r) / (r + g + b)
    hell = (r + g + b) / 3
    kiefer, laub, n, vorher = [], [], 0, 0
    werte = []
    for t in json.loads((Path(sys.argv[2]) / "414_5656/city.json").read_text())["trees"]:
        if t[0] < 3999 or cv2.pointPolygonTest(PARK, (float(t[0]), float(t[1])), False) < 0:
            continue
        i, j = int((t[1] - Z0) * s), int((t[0] - X0) * s)
        w = gruen[max(i - 2, 0):i + 3, max(j - 2, 0):j + 3].mean(), hell[i, j]
        werte.append(w)
        n += 1
        vorher += int(t[4])
        nadel = t[3] > 6 and (w[0] > GRUEN and w[1] < HELL or t[4] and w[0] > BRAUN)
        if nadel:
            kiefer.append([round(t[0] * 2), round(t[1] * 2)])
        elif t[4]:
            laub.append([round(t[0] * 2), round(t[1] * 2)])
    w = np.array(werte)
    print("Bäume", n, "Nadel bisher", vorher, "Kiefern", len(kiefer), "nicht mehr Nadel", len(laub))
    print("Grün", np.histogram(w[:, 0], np.arange(-0.2, 0.26, 0.03)), "hell", np.percentile(w[:, 1], (5, 50, 95)).round())
    ZIEL.write_text(json.dumps({"414_5656": {"kiefer": kiefer, "laub": laub}}, separators=(",", ":")))
    if len(sys.argv) > 3:
        o = im.copy()
        for q, f in ((kiefer, (0, 0, 255)), (laub, (0, 255, 255))):
            for x, z in q:
                cv2.circle(o, (int((x / 2 - X0) * s), int((z / 2 - Z0) * s)), 3, f, -1)
        cv2.polylines(o, [((PARK - (X0, Z0)) * s).astype(np.int32)], True, (255, 80, 0), 2)
        cv2.imwrite(sys.argv[3], o.astype(np.uint8), [1, 82])


GRUEN, HELL = 0.02, 95
BRAUN = -0.05                   # lichte Kiefern über Laub: gelten als Nadelbaum, wenn die Kartendaten es auch sagen

if __name__ == "__main__":
    main()
