"""Gehweg vor Rehefelder Straße 23: Regelbelag statt Asphalt.

In OSM führt hier eine als Asphalt erfasste Querung bis an die Hauswand. tools/wegebelag.py zeichnet sie mit voller Breite auch über den
Gehweg, dort lag dadurch ein runder dunkler Fleck. Das Luftbild der Kachel zeigt an der Stelle einen durchgehend hellen Gehweg.
Zurückgesetzt wird nur der Grünkanal (Wegebelag) zwischen Hauswand und Bordstein. Mit 0 nimmt der Bodenshader den Aufbau des Viertels,
also Granitplatten mit Mosaikpflaster wie daneben. Fahrbahn und Gegenseite bleiben.

Nach tools/wegebelag.py und tools/grundflaechen.py erneut aufrufen: python3 gehweg23.py. Braucht Pillow und numpy.
"""
import base64
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image

DATEI = Path(__file__).resolve().parents[2] / "godot" / "assets" / "strasse" / "belag" / "410_5658.json"
OX, OZ = -1000, -3800                       # Nordwestecke der Kachel in Spielkoordinaten, 1 m je Bildpunkt
X, Z = (-684, -675), (-3190, -3182)         # Hauswand bis knapp hinter den Bordstein, halboffen
ASPHALT = 128 + 4 * 4


def main():
    js = json.loads(DATEI.read_text())
    bild = np.array(Image.open(io.BytesIO(base64.b64decode(js["png"]))))
    teil = bild[Z[0] - OZ:Z[1] - OZ, X[0] - OX:X[1] - OX, 1]
    treffer = teil == ASPHALT
    if not treffer.any():
        print("nichts zu tun")
        return
    teil[treffer] = 0
    buf = io.BytesIO()
    Image.fromarray(bild).save(buf, "PNG", optimize=True)
    js["png"] = base64.b64encode(buf.getvalue()).decode()
    DATEI.write_text(json.dumps(js))
    print(int(treffer.sum()), "Bildpunkte zurückgesetzt")


if __name__ == "__main__":
    main()
