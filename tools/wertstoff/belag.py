"""Bodenbelag der Wertstoffhöfe: trägt die befestigten Flächen als Klasse in godot/assets/strasse/belag/<kachel>.json ein (1 m je Punkt).

    venv/bin/python tools/wertstoff/belag.py

Nach wegebelag.py, grundflaechen.py und wegraender.py laufen lassen. Die Flächen stehen in tools/blender/wertstoff/hoefe.py ("boden") und kommen über
hoefe.json hierher. Klasse 7 ist dunkler Hofasphalt im Ton der Fahrbahn, 3 die helle Decke (Beton, alter Asphalt). Ein zweiter Lauf ändert nichts. Gebäude und Fahrbahnen der Karte bleiben, der Bodenshader wertet die Klasse nur daneben aus.
"""
import base64
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

GODOT = Path(__file__).resolve().parents[2] / "godot" / "assets"


def eintragen(kachel, boden):
    e, n = kachel
    x0, z0 = e * 1000 - 411000, 5656200 - (n + 2) * 1000
    fn = GODOT / "strasse" / "belag" / ("%d_%d.json" % (e, n))
    js = json.loads(fn.read_text(encoding="utf-8"))
    a = np.array(Image.open(io.BytesIO(base64.b64decode(js["png"]))).convert("RGB"))
    vorher = a[..., 0].copy()
    for klasse, zug in boden:
        im = Image.new("1", (a.shape[1] * 4, a.shape[0] * 4))
        ImageDraw.Draw(im).polygon([((x - x0) * 4, (z - z0) * 4) for x, z in zip(zug[::2], zug[1::2])], fill=1)
        m = np.asarray(im).reshape(a.shape[0], 4, a.shape[1], 4).mean((1, 3)) >= 0.45
        a[..., 0][m] = 4 * klasse
    neu = int((a[..., 0] != vorher).sum())
    if neu:
        buf = io.BytesIO()
        Image.fromarray(a).save(buf, "PNG", optimize=True)
        js["png"] = base64.b64encode(buf.getvalue()).decode()
        fn.write_text(json.dumps(js), encoding="utf-8")
    return neu


if __name__ == "__main__":
    hoefe = json.loads((GODOT / "models" / "wertstoff" / "hoefe.json").read_text(encoding="utf-8"))
    for name, h in hoefe.items():
        print("%-16s %6d m² neu" % (name, eintragen(h["kachel"], h["boden"])))
