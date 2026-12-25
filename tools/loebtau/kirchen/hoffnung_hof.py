"""Hoffnungskirche Löbtau, Einfriedung und Garten: Lattenzaun mit Sandsteinpfosten zur Clara-Zetkin-Straße, Torpfeiler, Schaukasten, Garten am
Glockenturm.

Lagen aus Luftbild und OpenStreetMap, Höhen und Form aus vier Fotos. Die Hecken setzt loebtau_kirchen.gd. Weggelassen: Plastik im Vorgarten
(kein brauchbares Bild).
"""
from umfeld import *

O = Ort(-2520.0, 1335.0, 24.5)
INFO = {"file": "hoffnung_hof.glb", "x": O.x, "z": O.z, "y": O.y, "yaw": 0.0, "teilhoehe": 40.0, "zelle": 60.0, "boden": None, "glied": .10,
        "notes": "Hoffnungskirche Löbtau: Lattenzäune, Torpfeiler, Schaukasten, Garten am Glockenturm"}
OST = [(-2509.6, 1354.3), (-2474.1, 1351.7)]
WEST = [(-2514.3, 1354.8), (-2553.6, 1357.8)]


def bau():
    g = Geo()
    lattenzaun(g, O, OST, 1.42, latte=.05, luecke=.055, feld=2.55, pb=.20)
    pfeiler(g, O, OST[1], .20, 1.54, mat='PfostenZaun', kappe=None, dreh=4)
    lattenzaun(g, O, WEST, .82, latte=.05, luecke=.06, feld=2.6, pb=.10, ph=.02, pfosten='LattenGrau')
    for q in ((-2510.0, 1354.35), (-2514.0, 1354.75)):
        pfeiler(g, O, q, .34, 1.62, mat='PfostenZaun', kappe='KappeAnnen', dreh=4, spitz=.05)
    schaukasten(g, O, (-2516.2, 1354.1), 1.35, 1.05, 86, fuss=.95)
    lattenzaun(g, O, [(-2511.5, 1303.9), (-2503.0, 1304.4)], 1.0, feld=2.2, pb=.10, ph=.0, pfosten='LattenGrau')
    lattenzaun(g, O, [(-2501.8, 1304.5), (-2488.2, 1305.3)], 1.0, feld=2.2, pb=.10, ph=.0, pfosten='LattenGrau')
    lattenzaun(g, O, [(-2503.0, 1304.4), (-2503.3, 1305.5)], .95, feld=2.2, pb=.10, ph=.0, pfosten='LattenGrau')      # Pforte, offen
    beet(g, O, [(-2501.0, 1316.4), (-2492.6, 1316.9), (-2492.0, 1331.8), (-2500.4, 1331.2)], .09, .09, 'KanteStein', 'MulchDunkel')
    return g


def umriss():
    g = Geo()
    vor, lmlib.GROB = lmlib.GROB, True                       # als Band, einzelne Latten sprengen die Grenze der Umrissstufe
    lattenzaun(g, O, OST, 1.42, feld=12, pfahl=False)
    lattenzaun(g, O, WEST, .82, feld=14, pfahl=False)
    lmlib.GROB = vor
    return g
