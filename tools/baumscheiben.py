#!/usr/bin/env python3
"""Aussparungen der Baumscheiben aus splat0 wieder schließen, Pflaster unter Baumgruppen herausnehmen.

tools/vegetation.py hat unter jedem Katasterbaum im Gehweg ein Rechteck von gut 2 m aus dem Belag genommen (Gehweg und Platz auf
höchstens 55 gesenkt, darunter kam Wiese zum Vorschein). Beim weichen Vergrößern der 0,5-m-Karte wurde daraus ein grünes Oval. Die
Scheiben zeichnet jetzt godot/scripts/baumscheiben.gd als eigene Flächen, der Belag läuft darunter durch.

Nur Pixel mit genau dem Wert 55 im Rechteck eines Katasterbaums werden ersetzt, und zwar aus den Werten ringsum. Kleinere Werte
stammen vom Rand des Belags und bleiben stehen, die Bordsteinkante ändert sich also nicht. Ein zweiter Lauf ändert nichts mehr.

Liegt ringsum weniger als 60 % Belag, bleibt die Aussparung: Der Baum steht am Rand einer Wiese und die Bucht gehört zu ihr. Dieselbe
Regel wendet das Spiel an (baumscheiben.gd _auf_belag), damit jede geschlossene Stelle auch eine Scheibe bekommt.

Baumgruppen (mindestens zwei Nachbarn näher als 4 m) auf Restflächen der Straßenparzelle sind Gehölze, dort lag Pflaster nur, weil
vegetation.py Rasen unter Kronen nicht erkennt. Einzelne Grünstreifen unter Straßenbäumen lassen sich am Farbluftbild nicht sicher von
Pflaster trennen (ein Drittel der Gehwege würde grün), sie bleiben unverändert.

Aufruf: baumscheiben.py <kachelordner> <ausgabe/splat0.png>
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

ORIGIN_E, ORIGIN_N = 411000.0, 5656200.0
SPUR = 55          # 255 - 200, siehe vegetation.py
SUCHE = 6          # Pixel um den Baum; das Rechteck reicht 3 weit, manche Bäume wurden danach noch verschoben
RAND = 8           # der Rest liefert die Werte ringsum
BELAG = 0.6        # Anteil der Umgebung in 1,8 m Abstand, der befestigt sein muss
GRUPPE = 4.0       # Meter
RING = [(1.8 * np.cos(w), 1.8 * np.sin(w)) for w in np.arange(16) * np.pi / 8]


def belag_ringsum(s0, x, y, f):
    """Anteil befestigter Punkte (Straße, Gehweg, Platz) auf einem Kreis um den Baum."""
    h, b = s0.shape[:2]
    saum = int(np.ceil(1.8 * f)) + 1
    mx, my = min(max(int(x), saum), b - 1 - saum), min(max(int(y), saum), h - 1 - saum)      # am Kachelrand rückt der Ring nach innen
    n = sum(s0[my + round(dy * f), mx + round(dx * f), :3].max() > 127 for dx, dy in RING)
    return n / len(RING)


def gehoelze(s0, trees, e_km, n_km):
    """Platzpflaster unter Baumgruppen entfernen; Rückgabe: Fläche in m²."""
    f = s0.shape[0] / 2000.0
    ort = np.array([[t[0] - (e_km * 1000.0 - ORIGIN_E), t[1] - (ORIGIN_N - (n_km + 2) * 1000.0)] for t in trees]) if trees else np.zeros((0, 2))
    if len(ort) < 3:
        return 0.0
    dicht = cKDTree(ort).query_ball_point(ort, GRUPPE, return_length=True) >= 3
    marke = np.zeros(s0.shape[:2], bool)
    for x, y in (ort[dicht] * f).astype(int):
        if 0 <= y < marke.shape[0] and 0 <= x < marke.shape[1]:
            marke[y, x] = True
    if not marke.any():
        return 0.0
    flaeche = ndimage.distance_transform_edt(~marke) <= 5.0 * f          # zusammenwachsen lassen, dann wieder auf 3 m zurück
    flaeche = ndimage.distance_transform_edt(flaeche) > 2.0 * f
    platz = s0[:, :, 2] > 127
    fest = (s0[:, :, 0] > 127) | (s0[:, :, 1] > 127) | (s0[:, :, 3] > 127)
    weg = flaeche & platz & ~fest
    weich = ndimage.gaussian_filter(weg.astype(np.float32), 0.8)
    s0[:, :, 2] = np.where(fest, s0[:, :, 2], np.minimum(s0[:, :, 2], np.rint(255 * (1 - weich)))).astype(np.uint8)
    return float(weg.sum()) / f ** 2


def fuellen(s0, trees, e_km, n_km):
    """s0 (H, B, 4) uint8 an Ort und Stelle ändern; Rückgabe: Zahl der geschlossenen Scheiben."""
    f = s0.shape[0] / 2000.0
    x0 = e_km * 1000.0 - ORIGIN_E
    z0 = ORIGIN_N - (n_km + 2) * 1000.0
    zahl = 0
    for t in trees:
        if len(t) < 7:                       # nur Katasterbäume bekamen eine Scheibe
            continue
        px, py = int((t[0] - x0) * f), int((t[1] - z0) * f)
        if not (0 <= px < s0.shape[1] and 0 <= py < s0.shape[0]):
            continue
        if belag_ringsum(s0, (t[0] - x0) * f, (t[1] - z0) * f, f) < BELAG:
            continue
        ay, ax = max(py - RAND, 0), max(px - RAND, 0)
        fenster = s0[ay:py + RAND + 1, ax:px + RAND + 1]
        nah = np.zeros(fenster.shape[:2], bool)
        nah[max(py - SUCHE - ay, 0):py - ay + SUCHE + 1, max(px - SUCHE - ax, 0):px - ax + SUCHE + 1] = True
        neu = False
        for k in (1, 2):
            w = fenster[:, :, k].astype(np.float32)
            loch = nah & (w == SPUR)
            if loch.sum() < 3:
                continue
            w[loch] = np.median(w[~loch])
            # Mittel der vier Nachbarn, bis sich nichts mehr ändert: gleichmäßiger Übergang zwischen den Werten ringsum
            for _ in range(60):
                g = np.pad(w, 1, mode="edge")
                m = (g[:-2, 1:-1] + g[2:, 1:-1] + g[1:-1, :-2] + g[1:-1, 2:]) * 0.25
                w[loch] = m[loch]
            wert = np.rint(w).astype(np.uint8)
            wert[loch & (wert == SPUR)] = SPUR + 1          # sonst hielte ein zweiter Lauf den Wert für eine Scheibe
            fenster[:, :, k][loch] = np.maximum(wert[loch], SPUR + 1)
            neu = True
        zahl += neu
    return zahl


if __name__ == "__main__":
    from PIL import Image
    ordner = Path(sys.argv[1])
    e, n = map(int, ordner.name.split("_"))
    bild = np.array(Image.open(ordner / "splat0.png"))
    baeume = json.loads((ordner / "city.json").read_text())["trees"]
    zahl = fuellen(bild, baeume, e, n)
    gross = gehoelze(bild, baeume, e, n)
    Path(sys.argv[2]).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(bild).save(sys.argv[2], optimize=False, compress_level=3)
    print(f"{ordner.name}: {zahl} Baumscheiben geschlossen, {gross:.0f} m² Pflaster unter Baumgruppen entfernt")
