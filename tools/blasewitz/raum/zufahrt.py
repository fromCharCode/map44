"""Einzelne Garagenzufahrten in Blasewitz, die Luftbildeinteilung und Zaunlauf nicht erkennen: Pflaster im Boden und ein Tor im Zaun.

    python zufahrt.py

Nach rasen.py und einfriedung.py laufen lassen. Setzt die Fläche als Klasse Pflaster in godot/assets/strasse/belag/<kachel>.json (1 m je Punkt) und teilt den Zaun des
Hauses in godot/assets/stadtteile/gaerten/<kachel>.json: Zwischen die Stücke kommt eine Einfahrt (Art 6, zwei Torflügel, siehe vorgarten.gd). Ein zweiter Lauf ändert nichts.
"""
import base64
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

GODOT = Path(__file__).resolve().parents[3] / "godot" / "assets"
PFLASTER = 4 * 2                                        # gespeichert als 4 * Klasse, Klasse G_PFLASTER aus tools/wegebelag.py
# Kennung des eingefriedeten Hauses, Kachel, Fläche von der Grenze bis zum Garagentor, Tor: Lage auf dem Zaunzug in Metern ab seinem Anfang (von, bis)
ZUFAHRTEN = {
    # Maystraße 25: helle befestigte Fläche vor Haus und Garage im Luftbild der Stadt. ANNAHME: Lage und Breite des Tors, Pflaster
    "Maystraße 25": ("DESNATPU1000I4JT", "416_5654", [[5650.6, 1147.2], [5652.8, 1149.7], [5655.9, 1145.9], [5657.4, 1143.6], [5659.4, 1140.4], [5656.1, 1138.9], [5653.3, 1143.4]], (0.0, 3.2)),
}


def boden(kachel, flaeche):
    e, n = map(int, kachel.split("_"))
    x0, z0 = e * 1000 - 411000, 5656200 - (n + 2) * 1000
    fn = GODOT / "strasse" / "belag" / (kachel + ".json")
    js = json.loads(fn.read_text(encoding="utf-8"))
    a = np.array(Image.open(io.BytesIO(base64.b64decode(js["png"]))).convert("RGB"))
    im = Image.new("1", (a.shape[1] * 4, a.shape[0] * 4))
    ImageDraw.Draw(im).polygon([((x - x0) * 4, (z - z0) * 4) for x, z in flaeche], fill=1)
    m = np.asarray(im).reshape(a.shape[0], 4, a.shape[1], 4).mean((1, 3)) >= 0.45
    neu = int((m & (a[..., 0] != PFLASTER)).sum())
    if neu:
        a[..., 0][m] = PFLASTER
        buf = io.BytesIO()
        Image.fromarray(a).save(buf, "PNG", optimize=True)
        js["png"] = base64.b64encode(buf.getvalue()).decode()
        fn.write_text(json.dumps(js), encoding="utf-8")
    return neu


def tor(kachel, gid, von, bis):
    fn = GODOT / "stadtteile" / "gaerten" / (kachel + ".json")
    zuege = json.loads(fn.read_text(encoding="utf-8"))
    if any(z[0] == gid and z[1] == 6 for z in zuege):
        return False
    i = max((i for i, z in enumerate(zuege) if z[0] == gid), key=lambda i: len(zuege[i][4]))
    zug = zuege[i]
    p = np.array(zug[4]).reshape(-1, 2)
    s = np.r_[0.0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    ort = lambda w: np.array([np.interp(w, s, p[:, 0]), np.interp(w, s, p[:, 1])])  # noqa: E731
    stueck = lambda a, b: [ort(a), *p[(s > a) & (s < b)], ort(b)]  # noqa: E731
    neu = []
    for a, b in ((0.0, von), (bis, s[-1])):
        if b - a > 0.6:
            neu.append(zug[:4] + [np.round(np.ravel(stueck(a, b)), 2).tolist()] + zug[5:])
    neu.append([gid, 6, 0, 0, np.round(np.r_[ort(von), ort(bis)], 2).tolist(), zug[5]])
    zuege[i:i + 1] = neu
    fn.write_text("[\n" + ",\n".join(json.dumps(z, separators=(",", ":")) for z in zuege) + "\n]\n", encoding="utf-8")
    return True


if __name__ == "__main__":
    for name, (gid, kachel, flaeche, (von, bis)) in ZUFAHRTEN.items():
        print(name, "Pflaster neu %d m²," % boden(kachel, flaeche), "Tor gesetzt" if tor(kachel, gid, von, bis) else "Tor schon da")
