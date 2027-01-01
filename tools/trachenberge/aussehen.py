"""Vorgaben für den Fassadenbau je Haus -> godot/assets/models/trachenberge/aussehen.json {gid: look}

  aussehen.py <Kartenordner tiles>       (liest messwerte.json, siehe messen.py)

FOTO: nach frei lizenzierten Fotos der Reihe 17.6.2.40 bei Wikimedia Commons (2022), REHE: nach den Fotos der Denkmalliste zur Rehefelder Straße (2011 bis 2023). Nur angesehen. Schlüssel siehe FacadeVorgaben.
Dazu kommt die Mansarde: Wo das LoD2 die steile Dachfläche als senkrechte Wand bis zum Knick führt, senkt MANSARDE die Traufe auf den Wert aus dem DOM1.
"""
import collections
import json
import math
import os
import statistics
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
ZIEL = os.path.normpath(os.path.join(HIER, "..", "..", "godot", "assets", "models", "trachenberge", "aussehen.json"))
SCHIEFER, ZIEGEL, ROT = "#46484c", "#7e3f31", "#96492f"
P, K = dict(style=0, era=4), dict(style=6, era=4)                  # Putz und Klinker der Gründerzeit
REFORM = dict(style=0, era=5)                                       # Putzbauten um 1905 bis 1914
FOTO = {
    "Rehefelder Straße 32": {**K, "wall": "c9a878", "trim": "d3c19c", "roof": ROT, "st": 3, "gauben": 1, "verdachung": 2, "eg": {"wall": "c4b390", "layer": 2}},
    "Rehefelder Straße 34": {**P, "wall": "e2cfae", "trim": "d6c5a2", "roof": SCHIEFER, "st": 3, "gauben": 1},
    "Rehefelder Straße 36": {**K, "wall": "a0523a", "trim": "cdb68c", "roof": SCHIEFER, "st": 3, "gauben": 1},
    "Rehefelder Straße 38": {**K, "wall": "c2a27a", "trim": "cdbb95", "roof": SCHIEFER, "st": 3, "gauben": 1, "verdachung": 2},
    "Rehefelder Straße 45": {**P, "wall": "e6d3a4", "trim": "d8c9a4", "roof": ZIEGEL, "st": 3, "gauben": 1},
    "Rehefelder Straße 47": {**P, "wall": "efede8", "trim": "d3c5a6", "roof": ZIEGEL, "st": 3, "gauben": 1, "verdachung": 0},
    "Rehefelder Straße 49b": {**P, "wall": "f1efea", "trim": "d8caa9", "roof": "#a85a33", "st": 3, "gauben": 1, "verdachung": 0},
    "Rehefelder Straße 59": {"wall": "c9b083", "roof": "#6a3a2e"},
    "Rehefelder Straße 61": {"wall": "d6b777", "roof": "#96482f"},
    "Trachenberger Straße 17": {**K, "wall": "cda27c", "trim": "c6ab84", "roof": SCHIEFER, "st": 3, "gauben": 1, "verdachung": 3, "eg": {"wall": "d8ae9b", "layer": 1}},
    "Trachenberger Straße 23": {**REFORM, "wall": "eeeae2", "trim": "c9b9a0", "roof": "#b2532f", "zwerch": 1, "erker": 1, "fachwerk": 1},
    "Trachenberger Straße 33": {**K, "wall": "d2b190", "trim": "dccdb0", "roof": SCHIEFER, "st": 3, "gauben": 1, "verdachung": 2, "eg": {"wall": "e6dfcd", "layer": 1}},
    "Trachenberger Straße 49": {**K, "wall": "a5522f", "trim": "d9c9a6", "roof": ZIEGEL, "st": 4, "gauben": 1, "eg": {"wall": "e6dfcf", "layer": 1}},
    "Trachenberger Straße 55": {**P, "wall": "e2dcb6", "trim": "dccfab", "roof": "#8a4030", "st": 4, "turm": 1, "verdachung": 2},
    "Trachenberger Straße 61": {**P, "wall": "eeece6", "trim": "d9cfb8", "roof": SCHIEFER, "st": 3, "gauben": 1},
    "Trachenberger Straße 81": {"style": 0, "era": 7, "wall": "e0ae74", "trim": "e8dcc4", "roof": "#a04e30", "gauben": 1},
    "Döbelner Straße 3": {**P, "wall": "e5dbc6", "trim": "d5c7aa", "roof": SCHIEFER, "st": 2, "gauben": 2},
    "Döbelner Straße 22b": {"style": 3, "era": 12, "wall": "efeeeb"},
    "Döbelner Straße 23": {"style": 3, "era": 12, "wall": "b4b2ba"},
    "Döbelner Straße 76": {**REFORM, "wall": "e0b650", "trim": "e6d3a0", "roof": "#a04b30", "st": 3, "turm": 1, "zwerch": 1},
    "Döbelner Straße 100": {"style": 0, "era": 7, "wall": "e9d6ae", "trim": "ead9b6", "roof": "#8a4a35", "st": 3, "laeden": 1, "gauben": 1},
    "Hubertusstraße 31": {**REFORM, "wall": "e6e0d4", "trim": "d9ccb2", "roof": "#a35d3d", "zwerch": 1, "gauben": 1},
    "Hubertusstraße 34": {**K, "wall": "c4984f", "trim": "cdb88e", "roof": SCHIEFER, "st": 3, "turm": 1, "zwerch": 1, "gauben": 1},
    "Hubertusstraße 40": {**REFORM, "wall": "ece2c2", "trim": "e2d3ae", "roof": "#96482f", "gauben": 1},
    "Wilder-Mann-Straße 13": {**REFORM, "wall": "e8dec6", "trim": "cdb68c"},
    "Wilder-Mann-Straße 25": {"wall": "ae8b6d", "trim": "cdbb9a", "roof": "#8a4a38", "zwerch": 1, "erker": 1},
    "Wilder-Mann-Straße 27": {**REFORM, "wall": "e1d8b8", "trim": "d9caa4", "roof": "#94503a", "zwerch": 1},
    "Wilder-Mann-Straße 29": {"wall": "ece9e1", "trim": "d8cdb8"},
    "Wilder-Mann-Straße 34": {**REFORM, "wall": "d99c5c", "trim": "e0cda6", "roof": "#6a4238", "fachwerk": 1, "zwerch": 1},
    "Wilder-Mann-Straße 47": {**REFORM, "wall": "d8c09a", "trim": "cdb68f", "roof": "#7d3c33", "fachwerk": 1, "zwerch": 1},
    "Wilder-Mann-Straße 52": {**REFORM, "wall": "b4573e", "trim": "dbcbb0", "roof": SCHIEFER, "st": 3, "zwerch": 1, "gauben": 1},
    "Schützenhofstraße 17": {"wall": "dab45e", "roof": "#7a4636"},
    "Schützenhofstraße 37": {**P, "wall": "dcc598", "trim": "d6c4a0", "roof": SCHIEFER, "st": 2, "gauben": 1},
    "Schützenhofstraße 52": {"wall": "ece0b4", "roof": "#ac5a3c"},
    "Schützenhofstraße 70": {"wall": "efdfb0", "roof": "#a2664a", "laeden": 1},
    "Schützenhofstraße 76": {"wall": "e9dcb0", "roof": "#6b4a3c"},
    "Schützenhofstraße 78": {"wall": "dec09c", "roof": "#5c4238", "laeden": 1, "gauben": 1},
    "Schützenhofstraße 86": {"wall": "ead78e", "roof": "#5f4a42", "laeden": 1},
    "Schützenhofstraße 88": {"wall": "e6e6e4", "roof": "#6b574c"},
    "Schützenhofstraße 119": {"wall": "e8ddb6"},
    "Schützenhofstraße 163": {"wall": "f0efec", "roof": "#a2573a", "gauben": 1},
}
# Rehefelder Straße nach den freien Fotos der Denkmalliste („Rehefelderstr.. dresden.JPG“ von 2011, „Rehefelder Strasse .. Zentralperspektive 2023“), jedes Haus einzeln zu sehen. Belegt sind Klinker oder
# Putz, Farbton, Erdgeschoss aus Sandstein, Geschosszahl, Gauben, Verdachungen und Dachfarbe. Nr. 31, 82, 84, 88 und 92 stehen nur am Rand der Bilder. ANNAHME: Höhe der Mansarde, siehe schraege()
WERK = {"wall": "c4b592", "layer": 2}
REHE = {
    "1": {**P, "wall": "8f7b64", "trim": "8c7c67", "roof": SCHIEFER, "st": 3, "gauben": 1, "verdachung": 3},
    "2": {**P, "wall": "e0c09c", "trim": "d2bd97", "roof": SCHIEFER, "st": 3, "gauben": 1},
    "3": {**P, "wall": "dfcf9f", "trim": "cdbf98", "roof": SCHIEFER, "st": 3, "gauben": 1, "verdachung": 2},
    "4": {**P, "wall": "d9ba8e", "trim": "c9b388", "roof": SCHIEFER, "st": 3, "gauben": 1, "verdachung": 2},
    "5": {**P, "wall": "ddd3bd", "trim": "b8a788", "roof": SCHIEFER, "st": 3, "gauben": 1, "verdachung": 2},
    "6": {**P, "wall": "bccab2", "trim": "d2c59b", "roof": SCHIEFER, "st": 3, "gauben": 1, "verdachung": 2, "zwerch": 1},
    "8": {**P, "wall": "e8e6e2", "trim": "dedad2", "roof": SCHIEFER, "st": 3, "gauben": 1, "verdachung": 2, "eg": {"wall": "6d6b68", "layer": 1}},
    "10": {**K, "wall": "c9843f", "trim": "cdb98f", "roof": SCHIEFER, "st": 3, "gauben": 1, "verdachung": 2, "turm": 1, "eg": {"wall": "dccf9f", "layer": 1}},
    "12": {**K, "wall": "c39a58", "trim": "c2b08a", "roof": SCHIEFER, "st": 3, "gauben": 1, "verdachung": 2, "eg": WERK},
    "14": {**K, "wall": "b96a5a", "trim": "c6b28b", "roof": SCHIEFER, "st": 3, "gauben": 1, "verdachung": 1, "eg": WERK},
    "16": {**K, "wall": "b67668", "trim": "c6b591", "roof": SCHIEFER, "st": 3, "gauben": 1, "verdachung": 0, "eg": WERK},
    "17": {**K, "wall": "bd7562", "trim": "c6b896", "roof": SCHIEFER, "st": 3, "gauben": 1, "verdachung": 1},
    "18": {**K, "wall": "cfa697", "trim": "c8b896", "roof": SCHIEFER, "st": 3, "gauben": 1, "verdachung": 1, "eg": WERK},
    "19": {**K, "wall": "c9976c", "trim": "c6b48d", "roof": SCHIEFER, "st": 3, "gauben": 1, "verdachung": 2, "zwerch": 1, "eg": WERK},
    "20": {**K, "wall": "cfa35c", "trim": "c6b288", "roof": SCHIEFER, "st": 3, "gauben": 1, "verdachung": 2, "eg": WERK},
    "21": {**K, "wall": "a9563c", "trim": "bfae88", "roof": SCHIEFER, "st": 3, "gauben": 1, "verdachung": 1, "turm": 1, "eg": {"wall": "b5a47f", "layer": 2}},
    "22": {**K, "wall": "cfae66", "trim": "d3c8ab", "roof": SCHIEFER, "st": 3, "gauben": 1, "verdachung": 3, "eg": {"wall": "d6ccb0", "layer": 2}},
    "24": {**K, "wall": "c9ac92", "trim": "c2b18c", "roof": SCHIEFER, "st": 3, "gauben": 1, "verdachung": 2, "eg": WERK},
    "25": {**P, "wall": "cda6a2", "trim": "c69c98", "roof": "#8a4334", "st": 4, "gauben": 0, "verdachung": 0},
    "26": {**K, "wall": "c99c78", "trim": "c6b48e", "roof": SCHIEFER, "st": 3, "gauben": 1, "verdachung": 1, "turm": 1, "eg": WERK},
    "27": {**REFORM, "wall": "d2b98d", "trim": "a87b6c", "roof": "#8f4433", "st": 3, "gauben": 1, "verdachung": 0},
    "29": {**P, "wall": "cfab8a", "achsen": [[97, 7]], "balkon": [[97, 3, 1, 2, 1]], "trim": "d3c094", "roof": "#a4543a", "st": 3, "gauben": 1, "verdachung": 1, "eg": {"wall": "d6c6a0", "layer": 2}},
    "31": {**P, "wall": "d8b6a8", "trim": "cdbb9c", "roof": SCHIEFER, "st": 3, "gauben": 1},
    "33": {**K, "wall": "9d7d56", "trim": "bdac8a", "roof": SCHIEFER, "st": 3, "gauben": 1, "verdachung": 2, "eg": {"wall": "b0a07e", "layer": 2}},
    "35": {"wall": "cdb7b1"}, "35b": {"wall": "cdb7b1"}, "35c": {"wall": "cdb7b1"}, "37": {"wall": "cdb7b1"}, "37b": {"wall": "cdb7b1"}, "37c": {"wall": "cdb7b1"},
    "39": {"wall": "c39474"}, "39b": {"wall": "c39474"},
    "40": {**K, "wall": "bb9164", "trim": "c0ab84", "roof": SCHIEFER, "st": 3, "gauben": 1, "verdachung": 2, "eg": {"wall": "b99a70", "layer": 2}},
    "58": {**REFORM, "wall": "e9dcc0", "trim": "d3c29e", "roof": SCHIEFER, "turm": 1, "zwerch": 1, "verdachung": 0},
    "60": {**REFORM, "wall": "ccd4c0", "trim": "cdc6a8", "roof": "#7d6b54", "st": 4, "verdachung": 0},
    "64": {**REFORM, "wall": "ddcda2", "trim": "cdbb92", "roof": "#a4543a", "st": 4, "verdachung": 0},
    "74": {**K, "wall": "d2a86a", "trim": "c8b58c", "roof": SCHIEFER, "st": 3, "gauben": 1, "verdachung": 2},
    "76": {**P, "wall": "e8d6a9", "trim": "cdbd97", "roof": SCHIEFER, "st": 3, "gauben": 1, "verdachung": 1},
    "80": {**REFORM, "wall": "dcd9ac", "trim": "cfc8a2", "st": 4, "verdachung": 0},
    "82": {**REFORM, "wall": "e8e4da"}, "84": {**REFORM, "wall": "e3d298"}, "88": {**REFORM, "wall": "e8e3d8"}, "92": {**REFORM, "wall": "e2c1b2"},
    "86": {**REFORM, "wall": "e6d1a0", "trim": "d6c6a0", "st": 4, "verdachung": 0},
    "90": {**K, "wall": "a54b40", "trim": "cbbd9c", "st": 4, "verdachung": 0, "eg": {"wall": "cfc3a6", "layer": 2}},
}
FOTO.update({"Rehefelder Straße " + k: v for k, v in REHE.items()})
# Trachenberger, Hubertus-, Döbelner und Großenhainer Straße ebenso nach den Fotos der Denkmalliste (2011 bis 2016). Mehrere Hausnummern teilen sich ein Bild. "mans": auf dem Foto steile Mansarde mit Gauben
M = dict(gauben=1, mans=1, roof=SCHIEFER, st=3)
SIEDLUNG = {"style": 0, "era": 7}
HELL = lambda w: {"wall": w, "layer": 1}                            # noqa: E731
LISTE = {
    "Trachenberger Straße": {
        "3": {**P, **M, "wall": "e2dcd2", "trim": "cdbf9f", "verdachung": 2}, "5": {**P, **M, "wall": "d9dcb0", "trim": "cdbf9f", "roof": "#6d3c32", "verdachung": 2},
        "6": {**REFORM, "wall": "dccbc2", "trim": "cdbda8", "roof": "#8a4634", "st": 4, "gauben": 1, "verdachung": 0},
        "7": {**P, **M, "wall": "cf977c", "trim": "cdb592", "verdachung": 2}, "9": {**P, **M, "wall": "cf977c", "trim": "cdb592", "verdachung": 2},
        "8": {**P, **M, "wall": "dfe0c9", "trim": "cdbf9f", "verdachung": 1}, "10": {**P, **M, "wall": "d8c490", "trim": "cdbb94", "verdachung": 1},
        "11": {**P, **M, "wall": "e9e4d8", "trim": "cdbd9a", "verdachung": 1}, "13": {**P, **M, "wall": "e9e4d8", "trim": "cdbd9a", "verdachung": 1},
        "12": {**P, **M, "wall": "d9b990", "trim": "c9b28a", "verdachung": 1}, "14": {**P, **M, "wall": "d3ad8d", "trim": "c9b28a", "verdachung": 1},
        "15": {**P, **M, "wall": "e6dfd2", "trim": "cdbb96", "verdachung": 3}, "16": {**P, **M, "wall": "dfbb8f", "trim": "cdb58c", "verdachung": 1}, "18": {**P, **M, "wall": "dfbe70", "trim": "cdb58c", "verdachung": 1},
        "19": {**P, **M, "wall": "ece6d4", "trim": "d2c39f", "verdachung": 1}, "20": {**P, **M, "wall": "e9e6da", "trim": "cdbd9a", "verdachung": 1},
        "22": {**SIEDLUNG, "wall": "e6dcc8", "roof": "#a04c36"}, "22b": {**SIEDLUNG, "wall": "e6dcc8", "roof": "#a04c36"}, "22c": {**SIEDLUNG, "wall": "e6dcc8", "roof": "#a04c36"},
        "24": {**K, **M, "wall": "a84a3c", "trim": "dccfb0", "verdachung": 1, "eg": HELL("dfd3b2")}, "26": {**K, **M, "wall": "a84a3c", "trim": "dccfb0", "verdachung": 1, "eg": HELL("dfd3b2")},
        "27": {**K, **M, "wall": "cfa167", "trim": "cdb58c", "verdachung": 0, "eg": HELL("e2d3aa")}, "29": {**K, **M, "wall": "cfa167", "trim": "cdb58c", "verdachung": 0, "eg": HELL("e2d3aa")},
        "28": {**P, **M, "wall": "e3e4e6", "trim": "cdc0a2", "verdachung": 2}, "30": {**P, **M, "wall": "e3e4e6", "trim": "cdc0a2", "verdachung": 2},
        "35": {**K, **M, "wall": "a5443c", "trim": "d9c8a0", "verdachung": 2, "eg": HELL("e0ca8a")},
        "37": {**K, **M, "wall": "a14c3f", "trim": "d3c5a4", "verdachung": 0, "zwerch": 1, "eg": HELL("dfd8c6")}, "39": {**K, **M, "wall": "a14c3f", "trim": "d3c5a4", "verdachung": 0, "zwerch": 1, "eg": HELL("dfd8c6")},
        "41": {**K, **M, "wall": "b18d58", "trim": "c0aa80", "verdachung": 0, "zwerch": 1, "eg": {"wall": "b7a37e", "layer": 2}}, "43": {**K, **M, "wall": "b18d58", "trim": "c0aa80", "verdachung": 0, "eg": HELL("dcd6c8")},
        "45": {**K, **M, "wall": "983c31", "trim": "dacfb4", "verdachung": 0, "zwerch": 1, "eg": HELL("dcdbce")}, "47": {**K, **M, "wall": "983c31", "trim": "dacfb4", "verdachung": 0, "eg": HELL("dcdbce")},
        "50": {**P, **M, "wall": "e6dcd6", "trim": "b9a988", "verdachung": 2}, "51": {**P, "wall": "c9d1b6", "trim": "c9bd98", "roof": "#8a4030", "st": 4, "turm": 1, "verdachung": 2}, "53": {**P, "wall": "c9d1b6", "trim": "c9bd98", "roof": "#8a4030", "st": 4, "verdachung": 2},
        "54": {**P, **M, "wall": "e8cdc0", "trim": "cdb89a", "verdachung": 2}, "56": {**K, **M, "wall": "cf9f48", "trim": "cdb98f", "turm": 1, "verdachung": 2}, "57": {**P, **M, "wall": "e4e6dc", "trim": "c6b996", "verdachung": 0}, "59": {**P, **M, "wall": "e4e6dc", "trim": "c6b996", "verdachung": 0},
        "58": {**K, "wall": "b77b5e", "trim": "cdbd98", "roof": SCHIEFER, "st": 4, "verdachung": 0, "eg": {"wall": "cdbd98", "layer": 2}}, "60": {**K, "wall": "c79b69", "trim": "c6b288", "roof": SCHIEFER, "st": 4, "verdachung": 2, "eg": {"wall": "c6b288", "layer": 2}},
        "62": {**K, "wall": "bf774d", "trim": "c9b78e", "roof": SCHIEFER, "st": 4, "verdachung": 2, "eg": {"wall": "c9b78e", "layer": 2}}, "63": {**P, **M, "wall": "e0aaa4", "trim": "cdb89a", "verdachung": 1},
        "64": {**K, "wall": "cfab82", "trim": "cdbd98", "roof": SCHIEFER, "st": 4, "verdachung": 0, "eg": {"wall": "d2c6a8", "layer": 2}}, "65": {**P, **M, "wall": "c9b98e", "trim": "b9a87f", "turm": 1, "zwerch": 1, "verdachung": 2},
        "66": {**K, "wall": "c98b44", "trim": "d9ccaa", "roof": SCHIEFER, "st": 4, "verdachung": 0}, "68": {**K, "wall": "bb6c58", "trim": "d6c8a6", "roof": SCHIEFER, "st": 4, "verdachung": 2, "eg": {"wall": "e0d4b8", "layer": 2}},
        "70": {**K, "wall": "b0533e", "trim": "d3c5a2", "roof": SCHIEFER, "st": 4, "verdachung": 1, "eg": {"wall": "d9cdb2", "layer": 2}}, "72": {**REFORM, "wall": "e6ddc6", "trim": "bdb08f", "roof": SCHIEFER, "st": 4, "turm": 1, "zwerch": 1, "verdachung": 0},
    },
    "Hubertusstraße": {
        **{k: {**SIEDLUNG, "wall": "e8e3d6", "roof": "#7a4a3a", "klinker": 1} for k in "12 12a 14 16 18 20 22 24 24b 26 26b 28 28b 28c".split()},
        "27": {**P, **M, "wall": "e6d4c1", "trim": "c6b28b", "verdachung": 2}, "29": {**P, "wall": "e8dfcd", "trim": "cdbd9a", "st": 2, "verdachung": 2}, "30": {**K, **M, "wall": "cda76a", "trim": "c6b083", "turm": 1, "verdachung": 2},
        "33": {**REFORM, "wall": "e6dcc2", "trim": "d3c6a8", "roof": "#a04c36", "st": 4, "zwerch": 1, "verdachung": 0}, "35": {**P, **M, "wall": "ead9cf", "trim": "d6c3b0", "zwerch": 1, "verdachung": 2}, "37": {**P, **M, "wall": "ead9cf", "trim": "d6c3b0", "zwerch": 1, "verdachung": 2},
        "36": {"wall": "d6c4a8", "roof": "#7d5a48"}, "38": {"wall": "d6c4a8", "roof": "#7d5a48"}, "41": {**P, **M, "wall": "e9dcc4", "trim": "cdbb94", "verdachung": 1}, "43": {**P, **M, "wall": "e9dcc4", "trim": "cdbb94", "verdachung": 1},
        "42": {**REFORM, "wall": "ebe8e0", "trim": "d3cbb8", "roof": "#a3543c", "zwerch": 1, "verdachung": 0}, "44": {**REFORM, "wall": "e6d4b0", "roof": "#a3543c", "zwerch": 1, "verdachung": 0}, "44b": {**REFORM, "wall": "e6d4b0", "roof": "#a3543c", "zwerch": 1, "verdachung": 0},
        "45": {**REFORM, "wall": "e6dabb", "roof": "#964c38", "verdachung": 0}, "45b": {**REFORM, "wall": "e6dabb", "roof": "#964c38", "verdachung": 0}, "47": {**REFORM, "wall": "e3d6b6", "roof": "#8a4536", "verdachung": 0},
        "48": {**P, **M, "wall": "e8dcba", "trim": "c6b483", "turm": 1, "verdachung": 2}, "49": {**REFORM, "wall": "c9d3c8", "verdachung": 0}, "51": {**REFORM, "wall": "c9d3c8", "verdachung": 0}, "50": {**P, **M, "wall": "decfb0", "trim": "c6b48b", "verdachung": 1}, "52": {**P, **M, "wall": "decfb0", "trim": "c6b48b", "verdachung": 1},
        "53": {**SIEDLUNG, "wall": "e3e0d5"}, "55": {**SIEDLUNG, "wall": "e3e0d5"}, "57": {**SIEDLUNG, "wall": "e3e0d5"}, "54": {**P, **M, "wall": "ece9e0", "trim": "d3cbb8", "verdachung": 2}, "56": {**P, **M, "wall": "ece9e0", "trim": "d3cbb8", "verdachung": 2},
        "58": {**K, **M, "wall": "c7a06e", "trim": "c6b48b", "turm": 1, "verdachung": 2}, "70": {**REFORM, "wall": "e9e2d0", "verdachung": 0},
    },
    "Döbelner Straße": {
        "27": {**REFORM, "wall": "dcdcd5", "trim": "bdb5a2", "roof": "#6b4a42", "fachwerk": 1, "zwerch": 1}, "29": {**REFORM, "wall": "d6c6ad", "trim": "b9ad97", "roof": "#73403a", "fachwerk": 1, "zwerch": 1}, "31": {**REFORM, "wall": "8aa69d", "trim": "b3b19c", "roof": SCHIEFER, "fachwerk": 1, "zwerch": 1},
        "33": {**P, **M, "wall": "eeeeea", "trim": "b9b3a6", "turm": 1, "zwerch": 1, "verdachung": 0}, "35": {**P, **M, "wall": "cdb488", "trim": "b39c74", "turm": 1, "verdachung": 0}, "69": {**P, "wall": "d3c096", "trim": "b3a27c", "roof": SCHIEFER, "st": 2, "turm": 1, "verdachung": 2},
        "77": {"wall": "d3c2a2", "roof": "#84483a"}, "79": {"wall": "d3c2a2", "roof": "#84483a"},
    },
    "Großenhainer Straße": {
        "120": {**P, **M, "wall": "d6ab88", "trim": "cdb892", "verdachung": 0}, "122": {**K, **M, "wall": "d0aa6e", "trim": "cdb892", "verdachung": 0, "eg": {"wall": "d3c194", "layer": 2}}, "124": {**K, **M, "wall": "d0aa6e", "trim": "cdb892", "verdachung": 0, "eg": {"wall": "d3c194", "layer": 2}},
        "126": {**K, **M, "wall": "cf9f4e", "trim": "cdb98f", "turm": 1, "verdachung": 2, "eg": HELL("e8e3d9")}, "128": {**P, **M, "wall": "e0d3aa", "trim": "c6b48b", "verdachung": 1}, "129": {**P, "wall": "e3cf9b", "trim": "cdbb8c", "roof": "#a3543a", "st": 4, "turm": 1, "verdachung": 0},
        "130": {**K, **M, "wall": "cf9f44", "trim": "cdb98f", "zwerch": 1, "turm": 1}, "132": {**K, **M, "wall": "cf9f44", "trim": "cdb98f", "zwerch": 1}, "133": {**K, **M, "wall": "a85242", "trim": "d3c6a4", "zwerch": 1, "verdachung": 0}, "135": {**K, **M, "wall": "a85242", "trim": "d3c6a4", "zwerch": 1, "verdachung": 0},
        "139": {**REFORM, "wall": "cfc4b2", "roof": "#743c32", "zwerch": 1, "verdachung": 0}, "143": {**K, **M, "wall": "b05543", "trim": "d9cfb0", "turm": 1, "verdachung": 1}, "144": {**P, **M, "wall": "e0d0bb", "trim": "c6b496", "turm": 1, "verdachung": 2},
        "145": {**K, **M, "wall": "bd7e62", "trim": "cdba92", "turm": 1, "verdachung": 2}, "147": {**K, **M, "wall": "bd7e62", "trim": "cdba92", "turm": 1, "verdachung": 2}, "146": {**K, **M, "wall": "cba872", "trim": "cdba92", "turm": 1, "verdachung": 2},
        "148": {"wall": "d9cf9e", "roof": "#9c382e"}, "154": {**P, **M, "wall": "e2cf97", "trim": "cdbb8c", "turm": 1, "verdachung": 1}, "162": {**SIEDLUNG, "wall": "e2dccc", "roof": "#763a30"}, "164": {**SIEDLUNG, "wall": "e2dccc", "roof": "#763a30"},
        "165": {**P, **M, "wall": "e3c693", "trim": "cdb58c", "zwerch": 1, "verdachung": 2}, "167": {**P, **M, "wall": "e3c693", "trim": "cdb58c", "zwerch": 1, "verdachung": 2},
        "166": {**SIEDLUNG, "wall": "e2dccc", "roof": "#8a3e30"}, "168": {**SIEDLUNG, "wall": "e2dccc", "roof": "#8a3e30"}, "170": {**SIEDLUNG, "wall": "e2dccc", "roof": "#8a3e30"}, "169": {**SIEDLUNG, "wall": "ddd0c6", "roof": "#84483a", "klinker": 1},
    },
}
for strasse, l in LISTE.items():
    FOTO.update({f"{strasse} {k}": v for k, v in l.items()})
STEIL = {"Rehefelder Straße " + k for k in "1 3 4 5 6 8 10 12 14 16 17 18 19 20 21 22 24 26 31 32 33 34 36 38 40 74 76".split()} | {a for a, v in FOTO.items() if v.get("mans")}
EINZELN = {"Rehefelder Straße 25": [3.00, 1.45, 1], "Rehefelder Straße 2": [1.90, 1.05, 1]}      # am Raster von Hand abgelesen, Straßen- und Hofseite sind dort verschieden hoch


def mansarde(v):
    """[Höhe der Schräge, Rücksprung, 1] aus den freien Wänden oder None, wenn das DOM1 der Karte recht gibt oder die Wände sich widersprechen"""
    w = [q for q in v["waende"] if q["fehler"] < 0.35 and 0.5 <= q["t"] <= 2.8]
    if not w or v["eave"] - 3.0 < 6.0:
        return None
    E, Kn, t = (statistics.median(q[k] for q in w) for k in "EKt")
    hoch = v["eave"] - E
    if not 1.6 <= hoch <= 4.6 or abs(Kn - v["eave"]) > 1.1 or max(q["E"] for q in w) - min(q["E"] for q in w) > 1.2 or len(w) < 2:
        return None
    return [round(hoch, 2), round(max(0.6, t * hoch / max(Kn - E, 0.5)), 2), 1]


def schraege(v):
    """ANNAHME für die Häuser aus STEIL: Das LoD2 führt den Knick als Traufe. Drei Geschosse reichen bis 11,7 m, der Rest ist Mansarde (an Nr. 23 und 30 gemessen: 12,2 und 11,6 m)"""
    return [round(min(2.8, max(1.7, v["eave"] - 11.7)), 2), 0.9, 1]


def neigung(b):
    """Neigung (Tangens) der Dachflächen im LoD2, nach Grundfläche gemittelt, ohne ebene Teile. 0 bei Flachdach. Unter 1,0 legt der Fassadenbau Gauben als lange Keile in die Fläche"""
    r, s, F = b.get("roof") or [], 0.0, 0.0
    for i in range(0, len(r) - 8, 9):
        a, q, c = r[i:i + 3], r[i + 3:i + 6], r[i + 6:i + 9]
        u, v = [q[k] - a[k] for k in range(3)], [c[k] - a[k] for k in range(3)]
        n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        g = abs(n[1])
        if g > 0.02 and math.hypot(n[0], n[2]) / g > 0.15:
            s += math.hypot(n[0], n[2])
            F += g
    return round(s / F, 2) if F else 0.0


def main():
    tiles = sys.argv[1]
    m = json.load(open(os.path.join(HIER, "messwerte.json"), encoding="utf-8"))
    aus, treffer, steil = {}, set(), []
    for v in m.values():
        lk = dict(FOTO.get(v["adr"], {}))
        if v["adr"] in ("Rehefelder Straße 23", "Rehefelder Straße 30", "Trachenberger Straße 40", "Döbelner Straße 76") or v["eave"] < 5.0 and v.get("stil") != 1:
            continue
        if lk:
            treffer.add(v["adr"])
        q = EINZELN.get(v["adr"]) or (schraege(v) if v["adr"] in STEIL and v["eave"] > 12.5 else mansarde(v))
        lk.pop("mans", None)
        if q:
            lk["mansarde"] = q
            lk.setdefault("gauben", 1)
            steil.append((v["adr"], q))
        if lk:
            aus.setdefault(v["gid"], {}).update(lk)
    with open(os.path.join(HIER, "adressen.json"), encoding="utf-8") as f:      # Hausnummern, die nur bei OpenStreetMap stehen
        nummern = json.load(f)
    for adr, gid in nummern.items():
        aus.setdefault(gid, {}).update({k: w for k, w in FOTO.get(adr, {}).items() if k != "mans"})
        treffer.add(adr)
    dach, traufe = collections.defaultdict(float), collections.defaultdict(float)
    for k in ("408_5658", "408_5660", "410_5658", "410_5660"):
        with open(os.path.join(tiles, k, "city.json"), encoding="utf-8") as f:
            for b in json.load(f)["buildings"]:
                if b["gid"] in aus and b["eave"] > 5.0:
                    dach[b["gid"]] = max(dach[b["gid"]], neigung(b))
                    traufe[b["gid"]] = max(traufe[b["gid"]], b["eave"])
    for adr, gid in nummern.items():
        if adr in STEIL and traufe[gid] > 12.5 and "mansarde" not in aus[gid]:
            aus[gid]["mansarde"] = schraege({"eave": traufe[gid]})
            steil.append((adr, aus[gid]["mansarde"]))
    flach = sorted(g[-4:] for g, lk in aus.items() if lk.get("gauben") and "mansarde" not in lk and dach[g] < 1.0)
    for g, lk in aus.items():
        if g[-4:] in flach:
            lk["gauben"] = 0
    with open(ZIEL, "w", encoding="utf-8") as f:
        json.dump(dict(sorted(aus.items())), f, indent=1, ensure_ascii=False)
    print(len(aus), "Häuser,", "ohne Treffer:", sorted(set(FOTO) - treffer))
    for z in sorted(steil):
        print("  Mansarde", *z)
    print("  ohne Gauben, Dach der Karte zu flach:", *flach)


if __name__ == "__main__":
    main()
