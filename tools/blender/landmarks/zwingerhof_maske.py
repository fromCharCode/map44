"""Rasenmaske des Zwingerhofs mit halmfreien Streifen: python3 zwingerhof_maske.py <rasenfelder.json>

Format wie tools/rasenfelder.py (12,5 cm je Bildpunkt, PNG als Base64), aber mit drei Werten. Die Rasenfläche (rasenfeld.gdshader)
beginnt bei 0,50, die Halme (grass.gdshader) erst bei 0,55. Dazwischen liegt der Streifen an Ornamentbändern und Rändern, auf dem nur
die kurze Fläche zu sehen ist. Sonst verdecken die Halme aus Augenhöhe die Bänder.
"""
import base64
import io
import json
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt

import zwingerhof_plan as plan

PX, FEIN = .125, 4
AM_BAND, AM_RAND = .32, .15              # halmfreie Breite an Bändern und Rundbeeten, an den Rändern der Felder
UNTER, STREIF = .47, .53                 # Werte außerhalb und im Streifen, die Fläche endet genau in der Mitte
RECHTECK = (182.936, -350.623, 1145, 1225)      # Ecke und Bildpunkte: der ganze Hof, denn innerhalb wachsen Halme nur auf den Feldern


def main(ziel):
    felder = [([plan.welt(p) for p in u], [[plan.welt(p) for p in l] for l in ls]) for _, u, ls in plan.rasen()]
    x0, z0, w, h = RECHTECK
    feld, loch = Image.new('1', (w * FEIN, h * FEIN)), Image.new('1', (w * FEIN, h * FEIN))
    lage = lambda ring: [((x - x0) / PX * FEIN, (z - z0) / PX * FEIN) for x, z in ring]
    for u, ls in felder:
        ImageDraw.Draw(feld).polygon(lage(u), fill=1)
        for l in ls:
            ImageDraw.Draw(loch).polygon(lage(l), fill=1)
    feld, loch = np.asarray(feld), np.asarray(loch)
    m = PX / FEIN
    # Abstand mit Vorzeichen, in Metern: innen positiv
    ab = lambda b: (distance_transform_edt(b) - distance_transform_edt(~b)) * m
    rand, band = ab(feld), -ab(loch)
    d = np.minimum(rand, band)
    mitte = lambda q: np.asarray(Image.fromarray(q.astype(np.float32)).resize((w, h), Image.BOX))
    d, frei = mitte(d), np.minimum(mitte(rand) - AM_RAND, mitte(band) - AM_BAND)
    g = np.where(frei > 0, 1.0, .5 + (STREIF - UNTER) / 2 * np.clip(d / (PX / 2), -1, 1))
    im = Image.fromarray((g * 255).round().astype(np.uint8))
    buf = io.BytesIO()
    im.save(buf, 'PNG', optimize=True)
    with open(ziel, 'w') as f:
        json.dump([{'ort': [x0, z0, w * PX, h * PX], 'hoehe': round(plan.RASEN_Y, 3), 'png': base64.b64encode(buf.getvalue()).decode()}], f)
    print(f'{(g > .5).sum() * PX * PX:.0f} m² Rasen, davon {(g > .55).sum() * PX * PX:.0f} m² mit Halmen, {w} x {h} Bildpunkte, {len(buf.getvalue()) / 1024:.0f} KB')


if __name__ == '__main__':
    main(sys.argv[1])
