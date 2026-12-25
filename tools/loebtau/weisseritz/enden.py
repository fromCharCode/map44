"""Deckenden der vier Straßenbrücken über die Weißeritz in Löbtau, damit Boden und Borde auf Deckhöhe anschließen.

Rechnet mit tools/blender/bruecken/enden.py und dessen Verfahren, nur mit eigener Brückenliste. Ergebnis:
godot/assets/models/loebtau/weisseritz/enden.json, gelesen von elb_bridge_ends.gd, sobald die Datei dort unter MORE steht.

Aufruf: python enden.py <Ordner der Kartendaten>
"""
import json
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
WERK = os.path.join(HIER, "..", "..", "blender", "bruecken", "enden.py")
teile = open(WERK, encoding="utf-8").read().split("\nNUR = ")
assert len(teile) == 2, "Aufbau von enden.py hat sich geändert"
raum = {"__name__": "enden", "__file__": WERK}
exec(compile(teile[0], WERK, "exec"), raum)
raum["MODELLE"] = os.path.join(HIER, "..", "..", "..", "godot", "assets", "models", "loebtau", "weisseritz")
# Enden: s, t der Mitte, Richtung nach außen, halbe Breite (abgelesen an den Decks der Kachel, Luftbild darunter)
ENDEN = {
    "altplauen": ("408_5654", [(-17.8, 1.4, -1, 0, 7.4), (18.0, -1.4, 1, 0, 7.4)]),
    "wuerzburger": ("408_5654", [(-20.0, -3.2, -1, 0, 7.0), (17.4, -3.2, 1, 0, 7.0)]),
    "oederaner": ("408_5654", [(-16.4, 0.7, -1, 0, 7.5), (17.5, 0.8, 1, 0, 7.5)]),
    "wernerstrasse": ("408_5654", [(-25.6, -0.2, -1, 0, 8.0), (25.7, -0.2, 1, 0, 8.0)]),
}
raum["LOD2"] = {"altplauen": ["DESNATPU10001IN1"], "wuerzburger": ["DESNATPU10002CAS"], "oederaner": ["DESNATPU10001Gkk"], "wernerstrasse": ["DESNATPU100019jd"]}
raum["EBEN"], raum["FLUEGEL"], raum["UNTEN"] = {}, {}, {}
sys.argv = sys.argv[:2]
aus = {}
for name, e in ENDEN.items():
    raum["ENDEN"] = {name: e}              # einzeln, denn das Werkzeug ersetzt die Einträge einer Kachel
    exec(compile("\nNUR = " + teile[1], WERK, "exec"), raum)
    for kachel, liste in raum["res"].items():
        aus.setdefault(kachel, []).extend(liste)
json.dump(aus, open(os.path.join(raum["MODELLE"], "enden.json"), "w"), separators=(",", ":"))
