"""Schreibt das Modell des Rudolf-Harbig-Stadions: python3 tools/blender/dynamo/bauen.py (nur numpy und Pillow, kein Blender)

  stadion.glb    Netze <Teil>_<Stufe>: immer, weit, mittel, fein (Sichtweiten in scripts/dynamo.gd), fern (Sitzreihen aus der Ferne), kollision
  sitze.json     Sitzreihen für die Einzelsitze und der Sitzplan mit den Farben
  zeichen.png    Zeichentafel für Beschriftungen
"""
import json
import os

import hof
import huelle
import ring
import schuessel

ORT = os.path.dirname(os.path.abspath(__file__))
SPIEL = os.path.join(ORT, "../../../godot/assets")
ZIEL = os.path.join(SPIEL, "models/dynamo")


def main():
    os.makedirs(ZIEL, exist_ok=True)
    ring.schriftbild(os.path.join(ZIEL, "zeichen.png"), os.path.join(SPIEL, "fonts/NotoSans-CondensedBold.ttf"))
    b = hof.bauen(huelle.bauen(schuessel.bauen()))
    b.t = {k: n for k, n in b.t.items() if n.teile}
    ring.schreibe(os.path.join(ZIEL, "stadion.glb"), b.t)
    plan = ["".join(b.bild.get((x, i), ".") for x in range(b.spalte)) for i in range(38)]
    with open(os.path.join(ZIEL, "sitze.json"), "w") as f:
        json.dump({"plan": plan, "reihen": b.sitze}, f, separators=(",", ":"))
    print("Sitze", b.zahl, "Spalten", b.spalte)
    return b


if __name__ == "__main__":
    main()
