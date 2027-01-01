"""Trägt das Spielfeld als Rasenfeld in rasenfelder.json ein: Darauf setzt ground_cover.gd kurze Halme, im übrigen Stadion wächst nichts.

python3 tools/blender/dynamo/rasen.py   ergänzt oder ersetzt nur diesen Eintrag. tools/rasenfelder.py schreibt die Datei neu, danach noch einmal laufen lassen.
"""
import base64
import io
import json
import math
import os

from PIL import Image, ImageDraw

DATEI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../godot/assets/models/vegetation/rasenfelder.json")
MITTE, WINKEL, L, B = (1228.44, 1088.08), 2.1555, 111.0, 72.0
PX, FEIN, RASTER = 0.25, 4, 8.0
HOEHE = 0.03                     # zwei Zentimeter unter dem Spielfeld des Modells, die Flächen liegen so nie aufeinander


def main():
    c, s = math.cos(WINKEL), math.sin(WINKEL)
    eck = [(MITTE[0] + c * x - s * z, MITTE[1] + s * x + c * z) for x, z in ((-L / 2, -B / 2), (L / 2, -B / 2), (L / 2, B / 2), (-L / 2, B / 2))]
    # Der Ausschnitt reicht bis an die Vorderwand der Ränge, damit auch auf dem befestigten Streifen nichts wächst. Seine Kanten liegen auf dem
    # 8-m-Raster der Grasfelder (FIELD in ground_cover.gd): In einem angeschnittenen Feld gilt außerhalb wieder die Karte, und die hat dort Wiese
    x0, z0 = (RASTER * math.floor((min(p[i] for p in eck) - 1) / RASTER) for i in (0, 1))
    w, h = (int(RASTER * math.ceil((max(p[i] for p in eck) + 1 - o) / RASTER) / PX) for i, o in ((0, x0), (1, z0)))
    im = Image.new("L", (w * FEIN, h * FEIN))
    ImageDraw.Draw(im).polygon([((p[0] - x0) / PX * FEIN, (p[1] - z0) / PX * FEIN) for p in eck], fill=255)
    buf = io.BytesIO()
    im.resize((w, h), Image.BOX).save(buf, "PNG", optimize=True)
    eintrag = {"ort": [round(x0, 3), round(z0, 3), w * PX, h * PX], "hoehe": HOEHE, "png": base64.b64encode(buf.getvalue()).decode()}
    liste = [e for e in json.load(open(DATEI)) if abs(e["ort"][0] - x0) > 20.0]
    json.dump(liste + [eintrag], open(DATEI, "w"))
    print(w, h, "Bildpunkte", len(buf.getvalue()), "Byte")


if __name__ == "__main__":
    main()
