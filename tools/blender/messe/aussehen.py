"""Aussehen der historischen Häuser am Messegelände, für die es kein eigenes Modell gibt: weißer Rauputz, Biberschwanzdächer, Sprossenfenster.

    python aussehen.py

Schreibt godot/assets/models/messe/aussehen.json (Kennung des Hauses -> Felder wie in FacadeVorgaben und BuildingFix.LOOK_GID). Die Karte führt die
Schlachthofbauten als Industriehallen, der Fassadenbau gab ihnen deshalb Trapezblech. Grundriss, Trauf- und Dachform bleiben die des LoD2.

Belegt durch freie Fotos bei Wikimedia Commons (nur angesehen): Putzfarbe, Dachfarbe, Fensterreihen der mit einem Dateinamen versehenen Häuser. Die
übrigen folgen derselben Bauzeit (1906 bis 1910, Hans Erlwein) und der Dachfarbe im Luftbild 2024. ANNAHME: genaue Achsmaße ohne Foto.
"""
import json
import os

WEISS, CREME, GRAU = "ebe3d0", "e4d6b8", "d9d4c8"
ROT, BRAUN, BLECH = "#b4532f", "#6e4a3b", "#8b9092"
BASIS = {"style": 0, "era": 7, "wall": WEISS, "trim": "ddd2ba", "roof": ROT, "eg": {}, "verdachung": 0, "stein": 0, "erker": [], "balkon": [], "sauber": 1}
WOHN = {**BASIS, "fh": 3.5, "y0": 1.0}
# Stall- und Werkbauten: eine hohe Fensterreihe über dem Steinsockel
STALL = {**BASIS, "fh": 5.2, "y0": 0.5, "rows": 1, "pitch": 3.6, "ww": 1.5, "wh": 2.3, "wy": 1.1, "gauben": 0}
# Unter 5,9 m Traufhöhe passt die hohe Reihe nicht unter das Dach, das Spiel ließe die Wand dann leer. Deshalb zwei niedrigere Fassungen
STALL_N = {**STALL, "fh": 3.4, "wh": 2.0, "wy": 1.05}
STALL_K = {**STALL, "fh": 2.4, "y0": 0.4, "wh": 1.3, "wy": 0.95, "ww": 1.2}
WERK2 = {**BASIS, "fh": 3.7, "y0": 0.6, "pitch": 3.2, "ww": 1.3, "wh": 1.8, "wy": 1.0, "gauben": 0}
HAUS = {
    # Schauseite an der Flutrinne, Messering 1 bis 5 (DD-Schlachthof-1.jpg, Messering 3 bis 5 Friedrichstadt, Schlachthofring wohnhäuser.jpg)
    "DESNATPU1000HhUl": {**WOHN, "laeden": 1},
    "DESNATPU1000FWnI": {**WOHN, "laeden": 1},
    "DESNATPU1000HhAL": {**WOHN, "laeden": 1},
    "DESNATPU1000I9Vm": {**WOHN, "laeden": 1},
    "DESNATPU1000Dqvd": {**WOHN, "laeden": 1, "fh": 3.7, "y0": 1.4},
    "DESNATPU1000DLNd": {**WOHN},
    "DESNATPU1000GYjC": {**WOHN},
    "DESNATPU1000C5VI": {**WOHN},
    # Börse mit Eckbau, Pforte (DD-Messe-Börse-1.jpg, Messering 7 und 6 Friedrichstadt)
    "DESNATPU1000EH7a": {**WOHN, "fh": 4.1, "y0": 1.5, "ww": 1.3, "wh": 2.2, "pitch": 3.1, "laeden": 0},
    "DESNATPU1000CNhF": {**WOHN, "fh": 3.0, "y0": 0.5, "laeden": 0},
    # Zur Messe 3 und Haltestellenpavillon (Zur Messe 3 Friedrichstadt 1.JPG, DD-Messe-Haltestelle.jpg)
    "DESNATPU1000DXJQ": {**WOHN, "fh": 3.0, "y0": 0.6, "gauben": 0},
    "DESNATPU1000GrRu": {**WOHN, "fh": 3.0, "y0": 0.3, "gauben": 0},
    "DESNATPU1000IBtc": {**WOHN, "fh": 3.0, "y0": 0.3, "gauben": 0},
    "DESNATPU1000EbcR": {**WOHN, "fh": 3.6, "y0": 0.3, "gauben": 0},
    # Futterställe (DD-Ostra-Studios.jpg, Messering 8 Friedrichstadt)
    "DESNATPU1000Cg3j": {**STALL, "roof": BLECH},
    "DESNATPU1000Hu5Z": {**STALL},
    "DESNATPU1000DChW": {**STALL},
    "DESNATPU1000HWmS": {**STALL_N}, "DESNATPU1000Cqd7": {**STALL}, "DESNATPU1000Cxx2": {**STALL}, "DESNATPU1000FzEO": {**STALL_K}, "DESNATPU1000Eo0V": {**STALL_K},
    "DESNATPU1000G8ha": {**STALL_N}, "DESNATPU1000DlJR": {**WERK2}, "DESNATPU1000B4WV": {**STALL_N}, "DESNATPU1000GXC4": {**STALL_N}, "DESNATPU1000Jczb": {**STALL_K},
    "DESNATPU1000IwIn": {**STALL_N}, "DESNATPU1000DXEA": {**STALL_N}, "DESNATPU1000EWjt": {**STALL_N}, "DESNATPU1000DLnQ": {**STALL_N}, "DESNATPU1000CFyk": {**STALL_N, "roof": BRAUN},
    "DESNATPU1000F0Wo": {**STALL_N}, "DESNATPU1000ILdq": {**STALL_N, "roof": BRAUN},
    # nicht saniert (Fotos vom März 2019): fleckiger Putz, dunkle Dächer
    "DESNATPU1000HRFB": {**STALL, "wall": CREME, "roof": BRAUN, "sauber": 0}, "DESNATPU1000Je7v": {**STALL_N, "wall": CREME, "roof": BRAUN, "sauber": 0},
    "DESNATPU1000Cyel": {**STALL_N, "wall": CREME, "roof": BRAUN, "sauber": 0}, "DESNATPU1000Bxlv": {**STALL_K, "wall": CREME, "roof": BRAUN, "sauber": 0},
    # Kühlhaus und Nebenbauten (20190320275MDR Gewerbebauten am Messering.jpg), Fettschmelze
    "DESNATPU1000IoSZ": {**WERK2, "wall": WEISS, "roof": BRAUN, "fh": 4.2, "pitch": 4.2, "ww": 1.1, "wh": 1.4},
    "DESNATPU1000BIdV": {**WERK2, "roof": BRAUN}, "DESNATPU1000CmFI": {**WERK2, "roof": "#5b5f62"}, "DESNATPU1000INAr": {**WERK2, "roof": "#6b6d6e"},
    "DESNATPU1000EMKw": {**WERK2, "roof": "#6b6d6e"}, "DESNATPU1000Iytx": {**WERK2, "roof": "#6b6d6e"},
    "DESNATPU1000GP2X": {**WERK2, "fh": 4.0, "roof": ROT}, "DESNATPU1000Ceao": {**WERK2}, "DESNATPU1000G5pr": {**WERK2}, "DESNATPU1000FA1h": {**WERK2, "roof": BRAUN},
    "DESNATPU1000GWGO": {**WERK2},
}

ziel = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../godot/assets/models/messe/aussehen.json")
with open(ziel, "w") as f:
    json.dump({k: {a: b for a, b in v.items() if a != "eg"} for k, v in HAUS.items()}, f, separators=(",", ":"), sort_keys=True)
    f.write("\n")
print(len(HAUS), "Häuser")
