"""Rasenfelder angelegter Höfe als Maske für ground_cover.gd (derzeit nur der Zwingerhof).

Aufruf:  python tools/rasenfelder.py <felder.json> <ausgabe.json>
         felder.json: {"hoehe": y, "felder": [{"umriss": [[x, z, y], ...], "aussparungen": [[[x, z], ...], ...]}]} (zwingerhof_plan.py)
Ergebnis: PNG als Base64, 12,5 cm je Bildpunkt mit weichem Rand. Der Shader schneidet bei halber Deckung, dadurch sitzt die
Kante auf etwa zwei Zentimeter genau und bleibt auch in Bögen glatt.
"""
import base64
import io
import json
import sys

from PIL import Image, ImageDraw

PX, FEIN = 0.125, 4


def main():
    d = json.load(open(sys.argv[1]))
    alle = [p for f in d["felder"] for p in f["umriss"]]
    x0, z0 = min(p[0] for p in alle) - 1, min(p[1] for p in alle) - 1
    w = int((max(p[0] for p in alle) + 1 - x0) / PX) + 1
    h = int((max(p[1] for p in alle) + 1 - z0) / PX) + 1
    im = Image.new("L", (w * FEIN, h * FEIN))
    dr = ImageDraw.Draw(im)
    lage = lambda ring: [((p[0] - x0) / PX * FEIN, (p[1] - z0) / PX * FEIN) for p in ring]
    for f in d["felder"]:
        dr.polygon(lage(f["umriss"]), fill=255)
        for a in f["aussparungen"]:
            dr.polygon(lage(a), fill=0)
    im = im.resize((w, h), Image.BOX)
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    json.dump([{"ort": [round(x0, 3), round(z0, 3), w * PX, h * PX], "hoehe": d["hoehe"], "png": base64.b64encode(buf.getvalue()).decode()}], open(sys.argv[2], "w"))
    print(f"{sum(im.histogram()[128:]) * PX * PX:.0f} m² Rasen, {w} x {h} Bildpunkte, {len(buf.getvalue()) / 1024:.0f} KB")
    if len(sys.argv) > 3:
        im.save(sys.argv[3])


if __name__ == "__main__":
    main()
