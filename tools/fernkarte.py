#!/usr/bin/env python3
"""Fernkarte der Grundflächen: Anteile der Klassen je 4 m, damit der Boden aus der Ferne dieselbe Mischung zeigt wie von Nahem.

  python3 tools/fernkarte.py <kacheldaten> [<kachel> ...]

Das Belagsbild (1 m je Pixel, tools/grundflaechen.py) enthält Kennzahlen. Die lassen sich nicht mitteln, der Shader liest sie
deshalb nur bis 700 m. Dahinter entschied wieder allein das Luftbild. Hier entstehen aus den Kennzahlen Anteile, die der Shader
mit Verkleinerungsstufen lesen kann: R Rasen, G Waldboden, B Pflaster und Splitt (beide sind im Mittel gleich hell), A eingeteilt.
Asphalt ist A abzüglich der drei anderen, ohne Einteilung gelten Kartenmaske und Luftbild weiter.

Gezählt wird nur, wo Grundboden zu sehen ist. Straßen, Wege und Häuser haben eigene Masken und dürften die Anteile neben sich
nicht verdünnen, sonst würde der Rasen eines schmalen Vorgartens zur Ferne hin grau.

Ergebnis im Feld "fern" von godot/assets/strasse/belag/<kachel>.json. tools/grundflaechen.py und tools/wegebelag.py schreiben
die Datei neu, danach muss dieses Werkzeug für die Kachel noch einmal laufen. Braucht numpy, scipy und Pillow.
"""
import base64
import importlib.util
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

_s = importlib.util.spec_from_file_location("grundflaechen", Path(__file__).resolve().parent / "grundflaechen.py")
gf = importlib.util.module_from_spec(_s)
_s.loader.exec_module(gf)
F = 4               # Meter je Punkt der Fernkarte


def karte(kl, offen):
    n = gf.N // F
    mittel = lambda m: m.astype(np.float32).reshape(n, F, n, F).mean((1, 3))
    da = mittel(offen)
    r = np.stack([mittel(offen & m) for m in (kl == gf.RASEN, kl == gf.WALDBODEN, (kl == gf.PFLASTER) | (kl == gf.SPLITT), kl > 0)], -1)
    voll = da >= 1 / 8
    r[voll] /= da[voll][:, None]
    if not voll.all() and voll.any():
        r = r[tuple(nd.distance_transform_edt(~voll, return_distances=False, return_indices=True))]      # unter Straßen und Häusern: wie daneben
    return (np.round(r * 15) * 17).astype(np.uint8)      # 16 Stufen genügen und halten die Datei klein


def main():
    tiles = Path(sys.argv[1])
    for k in sys.argv[2:] or sorted(p.stem for p in gf.OUT.glob("*.json")):
        fn = gf.OUT / (k + ".json")
        js = json.load(open(fn))
        rot = np.asarray(Image.open(io.BytesIO(base64.b64decode(js["png"]))).convert("RGB"))[..., 0]
        kl = np.where(rot < 32, rot >> 2, 0)
        s0 = np.asarray(Image.open(tiles / k / "splat0.png").convert("RGBA"), np.uint8)
        f = s0.shape[0] // gf.N
        s0 = s0[f // 2::f, f // 2::f].max(-1) > 127
        haus, _bahn = gf.zeichne(k, json.load(open(tiles / k / "city.json")))
        r = karte(kl, ~s0 & ~haus)
        buf = io.BytesIO()
        Image.fromarray(r, "RGBA").save(buf, "WEBP", lossless=True, exact=True, method=6)
        js["fern"] = base64.b64encode(buf.getvalue()).decode()
        fn.write_text(json.dumps(js))
        print(k, buf.tell() // 1024, "KB, Anteile Rasen %.2f, Waldboden %.2f, Pflaster %.2f, eingeteilt %.2f" % tuple(r.reshape(-1, 4).mean(0) / 255), flush=True)


if __name__ == "__main__":
    main()
