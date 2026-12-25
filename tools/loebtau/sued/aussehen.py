#!/usr/bin/env python3
"""Aussehen einzelner Häuser in Löbtau Süd nach Fotos, dazu Ort und Größe ihrer Turmhelme und Giebel.

Häuser ohne Foto stehen in luftfarben.py (Farbe und Material nach Luftbildern), Mansarden ohne Foto in mansarden.json (mansarden.py).

  python3 aussehen.py <Kartenordner tiles> <lod2_heights-Ordner> <Zielordner>

Schreibt look_<Kachel>.json: "look" (Kennung des Hauses oder eines Teils -> Felder wie in BuildingFix.LOOK_GID) und "helme" ([Modell, x, z, Höhe der Unterkante über
Null, Drehung in Grad, Faktor Breite, Faktor Höhe]). Zuordnung Hausnummer zu Kennung über die Adressen aus OpenStreetMap (ODbL): Die Koordinaten der
Denkmalliste liegen am Bonhoefferplatz zum Teil ein Haus daneben, danach bekamen Nachbarn vertauschte Klinkerfarben.

Belegt sind Material, Farbton, Gliederung und Helmform (Fotos bei Wikimedia Commons, nur angesehen), Ort und Höhe der Helme (DOM1). Höhe und
Rücksprung der Mansarden sind aus Traufhöhe und Geschosszahl geschätzt. Der genaue Farbwert ist an
die Klinkertöne der übrigen Stadt angeglichen, nicht gemessen.
"""
import json
import os
import sys

from luftfarben import LUFT

ROT, ORANGE, ROSA, GELB, OCKER, BRAUN = "9c4634", "b0563a", "b58468", "c4965a", "bd8a50", "ac7c66"
KLINKER = {"style": 6, "era": 6}
# Kennung: (Adresse, Felder, Beleg)
HAUS = {
    "DESNATP1cN0000gy": ("Schulhalle Bünaustraße 12", {"style": 0, "era": 7, "wall": "ded8c9", "roof": "#3e4247", "gauben": 0, "fh": 5.0, "y0": 0.3, "rows": 1, "pitch": 3.9, "ww": 2.5, "wh": 2.45, "wy": 1.25, "eingang": [176, 3],
                                                        "verdachung": 0, "stein": 0}, "Grundschule Bünaustraße pano.jpg; Dresden, Bünaustraße 12, 35. Grundschule, 17.6.2.40-040083.jpg"),
    "DESNATPU1000DTFS": ("Reisewitzer Straße 49", {**KLINKER, "wall": BRAUN}, "Bonhoefferpl2-DD.jpg"),
    "DESNATPU1000HtBt": ("Bonhoefferplatz 2", {**KLINKER, "wall": BRAUN}, "Bonhoefferpl2-DD.jpg, durchlaufende Fassade"),
    "DESNATPU1000GBJ4": ("Döhlener Straße 34", {**KLINKER, "wall": BRAUN}, "Bonhoefferpl2-DD.jpg, durchlaufende Fassade"),
    "DESNATPU1000CWVN": ("Bonhoefferplatz 4", {**KLINKER, "wall": ROT}, "Bonhoefferpl4-6-DD.jpg"),
    "DESNATPU1000BTVe": ("Bonhoefferplatz 5", {**KLINKER, "wall": ROT}, "Bonhoefferpl4-6-DD.jpg"),
    "DESNATPU1000Db3n": ("Bonhoefferplatz 6", {**KLINKER, "wall": GELB}, "Bonhoefferpl4-6-DD.jpg"),
    "DESNATPU1000DRAv": ("Bonhoefferplatz 7", {**KLINKER, "wall": GELB}, "Bonhoefferplatz 8 DD.JPG"),
    "DESNATPU1000FuP1": ("Bonhoefferplatz 8", {**KLINKER, "wall": ROT}, "Bonhoefferplatz 8 DD.JPG"),
    "DESNATPU1000GAlF": ("Bonhoefferplatz 9 und 10", {"style": 6, "era": 12, "wall": "a04c3c"}, "Bonhoefferplatz 8 DD.JPG, rechts angeschnitten"),
    "DESNATPU1000IHnn": ("Bonhoefferplatz 11", {**KLINKER, "wall": ROSA}, "Bonhoefferplatz 11 DD.JPG"),
    "DESNATPU1000FaCa": ("Bonhoefferplatz 12", {**KLINKER, "wall": ROT}, "Bonhoefferpl11-12-DD.jpg"),
    "DESNATPU1000BlHt": ("Bonhoefferplatz 13", {**KLINKER, "wall": "b87a58"}, "Bonhoefferplatz 13 DD.JPG"),
    "DESNATPU1000D6ia": ("Bonhoefferplatz 14", {**KLINKER, "wall": "a65c48"}, "Bonhoefferplatz 13 DD.JPG"),
    "DESNATPU1000CmIm": ("Bonhoefferplatz 15", {**KLINKER, "wall": OCKER}, "Bonhoefferpl13-15-DD.jpg"),
    "DESNATPU1000BxuA": ("Bonhoefferplatz 16", {**KLINKER, "wall": GELB}, "Bonhoefferplatz 16 DD.JPG; rote Lisenen als eck_bp16"),
    "DESNATPU1000FLOu": ("Bonhoefferplatz 17", {**KLINKER, "wall": ORANGE}, "Bonhoefferplatz17-DD.jpg"),
    "DESNATPU1000CPiL": ("Bonhoefferplatz 18", {**KLINKER, "wall": GELB}, "Bonhoefferplatz 18 DD.JPG"),
    "DESNATPU1000IINC": ("Bonhoefferplatz 19", {**KLINKER, "wall": GELB}, "Bonhoefferplatz 18 DD.JPG"),
    "DESNATPU1000GTI4": ("Bonhoefferplatz 20", {**KLINKER, "wall": "b45a3e"}, "Bonhoefferplatz 20 DD.JPG"),
    "DESNATPU1000IsU6": ("Bonhoefferplatz 21", {**KLINKER, "wall": GELB}, "Bonhoefferplatz 21 DD.JPG; rote Lisenen als eck_bp21"),
    "DESNATPU1000BPhJ": ("Bonhoefferplatz 22", {**KLINKER, "wall": "94493a"}, "Bonhoefferpl22 24.jpg"),
    "DESNATPU1000CXgB": ("Bonhoefferplatz 23", {**KLINKER, "wall": "bd7857"}, "Bonhoefferplatz 23 DD.JPG"),
    "DESNATPU1000GNrn": ("Bonhoefferplatz 24", {**KLINKER, "wall": ROT}, "Bonhoefferplatz 24 DD.JPG"),
    "DESNATPU1000CWig": ("Hainsberger Straße 1", {**KLINKER, "wall": "bf7644"}, "Hainsberger Straße 1 DD.JPG"),
    "DESNATPU1000EU0C": ("Hainsberger Straße 2", {**KLINKER, "wall": "9e4c3b"}, "Hainsberger Straße 2 DD.JPG"),
    "DESNATPU1000IJ9m": ("Bünaustraße 42", {**KLINKER, "wall": "a98546"}, "Bünaustr42 DD.JPG, Zustand vor einer Sanierung"),
    "DESNATPU1000HMzy": ("Bünaustraße 45", {**KLINKER, "wall": GELB}, "Bünaustr45 DD.JPG"),
    "DESNATPU1000GSIl": ("Bünaustraße 2", {**KLINKER, "wall": "c19a4e"}, "Broschüre Löbtau der Landeshauptstadt, S. 33"),
    "DESNATPU1000GBlk": ("Bünaustraße 17", {**KLINKER, "wall": "b98d50"}, "Broschüre Löbtau der Landeshauptstadt, S. 33"),
    "DESNATPU1000FHHV": ("Bünaustraße 4", {**KLINKER, "wall": "c19a4e"}, "Bünaustraße 4 DD.JPG"),
    "DESNATPU1000EAzf": ("Bünaustraße 3", {**KLINKER, "wall": "8a4238"}, "Bünaustraße 3, Dresden Löbtau.jpg; gelbe Eckquader und das hell verputzte oberste Geschoss fehlen"),
    "DESNATPU1000Gkkp": ("Bünaustraße 5", {**KLINKER, "wall": "bf9650"}, "Bünaustr5 7 dresden.JPG"),
    "DESNATPU1000EAdt": ("Bünaustraße 7", {**KLINKER, "wall": "bf9650"}, "Bünaustr5 7 dresden.JPG"),
    "DESNATPU1000J3lX": ("Bünaustraße 6", {"style": 0, "era": 7, "wall": "ddd0a6"}, "Bünaustr6 8 dresden.JPG; Straßenbahnerheim von Hans Erlwein"),
    "DESNATPU1000By6O": ("Bünaustraße 8", {"style": 0, "era": 7, "wall": "ddd0a6"}, "Bünaustr6 8 dresden.JPG"),
    "DESNATPU1000JD0a": ("Bünaustraße 6b", {"style": 0, "era": 7, "wall": "ddd0a6"}, "Bünaustr6b dresden.JPG"),
    "DESNATPU1000C1oG": ("Bünaustraße 9", {**KLINKER, "wall": "a8483a"}, "Bünaustraße 9 DD.JPG; die hellen Bänder fehlen"),
    "DESNATPU1000GOGI": ("Bünaustraße 11", {**KLINKER, "wall": "b9745a"}, "Bünaustraße 11 DD.JPG; roter Klinker mit Sandsteinbändern, als Mischton"),
    "DESNATPU1000G7Rj": ("Bünaustraße 13", {**KLINKER, "wall": "c08a54"}, "Bünaustraße 13 DD.JPG"),
    "DESNATPU1000DW7F": ("Bünaustraße 15", {**KLINKER, "wall": "b98d50"}, "Bünaustr15 17 dresden.JPG"),
    "DESNATPU1000GTwk": ("Bünaustraße 18", {**KLINKER, "wall": "c2a062"}, "Bünaustr18 22 dresden1.JPG"),
    "DESNATPU1000E4ey": ("Bünaustraße 20", {**KLINKER, "wall": "c2a062"}, "Bünaustr18 22 dresden1.JPG"),
    "DESNATPU1000EMj2": ("Bünaustraße 22", {**KLINKER, "wall": "c2a062"}, "Bünaustr18 22 dresden1.JPG"),
    "DESNATPU1000B6eD": ("Bünaustraße 19", {**KLINKER, "wall": "bd8352"}, "Bünaustr19 dresden2.JPG"),
    "DESNATPU1000BMF4": ("Bünaustraße 21", {**KLINKER, "wall": "c79a50"}, "Dresden, Bünaustraße 21, 17.6.2.40-040080.jpg"),
    "DESNATPU1000Fr6l": ("Bünauplatz 2", {**KLINKER, "wall": "c79a50"}, "Dresden, Bünaustraße 21, 17.6.2.40-040080.jpg, rechts"),
    "DESNATPU1000EOcQ": ("Bünaustraße 23", {**KLINKER, "wall": "ae8656"}, "Bünaustraße 23 DD.JPG"),
    "DESNATPU1000CoJv": ("Bünauplatz 1", {**KLINKER, "wall": "ae8656"}, "Bünaustraße 23 DD.JPG, links"),
    "DESNATPU1000Fint": ("Bünaustraße 26", {"style": 0, "era": 5, "wall": "d8d0ae"}, "Bünaustraße 26, Dresden 2018.jpeg"),
    "DESNATPU1000HF8M": ("Bünaustraße 33", {"style": 6, "era": 12, "wall": "96503e"}, "Bünaustraße 33 Dresden.jpg; Neubau, die Karte nennt 1910er Jahre"),
    "DESNATPU1000Do9h": ("Bünaustraße 35", {**KLINKER, "wall": "c0904c"}, "Bünaustr35-DD.jpg"),
    "DESNATPU1000JJEx": ("Bünaustraße 37", {**KLINKER, "wall": "a4483a"}, "Bünaustr37-DD.jpg"),
    "DESNATPU1000CSEG": ("Bünaustraße 39", {**KLINKER, "wall": "bb8d4d"}, "Bünaustr39-DD.jpg"),
    "DESNATPU1000Docc": ("Bünaustraße 41", {**KLINKER, "wall": "b98a4c"}, "Bünaustr41-DD.jpg"),
    "DESNATPU1000CKL6": ("Bünaustraße 43", {**KLINKER, "wall": "a8463a"}, "Bünaustr43-DD.jpg"),
    "DESNATPU1000II6K": ("Anton-Weck-Straße 2", {"style": 0, "era": 5, "wall": "dd9a74"}, "AWeckStr2 DD.JPG"),
    "DESNATPU1000JDQr": ("Reisewitzer Straße 63", {**KLINKER, "wall": GELB}, "ReisewitzerStr63-DD.jpg"),
    "DESNATPU1000G0B0": ("Reisewitzer Straße 65", {**KLINKER, "wall": ROT}, "ReisewitzerStr65-DD.jpg"),
    "DESNATPU1000IGrK": ("Reisewitzer Straße 66", {**KLINKER, "wall": GELB}, "ReisewitzerStr66-DD.jpg; die roten Eckquader und Fensterbögen fehlen"),
    "DESNATPU1000FZTN": ("Frankenbergstraße 17", {**KLINKER, "wall": ORANGE}, "ReisewitzerStr66-DD.jpg, rechts daneben"),
    "DESNATPU1000BkYC": ("Tharandter Straße 55", {"style": 0, "era": 7, "wall": "dcc48c"}, "Tharandter55-DD.jpg"),
    "DESNATPU1000I3Pc": ("Tharandter Straße 58", {**KLINKER, "wall": ROT}, "Tharandter58-DD.jpg; roter Klinker mit viel Sandstein"),
    "DESNATPU1000CDju": ("Tharandter Straße 12", {**KLINKER, "wall": "ab5930", "seiten": {"az": [72, 36, 0], "um": 0.0, "wall": "eae7df"}}, "TharandterStr12 DD.JPG; Südgiebel weiß verputzt (Foto), Hofseite ebenso (Luftbild 2015, 2003), Klinker an der abgeschrägten Ecke angenommen"),
    "DESNATPU1000HGZS": ("Tharandter Straße 15", {**KLINKER, "wall": "b98562", "seiten": {"az": [270], "um": 3.0, "wall": "e6dcc6"}}, "Broschüre Löbtau, S. 35; die Karte nennt das Jahr der Sanierung als Baujahr"),
    "DESNATPU1000FSRx": ("Tharandter Straße 36", {"style": 0, "era": 5, "wall": "dfc7a0"}, "TharandterStr36 DD.JPG"),
    "DESNATPU1000FCdc": ("Tharandter Straße 44", {**KLINKER, "wall": "be9455"}, "TharandterStr44 DD.JPG, Zustand vor einer Sanierung"),
    "DESNATPU1000D0lu": ("Tharandter Straße 56", {**KLINKER, "wall": "a5472f"}, "TharandterStr56 DD.JPG"),
    "DESNATPU1000HkHb": ("Tharandter Straße 67", {"style": 0, "era": 7, "wall": "d5d0c2"}, "Tharandter67 DD.JPG"),
    "DESNATPU1000DmZz": ("Tharandter Straße 77", {"style": 0, "era": 7, "wall": "d59f8a"}, "Tharandter77 DD.JPG"),
    "DESNATPU1000DMce": ("Tharandter Straße 79", {"style": 0, "era": 7, "wall": "d5cfb1"}, "Tharandter77 DD.JPG, Mittelhaus"),
    "DESNATPU1000HwjX": ("Eckhaus östlich der Tharandter Straße 79", {"style": 0, "era": 7, "wall": "d59f8a"}, "Tharandter77 DD.JPG, rechts"),
    "DESNATPU1000Fcbx": ("Tharandter Straße 84", {**KLINKER, "wall": "704c39"}, "TharandterStr84 DD.JPG"),
    "DESNATPU1000GBPQ": ("Nachbarhaus der Tharandter Straße 84", {**KLINKER, "wall": "704c39"}, "TharandterStr84 DD.JPG, durchlaufende Fassade"),
    "DESNATPU1000FN66": ("Reisewitzer Straße 20", {"style": 0, "era": 5, "wall": "dbc284"}, "Broschüre Löbtau, S. 34; die Karte nennt das Jahr der Sanierung als Baujahr"),
    # Fotoreihe vom Juni 2022 (17.6.2.40), die Ansichten zeigen auch Nachbarhäuser
    "DESNATPU1000HUGU": ("Reisewitzer Straße 28", {"style": 0, "era": 12, "wall": "b03a2e"}, "Dresden, Reisewitzer Straße 28, 17.6.2.40-040462.jpg; das hellblaue oberste Geschoss fehlt"),
    "DESNATPU1000Cx70": ("Reisewitzer Straße 35", {"style": 0, "era": 6, "wall": "e2d8c0", "roof": "#4a4c50"}, "Dresden, Reisewitzer Straße 35, 17.6.2.40-040468.jpg; das hellgraue Erdgeschoss an der Ecke fehlt"),
    "DESNATPU1000HbjU": ("Schillingstraße 7", {"style": 0, "era": 6, "wall": "d8c790"}, "Dresden, Reisewitzer Straße 28, 17.6.2.40-040462.jpg, links vorn"),
    "DESNATPU1000JVuw": ("Schillingstraße 9", {"style": 0, "era": 6, "wall": "c9bfac"}, "Dresden, Reisewitzer Straße 28, 17.6.2.40-040462.jpg, rechts"),
    "DESNATPU1000FE59": ("Tharandter Straße 80", {**KLINKER, "wall": "b8623c", "roof": "#45474b"}, "Dresden, Tharandter Straße 84, 17.6.2.40-040099.jpg, Bildmitte"),
    "DESNATPU1000Ftgb": ("Würzburger Straße 2", {"style": 0, "era": 7, "wall": "d9d5c8"}, "Würzburger2 DD.JPG"),
    "DESNATPU1000CFjv": ("Würzburger Straße 5", {"style": 5, "era": 15, "wall": "a2523f"}, "Würzburger5 DD.JPG"),
    "DESNATPU1000DRvg": ("Clara-Zetkin-Straße 4", {**KLINKER, "wall": "a5452e"}, "Clara-Zetkin-Straße 4 DD.JPG"),
    "DESNATPU1000JNd9": ("Clara-Zetkin-Straße 6", {**KLINKER, "wall": "a85a4c"}, "Clara-Zetkin-Straße 6 DD.JPG"),
    "DESNATPU1000HydX": ("Clara-Zetkin-Straße 12", {**KLINKER, "wall": "b27c60"}, "Clara-Zetkin-Straße 12 DD.JPG; die roten Ecklisenen fehlen"),
    "DESNATPU1000Hoqk": ("Clara-Zetkin-Straße 14", {"style": 0, "era": 7, "wall": "dcd5cf"}, "Clara-Zetkin-Straße 14 DD.JPG"),
    "DESNATPU1000GpZK": ("Clara-Zetkin-Straße 15", {**KLINKER, "wall": "98463a"}, "Clara-Zetkin-Straße 15 DD.JPG"),
    "DESNATPU1000JVsw": ("Clara-Zetkin-Straße 16", {**KLINKER, "wall": "b5684a"}, "Clara-Zetkin-Straße 14 DD.JPG, links angeschnitten"),
    "DESNATPU1000Jdzn": ("Ebertplatz 10", {"style": 0, "era": 8, "wall": "5f8466", "trim": "6e3a30"}, "Ebertplatz 10 Dresden (1).JPG"),
    # Einkaufszentrum mit Parkdeck (Luftbild, OSM shop=mall), in der Karte ein Putzbau von 1906. ANNAHME: Farbe
    "DESNATPU1000HmkX": ("Kesselsdorfer Straße 1", {"style": 4, "era": 12, "wall": "cfcac0"}, "Luftbild, OSM 41988760"),
    # Post-, Schilling-, Waldheimer, Frankenberg-, Clara-Viebig-, Clara-Zetkin-, Hainsberger und Wernerstraße
    "DESNATPU1000BdMz": ("Poststraße 2", {"style": 4, "era": 12, "wall": "dcdcd8"}, "Poststraße 2, Aufnahme von 2006; der orangefarbene Rahmen vor der Glasfront fehlt"),
    "DESNATP1cN0000gE": ("Poststraße 4", {"style": 4, "era": 12, "wall": "c2603c"}, "Poststraße 2, Aufnahme von 2006, rechts angeschnitten"),
    "DESNATPU1000CUdN": ("Poststraße 10", {**KLINKER, "wall": "8a4a40"}, "Dresden, Poststraße 10, 17.6.2.40-040463.jpg; die hellen Bänder fehlen"),
    "DESNATPU1000DMGp": ("Poststraße 13", {"style": 0, "era": 12, "wall": "e4e3dd", "roof": "#36443f"}, "Adventgemeinde Poststraße 13, Aufnahme von 2008; das zweigeschossige Eckfenster fehlt"),
    "DESNATPU1000EGXh": ("Poststraße 15", {"style": 0, "era": 5, "wall": "ddd3bd"}, "Adventgemeinde Poststraße 13, Aufnahme von 2008, rechts angeschnitten"),
    "DESNATPU1000HEdE": ("Poststraße 16", {**KLINKER, "wall": "c49a55"}, "Poststraße 16-18, Aufnahme von 2008"),
    "DESNATPU1000FMsW": ("Poststraße 18", {**KLINKER, "wall": "c49a55"}, "Poststraße 16-18, Aufnahme von 2008"),
    "DESNATPU1000GMGU": ("Poststraße 19", {"style": 0, "era": 5, "wall": "ddd3bd"}, "Dresden, Poststraße 19, 17.6.2.40-040465.jpg"),
    "DESNATPU1000EhD3": ("Poststraße 24", {**KLINKER, "wall": "c49a55"}, "Poststr24 DD.jpg"),
    "DESNATPU1000Iygx": ("Poststraße 27", {"style": 0, "era": 5, "wall": "e4e1d8"}, "Dresden, Poststraße 27, 17.6.2.40-040466.jpg"),
    "DESNATPU1000IrLP": ("Poststraße 34", {"style": 6, "era": 12, "wall": "a8462f"}, "Dresden, Poststraße 34, 17.6.2.40-040073.jpg; Neubau"),
    "DESNATPU1000G7Jf": ("Schillingplatz 17", {**KLINKER, "wall": "c08f4c"}, "Schillingplatz17 19 dresden1.jpg; die roten Bänder fehlen"),
    "DESNATPU1000FL6l": ("Schillingplatz 19", {**KLINKER, "wall": "c08f4c"}, "Schillingplatz17 19 dresden1.jpg; die roten Bänder fehlen"),
    "DESNATPU1000CJjc": ("Clara-Zetkin-Straße 25", {"style": 0, "era": 5, "wall": "e0d4b0"}, "Dresden, Clara-Zetkin-Straße 25, 17.6.2.40-040063.jpg"),
    "DESNATPU1000B334": ("Clara-Zetkin-Straße 13", {"style": 0, "era": 5, "wall": "e2e0d8"}, "Dresden, Clara-Zetkin-Straße 16, 17.6.2.40-040066.jpg, rechts"),
    "DESNATPU1000CLzF": ("Waldheimer Straße 2", {**KLINKER, "wall": "a5503c"}, "WaldheimerStr2 DD.jpg; die weißen Lisenen fehlen"),
    "DESNATPU1000FhvW": ("Waldheimer Straße 4", {**KLINKER, "wall": "bd8a4e"}, "WaldheimerStr4 DD.jpg; die roten Bänder fehlen"),
    "DESNATPU1000BZbx": ("Waldheimer Straße 3", {**KLINKER, "wall": "a4503a"}, "Waldheimer Straße Dresden 02.jpg, links"),
    "DESNATPU1000E4Wp": ("Waldheimer Straße 5", {"style": 0, "era": 5, "wall": "dba59a"}, "Waldheimer Straße Dresden 02.jpg, links"),
    "DESNATPU1000HDPp": ("Waldheimer Straße 12", {**KLINKER, "wall": "b56a4c"}, "Dresden, Waldheimer Straße 12, 17.6.2.40-040634.jpg; die Quader an der Ecke fehlen"),
    "DESNATPU1000FvFT": ("Frankenbergstraße 20", {"style": 0, "era": 6, "wall": "ddd9c6"}, "Dresden, Waldheimer Straße 12, 17.6.2.40-040634.jpg, rechts"),
    "DESNATPU1000GRYX": ("Frankenbergstraße 16", {**KLINKER, "wall": "a5523f"}, "Dresden, Frankenbergstraße 16, 17.6.2.40-040635.jpg; die Steinbänder fehlen"),
    "DESNATPU1000F8bL": ("Frankenbergstraße 29a", {"style": 4, "era": 12, "wall": "d9d9d6"}, "Dresden, Frankenbergstraße 29A, 17.6.2.40-040661.jpg; blaue und orangefarbene Felder fehlen"),
    "DESNATPU1000Hhtd": ("Frankenbergstraße 29", {"style": 4, "era": 12, "wall": "d9d9d6"}, "Dresden, Frankenbergstraße 29A, 17.6.2.40-040661.jpg, dahinter"),
    "DESNATPU1000GZ3l": ("Frankenbergstraße 32", {"style": 0, "era": 7, "wall": "d8c98c", "roof": "#8f4a34"}, "DD Frankenbergstr 32.jpg"),
    "DESNATPU1000F6um": ("Frankenbergstraße 34", {"style": 0, "era": 7, "wall": "d6c176", "roof": "#8a4a32"}, "DD Frankenbergstr 34 36.jpg"),
    "DESNATPU1000JHM3": ("Frankenbergstraße 36", {"style": 0, "era": 7, "wall": "d6c176", "roof": "#8a4a32"}, "DD Frankenbergstr 34 36.jpg"),
    "DESNATPU1000CvlZ": ("Frankenbergstraße 35", {"style": 0, "era": 7, "wall": "bfa862", "roof": "#8a4a32"}, "Dresden, Frankenbergstraße 35, 17.6.2.40-040660.jpg"),
    "DESNATPU1000CZlC": ("Frankenbergstraße 37", {"style": 0, "era": 7, "wall": "ddd8c8", "roof": "#93503a"}, "Frankenbergstr37 DD.jpg"),
    "DESNATPU1000Bn93": ("Frankenbergstraße 39", {"style": 0, "era": 7, "wall": "ddd8c8", "roof": "#a05a3e"}, "Frankenbergstr39 41 DD.jpg"),
    "DESNATPU1000BIid": ("Frankenbergstraße 41", {"style": 0, "era": 7, "wall": "ddd8c8", "roof": "#a05a3e"}, "Frankenbergstr39 41 DD.jpg"),
    "DESNATPU1000HCV9": ("Frankenbergstraße 43", {"style": 0, "era": 7, "wall": "ddd8c8", "roof": "#93503a"}, "Frankenbergstr43 DD.jpg"),
    "DESNATPU1000EAy4": ("Frankenbergstraße 38", {"style": 0, "era": 7, "wall": "cfcfc4", "roof": "#a05a3e"}, "DD Frankenbergstr 40 44.jpg, gleiche Zeile"),
    "DESNATPU1000DUN4": ("Frankenbergstraße 44", {"style": 0, "era": 7, "wall": "cfcfc4", "roof": "#a05a3e"}, "DD Frankenbergstr 40 44.jpg"),
    "DESNATPU1000DJiK": ("Clara-Viebig-Straße 3", {**KLINKER, "wall": "a23f36"}, "Clara Viebig Straße 3 DD.jpg; die gelben Ornamente fehlen"),
    "DESNATPU1000GVVC": ("Clara-Viebig-Straße 5", {**KLINKER, "wall": "a23f36"}, "Clara Viebig Straße 5 DD.jpg; die gelben Ornamente fehlen"),
    "DESNATPU1000DHzU": ("Clara-Viebig-Straße 7", {**KLINKER, "wall": "b5643c"}, "Clara Viebig Straße 7 DD.jpg"),
    "DESNATPU1000Er6I": ("Hainsberger Straße 10b", {**KLINKER, "wall": "c79f5c"}, "Hainsberger Straße Dresden 03.jpg, links; die Karte nennt ein zu junges Baujahr"),
    "DESNATPU1000BnhW": ("Frankenbergstraße 10", {**KLINKER, "wall": "c79650"}, "Hainsberger Straße Dresden 03.jpg, rechts"),
    "DESNATP1cN0000Zc": ("Frankenbergstraße 15", {"style": 0, "era": 12, "wall": "a9b0b3"}, "Hainsberger Straße Dresden 05.jpg, rechts; Neubau"),
    "DESNATPU1000Fixf": ("Wernerstraße 12", {**KLINKER, "wall": "c09048"}, "Wernerstr12 14 DD.jpg"),
    "DESNATPU1000ExnB": ("Wernerstraße 14", {**KLINKER, "wall": "c09048"}, "Wernerstr12 14 DD.jpg"),
    "DESNATPU1000Eum0": ("Wernerstraße 16", {**KLINKER, "wall": "a8442c"}, "Wernerstr16 20 DD.jpg"),
    "DESNATPU1000EOob": ("Wernerstraße 18", {**KLINKER, "wall": "a8442c"}, "Wernerstr16 20 DD.jpg"),
    "DESNATPU1000FryJ": ("Wernerstraße 20", {**KLINKER, "wall": "a8442c"}, "Wernerstr16 20 DD.jpg"),
    "DESNATPU1000DvEE": ("Wernerstraße 19", {**KLINKER, "wall": "ad8742"}, "Wernerstr19 21 DD.jpg"),
    "DESNATPU1000JEy0": ("Wernerstraße 21", {**KLINKER, "wall": "ad8742"}, "Wernerstr19 21 DD.jpg"),
    "DESNATPU1000H6ot": ("Schillingstraße 3a", {"style": 4, "era": 12, "wall": "d5d6d6"}, "Dresden, Schillingstraße 3, 17.6.2.40-040461.jpg; Neubau"),
    "DESNATPU1000Ch3M": ("Schillingstraße 3b", {"style": 4, "era": 12, "wall": "d5d6d6"}, "Dresden, Schillingstraße 3, 17.6.2.40-040461.jpg; Neubau"),
}
# Gliederung nach denselben Fotos, Schlüssel siehe FacadeVorgaben (facade_vorgaben.gd): Wände nach Himmelsrichtung in Grad, Achsen von links ab 0,
# Geschosse ab 0. Eine leere Liste heißt: auf dem Foto gibt es das nicht. Seiten, die kein Foto zeigt, bleiben offen
STEIN = {"wall": "b5a384", "layer": 2, "rust": True}          # Erdgeschoss aus Sandstein unter Klinker
PUTZ = {"wall": "bdb49c", "layer": 1, "rust": True}
HEIM = {"balkon": [], "laeden": 1, "verdachung": 0, "stein": 0}         # Erlweins Straßenbahnerheim: schlichter Putz, dunkelgrüne Läden
MANSARDE = [2.9, 0.9]                                         # Höhe der Schräge und Rücksprung: Die Karte führt die Traufe an der Oberkante der Mansarde


def ecke(az):
    """Balkone im ersten und zweiten Obergeschoss über dem Ladeneingang der gekappten Ecke"""
    return [[az, 0, 1, 2, 1]]


DETAIL = {
    "DESNATPU1000DTFS": {"achsen": [[266, 4]], "balkon": [], "verdachung": 1},
    "DESNATPU1000CWVN": {"achsen": [[352, 5]], "balkon": ecke(307), "eingang": [307, 0], "eg": STEIN, "verdachung": 2},
    "DESNATPU1000BTVe": {"eg": STEIN, "verdachung": 1},
    "DESNATPU1000Db3n": {"eg": STEIN},
    "DESNATPU1000DRAv": {"eg": STEIN},
    "DESNATPU1000FuP1": {"achsen": [[266, 7]], "balkon": [[266, 0, 1, 2, 1]], "eingang": [266, 0], "eg": STEIN, "verdachung": 1},
    "DESNATPU1000GAlF": {"balkon": [], "eg": {"wall": "b9a988", "layer": 2}},
    "DESNATPU1000IHnn": {"achsen": [[356, 9]], "balkon": [], "eingang": [356, 4], "eg": STEIN, "verdachung": 1},
    "DESNATPU1000FaCa": {"achsen": [[356, 8], [266, 3]], "balkon": [], "eg": STEIN, "verdachung": 1},
    "DESNATPU1000D6ia": {"eg": STEIN, "verdachung": 1},
    "DESNATPU1000CmIm": {"achsen": [[266, 5]], "balkon": ecke(311), "eingang": [311, 0], "eg": STEIN, "verdachung": 2},
    "DESNATPU1000BxuA": {"achsen": [[176, 7], [86, 6.4]], "balkon": ecke(131) + [[86, 5, 1, 2, 1]], "eingang": [131, 0], "eg": STEIN, "verdachung": 1,
                         "wand": [[-2118.08, 1319.79, 1], [-2125.03, 1320.03, 5], [-2132.18, 1320.79, 2]]},
    "DESNATPU1000FLOu": {"achsen": [[85, 7]], "balkon": [[85, 3, 1, 2, 1]], "eingang": [85, 3], "eg": STEIN, "verdachung": 1},
    "DESNATPU1000CPiL": {"achsen": [[86, 8]], "balkon": [[86, 6, 1, 2, 1], [86, 7, 1, 2, 1]], "eingang": [86, 6], "eg": STEIN, "verdachung": 1},
    "DESNATPU1000IINC": {"eg": STEIN, "verdachung": 1},
    "DESNATPU1000GTI4": {"achsen": [[86, 7]], "balkon": [[86, 3, 1, 2, 1]], "eingang": [86, 3], "eg": STEIN, "verdachung": 1},
    "DESNATPU1000IsU6": {"achsen": [[356, 7], [86, 5.8]], "balkon": ecke(41) + [[86, 0, 1, 2, 1]], "eingang": [41, 0], "eg": STEIN, "verdachung": 1,
                         "wand": [[-2125.0, 1225.82, 1], [-2131.93, 1226.59, 5], [-2138.98, 1226.87, 2]]},
    "DESNATPU1000BPhJ": {"achsen": [[266, 6]], "balkon": ecke(221), "eg": STEIN, "verdachung": 1},
    "DESNATPU1000CXgB": {"achsen": [[176, 9]], "balkon": [], "eingang": [176, 4], "eg": STEIN, "verdachung": 1},
    "DESNATPU1000CWig": {"achsen": [[266, 5]], "balkon": [[266, 0, 1, 2, 1], [266, 4, 1, 2, 1]], "verdachung": 1},
    "DESNATPU1000EU0C": {"achsen": [[86, 3], [356, 9]], "balkon": [], "eingang": [41, 0], "eg": STEIN, "verdachung": 1},
    "DESNATPU1000IJ9m": {"achsen": [[175, 5], [86, 6]], "balkon": ecke(130), "eingang": [130, 0], "verdachung": 0},
    "DESNATPU1000HMzy": {"achsen": [[176, 5]], "balkon": ecke(221), "eg": STEIN, "verdachung": 1},
    "DESNATPU1000GSIl": {"st": 4, "achsen": [[86, 4], [352, 6]], "balkon": [[86, 3, 1, 1, 1], [352, 0, 1, 1, 1]], "eg": STEIN, "verdachung": 0},
    "DESNATPU1000FHHV": {"st": 4, "achsen": [[86, 3]], "balkon": [[86, 1, 2, 2, 1]], "eg": STEIN, "verdachung": 0},
    "DESNATPU1000EAzf": {"st": 4, "achsen": [[266, 6]], "balkon": [[266, 0, 1, 3, 5]], "verdachung": 1},
    "DESNATPU1000Gkkp": {"achsen": [[266, 6]], "balkon": [[266, 0, 1, 2, 1]], "gauben": 1, "verdachung": 2},
    "DESNATPU1000EAdt": {"achsen": [[266, 6]], "balkon": [[266, 5, 1, 2, 1]], "gauben": 1, "verdachung": 2},
    "DESNATPU1000J3lX": {**HEIM, "achsen": [[86, 5]]},
    "DESNATPU1000By6O": {**HEIM, "st": 3, "mansarde": [2.8, 0.9], "roof": "#8a4a34", "achsen": [[86, 5]]},
    "DESNATPU1000JD0a": HEIM,
    "DESNATPU1000C1oG": {"st": 4, "balkon": ecke(218), "eingang": [218, 0], "verdachung": 1},
    "DESNATPU1000GOGI": {"st": 4, "balkon": ecke(311), "eingang": [311, 0], "verdachung": 2},
    "DESNATPU1000G7Rj": {"achsen": [[266, 6]], "balkon": [], "verdachung": 3},
    "DESNATPU1000DW7F": {"achsen": [[266, 6]], "balkon": [], "verdachung": 2},
    "DESNATPU1000GBlk": {"achsen": [[266, 6]], "balkon": [], "verdachung": 2},
    "DESNATPU1000B6eD": {"achsen": [[266, 6]], "balkon": [], "verdachung": 2},
    "DESNATPU1000GTwk": {"balkon": [], "eg": STEIN, "verdachung": 1},
    "DESNATPU1000E4ey": {"balkon": [], "eg": STEIN, "verdachung": 1},
    "DESNATPU1000EMj2": {"balkon": [], "eg": STEIN, "verdachung": 1},
    "DESNATPU1000BMF4": {"st": 4, "balkon": [], "verdachung": 3},
    "DESNATPU1000EOcQ": {"st": 4, "achsen": [[356, 8], [266, 6.3]], "balkon": [[311, 0, 1, 1, 1]], "eingang": [311, 0], "verdachung": 1,
                         "wand": [[-2191.9, 1054.5, 1], [-2182.96, 1054.01, 7], [-2195.6, 1058.63, 1], [-2194.88, 1066.3, 5]]},
    "DESNATPU1000Fint": {"st": 4, "achsen": [[86, 6]], "erker": [[86, 2, 1, 2]], "balkon": [[86, 2, 3, 3, 2]], "eingang": [86, 2], "verdachung": 2, "stein": 0},
    "DESNATPU1000HF8M": {"st": 5, "balkon": [[220, 0, 1, 4, 3]], "eg": {"wall": "c4b799", "layer": 2}},
    "DESNATPU1000Do9h": {"st": 4, "balkon": [[311, 0, 1, 3, 1]], "eingang": [311, 0], "eg": STEIN, "verdachung": 1},
    "DESNATPU1000JJEx": {"st": 4, "achsen": [[266, 7]], "balkon": [], "eingang": [266, 3], "eg": STEIN, "verdachung": 3},
    "DESNATPU1000CSEG": {"st": 4, "achsen": [[266, 6]], "balkon": [[266, 3, 2, 2, 1], [266, 4, 2, 2, 1]], "eg": STEIN, "verdachung": 1},
    "DESNATPU1000Docc": {"st": 4, "achsen": [[266, 6]], "balkon": [], "eg": STEIN, "verdachung": 1},
    "DESNATPU1000CKL6": {"st": 4, "achsen": [[266, 7]], "balkon": [], "eingang": [266, 3], "eg": STEIN, "verdachung": 3},
    "DESNATPU1000DRvg": {"achsen": [[176, 7]], "balkon": [], "eingang": [176, 6], "eg": STEIN, "verdachung": 1},
    "DESNATPU1000JNd9": {"achsen": [[176, 7]], "balkon": [], "eingang": [176, 0], "eg": STEIN, "verdachung": 1},
    "DESNATPU1000HydX": {"st": 3, "mansarde": MANSARDE, "gauben": 2, "achsen": [[176, 9], [266, 3]], "balkon": [[176, 2, 1, 2, 1], [176, 6, 1, 2, 1]], "eg": STEIN, "verdachung": 1},
    "DESNATPU1000Hoqk": {"st": 3, "mansarde": MANSARDE, "gauben": 2, "achsen": [[176, 7], [86, 6]], "balkon": [[176, 4, 1, 2, 2]], "erker": [[176, 0, 1, 2]], "eingang": [176, 3], "verdachung": 0},
    "DESNATPU1000GpZK": {"st": 3, "mansarde": MANSARDE, "gauben": 1, "balkon": ecke(40), "eingang": [40, 0], "verdachung": 3},
    "DESNATPU1000JVsw": {"st": 3, "mansarde": MANSARDE, "gauben": 2},
    "DESNATPU1000Jdzn": {"fh": 3.14, "y0": 1.2, "rows": 5, "achsen": [[92, 8]], "balkon": [], "erker": [[92, 1, 0, 4], [92, 6, 0, 4]], "verdachung": 0, "stein": 0},
    "DESNATPU1000II6K": {"st": 3, "mansarde": [3.3, 1.0], "gauben": 2, "achsen": [[159, 3], [68, 6]], "balkon": [], "verdachung": 1, "stein": 0},
    "DESNATPU1000JDQr": {"achsen": [[266, 7], [176, 7]], "balkon": [[218, 0, 1, 1, 1]], "verdachung": 1},
    "DESNATPU1000IGrK": {"st": 3, "mansarde": MANSARDE, "gauben": 1, "achsen": [[87, 6], [355, 5]], "balkon": [], "eingang": [41, 0], "verdachung": 3},
    "DESNATPU1000BkYC": {"st": 3, "mansarde": [2.7, 0.9], "gauben": 1, "achsen": [[297, 7]], "balkon": [[297, 0, 1, 1, 1], [297, 6, 1, 1, 1]], "eingang": [297, 3],
                         "eg": {"wall": "cbb88e", "layer": 1, "rust": True}, "shape": 264, "verdachung": 2},
    "DESNATPU1000I3Pc": {"achsen": [[28, 2], [117, 7]], "balkon": [[28, 0, 1, 1, 1], [28, 1, 1, 1, 1], [117, 0, 2, 3, 2]], "eg": PUTZ, "quader": 1, "verdachung": 0},
    "DESNATPU1000CDju": {"st": 4, "mansarde": [3.7, 2.4], "gauben": 2, "achsen": [[72, 5]], "balkon": [], "eingang": [72, 2], "eg": STEIN, "verdachung": 0,
                         "wand": [[-1912.08, 949.55, 0]], "brand": [[-1912.08, 949.55]]},
    "DESNATPU1000FCdc": {"st": 3, "mansarde": [3.4, 1.0], "gauben": 2, "achsen": [[186, 3], [97, 4]], "eg": STEIN, "quader": 1, "verdachung": 1},
    "DESNATPU1000D0lu": {"st": 3, "mansarde": MANSARDE, "gauben": 1, "achsen": [[118, 6], [208, 3]], "balkon": [], "verdachung": 1},
    "DESNATPU1000HkHb": {"st": 3, "achsen": [[278, 6]], "balkon": [[278, 5, 1, 2, 1]], "verdachung": 0},
    "DESNATPU1000DmZz": {"st": 4, "achsen": [[279, 6], [209, 3]], "balkon": [], "verdachung": 0},
    "DESNATPU1000DMce": {"achsen": [[209, 6]], "balkon": [[209, 0, 1, 2, 1], [209, 5, 1, 2, 1]], "verdachung": 0},
    "DESNATPU1000HwjX": {"verdachung": 0},
    # Achsen je Wandzug: Gedrehte Azimute lassen die benachbarte Seite aus, gebrochene Zahlen verschieben die Rundung (FacadeVorgaben.axes)
    "DESNATPU1000Fcbx": {"achsen": [[120, 4], [170, 6], [72, 4]], "balkon": [[170, 1, 1, 2, 1]], "shape": 260, "verdachung": 1,
                         "wand": [[-2064.16, 2132.89, 3], [-2057.9, 2127.3, 3], [-2053.0, 2122.7, 1], [-2051.0, 2114.7, 5]]},
    "DESNATPU1000GBPQ": {"achsen": [[171, 3], [219, 2], [120, 3]], "balkon": [], "shape": 260, "verdachung": 1,
                         "wand": [[-2071.5, 2136.9, 3], [-2077.5, 2139.64, 1], [-2083.1, 2139.4, 2]]},
    "DESNATPU1000HUGU": {"st": 5, "balkon": [[86, 5, 1, 3, 4]], "achsen": [[86, 6]], "verdachung": 0, "stein": 0},
    "DESNATPU1000Cx70": {"st": 4, "achsen": [[266, 6], [172, 6]], "balkon": [], "eingang": [218, 0], "gauben": 0, "verdachung": 0},
    "DESNATPU1000JVuw": {"balkon": [], "shape": 264, "verdachung": 1},
    "DESNATPU1000FE59": {"st": 4, "achsen": [[98, 5], [188, 4]], "balkon": [[188, 2, 1, 3, 4], [188, 3, 1, 3, 4]], "gauben": 0, "verdachung": 3,
                         "wand": [[-2054.7, 2068.4, 2], [-2047.9, 2070.0, 2]]},
    "DESNATPU1000Ftgb": {"achsen": [[27, 3], [297, 4]], "balkon": [], "eingang": [297, 0], "verdachung": 0},
    "DESNATPU1000BdMz": {"st": 6},
    "DESNATPU1000CUdN": {"st": 4, "balkon": ecke(125), "verdachung": 2},
    "DESNATPU1000DMGp": {"st": 4, "balkon": [], "verdachung": 0, "stein": 0},
    "DESNATPU1000HEdE": {"st": 3, "eg": STEIN, "verdachung": 1},
    "DESNATPU1000FMsW": {"st": 3, "balkon": [[86, 1, 1, 1, 2]], "eg": STEIN, "verdachung": 1},
    "DESNATPU1000GMGU": {"st": 3, "mansarde": [3.2, 0.9], "gauben": 1, "balkon": [], "verdachung": 0},
    "DESNATPU1000EhD3": {"st": 4, "balkon": [[41, 0, 1, 1, 1]], "eingang": [41, 0], "verdachung": 1},
    "DESNATPU1000Iygx": {"st": 4, "balkon": [[311, 0, 1, 3, 2]], "eg": {"wall": "d0b060", "layer": 1}, "verdachung": 0},
    "DESNATPU1000IrLP": {"st": 5, "balkon": [[130, 0, 1, 4, 5]], "eingang": [130, 0], "eg": {"wall": "dedbd0", "layer": 1}, "verdachung": 0},
    "DESNATPU1000G7Jf": {"st": 4, "eg": STEIN, "verdachung": 2},
    "DESNATPU1000FL6l": {"st": 4, "eg": STEIN, "verdachung": 2},
    "DESNATPU1000CJjc": {"st": 3, "mansarde": [3.4, 0.9], "gauben": 2, "balkon": ecke(310), "verdachung": 1},
    "DESNATPU1000B334": {"st": 3, "balkon": [[311, 0, 1, 2, 5]], "eingang": [311, 0], "verdachung": 0},
    "DESNATPU1000CLzF": {"st": 4, "achsen": [[86, 5], [356, 7]], "balkon": [[41, 0, 1, 2, 2]], "eingang": [41, 0], "eg": STEIN, "verdachung": 1},
    "DESNATPU1000HDPp": {"st": 3, "mansarde": [2.2, 0.9], "gauben": 1, "balkon": [], "eingang": [133, 0], "verdachung": 0},
    "DESNATPU1000FvFT": {"st": 3, "mansarde": [2.2, 0.9], "gauben": 1, "balkon": [[219, 0, 1, 2, 1]], "verdachung": 1},
    "DESNATPU1000GRYX": {"st": 3, "mansarde": [2.2, 0.9], "gauben": 1, "balkon": [[130, 0, 1, 1, 1]], "eingang": [130, 0], "verdachung": 1},
    "DESNATPU1000F8bL": {"st": 5},
    "DESNATPU1000Hhtd": {"st": 5},
    "DESNATPU1000GZ3l": {"st": 4, "verdachung": 0, "stein": 0},
    "DESNATPU1000F6um": {**HEIM, "st": 3, "mansarde": [2.8, 0.9], "gauben": 2},
    "DESNATPU1000JHM3": {**HEIM, "st": 3, "mansarde": [2.8, 0.9], "gauben": 2},
    "DESNATPU1000CvlZ": {"st": 3, "mansarde": [2.8, 0.9], "gauben": 1, "balkon": [], "verdachung": 0, "stein": 0},
    "DESNATPU1000CZlC": {**HEIM, "st": 2, "mansarde": [2.6, 0.9], "gauben": 2},
    "DESNATPU1000Bn93": {**HEIM, "st": 3},
    "DESNATPU1000BIid": {**HEIM, "st": 3},
    "DESNATPU1000HCV9": {**HEIM, "st": 2, "mansarde": [2.6, 0.9], "gauben": 2},
    "DESNATPU1000EAy4": {**HEIM, "st": 4},
    "DESNATPU1000DUN4": {**HEIM, "st": 4},
    "DESNATPU1000DJiK": {"st": 3, "mansarde": MANSARDE, "gauben": 1, "achsen": [[356, 7]], "balkon": [], "verdachung": 1},
    "DESNATPU1000GVVC": {"st": 3, "mansarde": [3.1, 0.9], "gauben": 1, "achsen": [[356, 7]], "balkon": [], "verdachung": 1},
    "DESNATPU1000DHzU": {"st": 3, "mansarde": [3.4, 0.9], "gauben": 1, "achsen": [[356, 7]], "erker": [[356, 3, 1, 2]], "balkon": [], "verdachung": 1},
    "DESNATPU1000Er6I": {"st": 3, "mansarde": [3.4, 0.9], "gauben": 1, "balkon": [[130, 0, 1, 1, 1]], "eingang": [130, 0], "verdachung": 1},
    "DESNATPU1000BnhW": {"st": 3, "mansarde": [3.3, 0.9], "gauben": 1, "balkon": [], "verdachung": 1},
    "DESNATP1cN0000Zc": {"st": 5},
    "DESNATPU1000Fixf": {"st": 4, "eg": STEIN, "verdachung": 0},
    "DESNATPU1000ExnB": {"st": 4, "eg": STEIN, "verdachung": 0},
    "DESNATPU1000Eum0": {"st": 4, "eg": STEIN, "verdachung": 0},
    "DESNATPU1000EOob": {"st": 4, "eg": STEIN, "verdachung": 0},
    "DESNATPU1000FryJ": {"st": 4, "eg": STEIN, "verdachung": 0},
    "DESNATPU1000DvEE": {"st": 4, "eg": STEIN, "verdachung": 0},
    "DESNATPU1000JEy0": {"st": 4, "eg": STEIN, "verdachung": 0},
    "DESNATPU1000H6ot": {"st": 5},
    "DESNATPU1000Ch3M": {"st": 5},
}
# Einzelne Gebäudeteile: Der Mittelbau der Schule ist roter Klinker, die Flügel sind ockerfarben mit roten Fensterbögen (Schule C Zetkin20 DD.JPG).
# Tharandter Straße 36, Reisewitzer Straße 65 und Frankenbergstraße 17 haben die Mansarde nur an den genannten Teilen
TEIL = {
    "DESNATPU1000JD0a": {"_7": {"style": 0, "era": 7, "wall": "ddd0a6", **HEIM, "st": 2, "mansarde": [2.4, 0.9], "gauben": 2, "roof": "#8a4a34"}},
    "DESNATPU1000IFNx": {**{t: {**KLINKER, "wall": "a8885a"} for t in ("_0", "_1", "_3", "_4", "_6", "_7")}, **{t: {**KLINKER, "wall": "a84a2f"} for t in ("_2", "_5", "_900", "_901")}},
    "DESNATPU1000FSRx": {"_1": {"style": 0, "era": 5, "wall": "dfc7a0", "st": 3, "mansarde": [2.7, 0.9], "gauben": 0, "achsen": [[92, 6]], "balkon": [], "eg": PUTZ, "quader": 1, "verdachung": 1,
                                "wand": [[-1799.78, 1359.72, 0], [-1805.06, 1359.77, 3], [-1809.86, 1359.36, 1]]}},
    "DESNATPU1000G0B0": {t: {**KLINKER, "wall": ROT, "st": 3, "mansarde": MANSARDE, "gauben": 1, "achsen": a, "balkon": [], "verdachung": 1} for t, a in (("_0", [[266, 2]]), ("_2", [[356, 3]]))}
    | {"_1": {**KLINKER, "wall": ROT, "st": 4, "achsen": [[332.5, 6.7], [266, 4]], "balkon": ecke(309), "eingang": [309, 0], "verdachung": 1}},
    # Teile aus neubau.py (UMBAU, "teile"): erst die Ecke, dann die niedrigeren Flügel
    "DESNATPU1000JDQr": {"_970": {**KLINKER, "wall": GELB, "st": 4, "achsen": [[266, 3], [176, 5]], "balkon": [[218, 0, 1, 1, 1]], "shape": 260, "verdachung": 1},
                         **{t: {**KLINKER, "wall": GELB, "st": 3, "mansarde": MANSARDE, "gauben": 1, "achsen": a, "balkon": [], "shape": 260, "verdachung": 1}
                            for t, a in (("_971", [[266, 4]]), ("_972", [[176, 2]]))}},
    "DESNATPU1000BlHt": {"_970": {**KLINKER, "wall": "b87a58", "fh": 3.47, "rows": 3, "mansarde": MANSARDE, "gauben": 1, "achsen": [[85, 4]], "balkon": [], "eg": STEIN, "verdachung": 2},
                         "_971": {**KLINKER, "wall": "b87a58", "fh": 3.47, "rows": 4, "achsen": [[355, 6.4], [85, 1]], "balkon": ecke(33), "eingang": [33, 0], "eg": STEIN, "verdachung": 2,
                                  "wand": [[-2051.37, 1338.15, 2], [-2044.74, 1337.93, 4], [-2038.2, 1337.26, 1]]}},
    "DESNATPU1000HbjU": {"_970": {"style": 0, "era": 6, "wall": "d8c790", "fh": 3.45, "rows": 4, "achsen": [[310, 1], [357, 1], [264, 1]], "balkon": [], "eingang": [310, 0], "verdachung": 2},
                         "_971": {"style": 0, "era": 6, "wall": "d8c790", "fh": 3.45, "rows": 3, "mansarde": [3.2, 0.9], "gauben": 2, "balkon": [], "verdachung": 2}},
    "DESNATPU1000GNrn": {"_970": {**KLINKER, "wall": ROT, "fh": 3.27, "rows": 3, "mansarde": [2.8, 0.9], "gauben": 1, "achsen": [[86, 4]], "balkon": [], "eg": STEIN, "verdachung": 1},
                         "_971": {**KLINKER, "wall": ROT, "fh": 3.27, "rows": 4, "achsen": [[176, 7], [86, 1]], "balkon": ecke(131), "eingang": [131, 0], "eg": STEIN, "verdachung": 1}},
    "DESNATPU1000DmZz": {"_970": {"style": 0, "era": 7, "wall": "d59f8a", "fh": 3.85, "rows": 4, "erker": [], "turm": False, "zwerch": [], "achsen": [[279, 2]], "balkon": [], "shape": 260, "verdachung": 0, "wand": [[-2020.0, 2097.3, 0]]},
                         "_971": {"style": 0, "era": 7, "wall": "d59f8a", "fh": 3.85, "rows": 3, "erker": [], "turm": False, "zwerch": [], "achsen": [[279, 4], [209, 3]], "gauben": 1, "balkon": [], "shape": 260, "verdachung": 0}},
    "DESNATPU1000HkHb": {"_970": {"style": 0, "era": 7, "wall": "d5d0c2", "fh": 3.76, "rows": 3, "erker": [], "turm": False, "zwerch": [], "achsen": [[344, 1], [278, 1]], "balkon": [], "shape": 260, "verdachung": 0},
                         "_971": {"style": 0, "era": 7, "wall": "d5d0c2", "fh": 3.76, "rows": 3, "erker": [], "turm": False, "zwerch": [], "achsen": [[344, 2], [278, 5]], "gauben": 1, "balkon": [[278, 4, 1, 2, 1]], "shape": 260, "verdachung": 0}},
    "DESNATPU1000FCdc": {"_970": {**KLINKER, "wall": "be9455", "fh": 3.63, "rows": 3, "achsen": [[97, 3]], "balkon": [], "eg": STEIN, "quader": 1, "verdachung": 1},
                         "_971": {**KLINKER, "wall": "be9455", "st": 3, "mansarde": [2.3, 0.9], "gauben": 0, "achsen": [[97, 2], [186, 4.48], [6, 4]], "balkon": [], "eg": STEIN, "quader": 1, "verdachung": 1}},
    "DESNATPU1000FZTN": {"_1": {**KLINKER, "wall": ORANGE, "st": 3, "mansarde": MANSARDE, "gauben": 2, "verdachung": 1}},
}
# Modell, x, z, Höhe über der Traufe (ab 15 Höhe über Null, "M" Fuß der Mansarde), Drehung, Faktor Breite, Faktor Höhe
HELM = {
    "DESNATPU1000Jdzn": [("eck_eb10", -1778.5, 889.6, 20.0, 0.0, 1.0, 1.0)],
    "DESNATPU1000D7Fp": [("bau_turnhalle", -2287.73, 1102.05, 18.7, -86.1, 1.0, 1.0)],          # ganzer Bau (bauten.py), Höhe des Bodens
    "DESNATPU1000I7XB": [("bau_sporthalle", -2284.63, 1196.63, 19.35, -86.34, 1.0, 1.0)],
    # Knoten Kesselsdorfer, Tharandter und Freiberger Straße (knoten.py): ganze Häuser, Ursprung 20 m über Null der Karte
    "DESNATPU1000HmkX": [("bau_passage", -1912.0, 770.0, 20.0, 0.0, 1.0, 1.0)],
    "DESNATPU1000DXE7": [("bau_kaiserhof", -1870.0, 682.0, 20.0, 0.0, 1.0, 1.0), ("bau_loebtauer", -1822.0, 636.0, 20.0, 0.0, 1.0, 1.0)],    # der Wohnblock von 2026 fehlt im LoD2
    "DESNATPU1000Bpbv": [("bau_schule12", -2298.0, 871.0, 20.0, 0.0, 1.0, 1.0)],                # 35. Grundschule (schule12.py)
    "DESNATP1cN0000h6": [("bau_anbau12", -2236.0, 929.0, 20.0, 0.0, 1.0, 1.0)],
    "DESNATP16f0000EU": [("bau_kes8", -1932.0, 684.0, 20.0, 0.0, 1.0, 1.0)],
    "DESNATPU1000HEvu": [("bau_rw78", -2026.0, 1666.0, 20.0, 0.0, 1.0, 1.0)],                    # Häuser nach der Fotoreihe von 2022 (haeuser22.py)
    "DESNATPU1000ISIU": [("bau_rw80", -2045.0, 1704.0, 20.0, 0.0, 1.0, 1.0)],
    "DESNATPU1000Fs7o": [("bau_rw5", -2070.0, 631.0, 20.0, 0.0, 1.0, 1.0)],
    "DESNATPU1000D9LW": [("bau_th13", -1812.0, 1076.0, 20.0, 0.0, 1.0, 1.0)],
    "DESNATPU1000HQxP": [("bau_rw72", -2023.0, 1594.0, 20.0, 0.0, 1.0, 1.0)],
    "DESNATPU1000Efpi": [("bau_rw68", -2025.0, 1550.0, 20.0, 0.0, 1.0, 1.0)],
    "DESNATP1cN0000Ye": [("bau_th74", -2039.0, 1997.0, 20.0, 0.0, 1.0, 1.0)],
    "DESNATPU1000BxuA": [("helm_zwiebel", -2116.2, 1317.6, 0.0, -131, 0.95, 0.97), ("eck_bp16", -2115.15, 1318.78, 18.96, 0.0, 1.0, 1.0), ("giebel_loggia", -2115.45, 1304.25, 0.0, -86, 1.0, 1.0)],
    "DESNATPU1000BlHt": [("helm_haube", -2035.3, 1339.2, 33.29, -33, 0.95, 1.05)],
    "DESNATPU1000CmIm": [("helm_haube", -2088.3, 1342.7, 0.0, 49, 0.95, 1.05)],
    "DESNATPU1000FaCa": [("helm_spitz", -2005.4, 1337.3, 0.0, 48, 0.92, 1.0)],
    "DESNATPU1000IHnn": [("helm_spitz", -1979.5, 1334.6, 0.0, 4, 0.8, 0.9), ("loggia_11", -1979.7, 1332.85, 15.77, 4, 1.0, 1.0)],
    "DESNATPU1000CPiL": [("helm_laterne", -2119.4, 1271.0, 0.0, -86, 0.86, 1.0), ("helm_laterne", -2119.4, 1275.0, 0.0, -86, 0.86, 1.0)],
    "DESNATPU1000DTFS": [("helm_mansard", -2016.6, 1192.6, 0.0, -176, 1.0, 1.1)],
    "DESNATPU1000GBJ4": [("helm_mansard", -1963.6, 1188.9, 0.0, -86, 1.0, 1.1)],
    "DESNATPU1000FuP1": [("giebel_zier", -1933.9, 1275.6, 0.0, 94, 1.0, 1.0)],
    "DESNATPU1000IGrK": [("eck_66", -2021.25, 1517.85, -2.9, -41, 1.0, 1.0), ("helm_walm", -2023.25, 1520.0, 0.0, -41, 1.0, 1.0)],
    "DESNATPU1000G0B0": [("helm_walm_rot", -1992.0, 1517.2, 0.0, 51, 1.0, 1.0)],
    "DESNATPU1000BkYC": [("turm_kuppel", -1866.1, 1686.85, -2.7, 63, 1.03, 1.12), ("turm_kuppel", -1872.9, 1700.0, -2.7, 63, 1.03, 1.12)],
    "DESNATPU1000GTI4": [("helm_stumpf", -2120.95, 1249.9, 0.0, -86, 1.0, 1.0)],
    "DESNATPU1000IsU6": [("helm_achteck", -2123.8, 1228.55, 0.0, -39, 1.0, 1.0), ("eck_bp21", -2121.98, 1226.37, 18.89, 0.0, 1.0, 1.0), ("giebel_loggia", -2120.44, 1240.9, 0.0, -86, 0.85, 1.0)],
    "DESNATPU1000GNrn": [("helm_glockenstuhl", -2046.3, 1195.1, 33.22, -130, 1.0, 1.0)],
    "DESNATPU1000EU0C": [("helm_spitz", -1952.9, 1332.7, 0.0, -40, 1.15, 0.95)],
    "DESNATPU1000HMzy": [("eck_45", -2175.18, 1323.06, 0.0, 139, 1.0, 1.0)],
    "DESNATPU1000Do9h": [("eck_45", -2181.86, 1230.84, 0.0, 49, 1.0, 1.0)],
    "DESNATPU1000CSEG": [("vor_bue39", -2179.2, 1277.02, 19.75, 94.4, 1.0, 1.0)],                      # Säulenlaube vor 39 und 41, Höhe des Bodens
    "DESNATPU1000C1oG": [("helm_bue9", -2208.1, 849.0, 0.0, 142, 1.0, 1.0)],
    "DESNATPU1000GOGI": [("helm_bue11", -2206.1, 885.1, 0.0, 49, 1.0, 1.0)],
    "DESNATPU1000Gkkp": [("turm_bue5", -2214.9, 791.99, "M", 94, 1.0, 0.84)],
    "DESNATPU1000EAdt": [("turm_bue5", -2213.03, 818.09, "M", 94, 1.0, 0.84)],
    "DESNATPU1000G7Rj": [("giebel_bue13", -2205.8, 918.9, "M", 94, 1.0, 1.0)],
    "DESNATPU1000DW7F": [("giebel_bue17", -2203.6, 944.5, "M", 94, 1.0, 1.0)],
    "DESNATPU1000GBlk": [("giebel_bue17", -2202.36, 962.0, "M", 94, 1.0, 1.0)],
    "DESNATPU1000B6eD": [("giebel_bue19", -2200.8, 987.6, "M", 94, 1.0, 1.0)],
    "DESNATPU1000GSIl": [("helm_tempel", -2242.6, 747.5, 0.0, -31, 1.0, 1.0)],
    "DESNATPU1000CDju": [("eck_12", -1911.15, 932.85, -3.7, 0.0, 1.0, 1.0), ("helm_offen", -1912.3, 934.4, 0.0, -35, 1.0, 1.0),
                         # Sandsteinbalkone im ersten und zweiten Obergeschoss: Tharandter Straße und abgeschrägte Ecke, Höhe des Fußbodens
                         ("balkon_12", -1907.58, 942.78, 17.16, -72.0, 1.0, 1.0), ("balkon_12", -1907.58, 942.78, 20.84, -72.0, 1.0, 1.0),
                         ("balkon_12e", -1911.13, 932.86, 17.16, -35.7, 1.0, 1.0), ("balkon_12e", -1911.13, 932.86, 20.84, -35.7, 1.0, 1.0),
                         # fehlende Stützmauern (mauern.py): Rathauskeller, Anton-Weck-Straße 2, 1 und 3
                         ("bau_rathauskeller", -1866.0, 868.0, 20.0, 0.0, 1.0, 1.0), ("bau_gartenmauer", -1896.0, 972.0, 20.0, 0.0, 1.0, 1.0), ("bau_hofmauer", -1874.0, 1030.0, 20.0, 0.0, 1.0, 1.0),
                         # Terrasse über der Weißeritz, Gartenterrasse, Tiefhof, Zufahrt, Villen und Schuppen (mauern.py)
                         ("bau_terrassenmauer", -1818.0, 1020.0, 20.0, 0.0, 1.0, 1.0), ("bau_gartenterrasse", -1896.0, 1230.0, 20.0, 0.0, 1.0, 1.0), ("bau_tiefhof", -1928.0, 942.0, 20.0, 0.0, 1.0, 1.0), ("bau_zufahrtsmauer", -2184.0, 1806.0, 20.0, 0.0, 1.0, 1.0), ("bau_villenmauer", -1888.0, 1290.0, 20.0, 0.0, 1.0, 1.0), ("bau_schuppenmauer", -1868.0, 1118.0, 20.0, 0.0, 1.0, 1.0),
                         ("bau_rampe_mohorner", -2165.0, 1655.0, 20.0, 0.0, 1.0, 1.0), ("bau_rampe_parkhof", -2133.0, 648.0, 20.0, 0.0, 1.0, 1.0)],
    "DESNATPU1000DmZz": [("helm_glocke", -2019.75, 2094.25, 34.35, 131, 1.0, 0.75), ("giebel_schweif", -2021.65, 2091.0, 34.35, 81, 1.0, 0.86), ("eck_77", -2021.32, 2096.27, 17.65, 0.0, 1.0, 1.0)],
    "DESNATPU1000HkHb": [("eck_67", -2002.92, 1968.56, 30.11, 0.0, 1.0, 1.0)],
    # Aufsatz und Gauben: Erker, Attika und Mansardgauben der Nr. 44, Höhe der Haustraufe 12,6 m
    "DESNATPU1000FCdc": [("eck_44", -1802.35, 1451.05, 23.62, -96.4, 1.0, 1.0), ("gaube_44", -1802.3, 1445.85, 23.7, -96.8, 1.0, 1.0), ("gaube_44", -1803.43, 1456.2, 23.7, -96.0, 1.0, 1.0),
                         ("gaube_44", -1816.6, 1456.7, 23.7, -186, 1.0, 1.0), ("gaube_44", -1806.9, 1457.7, 23.7, -186, 1.0, 1.0), ("gaube_44d", -1812.5, 1457.15, 23.7, -186, 1.0, 1.0)],
    "DESNATPU1000HwjX": [("helm_glocke_schlank", -1994.7, 2107.5, 0.0, -171, 1.0, 1.0)],
    "DESNATPU1000Ftgb": [("turm_eck", -1870.7, 1748.1, 0.0, -44, 1.0, 1.0)],
    "DESNATPU1000IFNx": [("giebel_schule", -2357.55, 1298.75, 37.6, -176, 1.0, 1.0),
                         ("tor_schule", -2354.1, 1340.85, 22.44, 4.3, 1.0, 1.0)]           # Straßenzaun von (-2389,4, 1345,8) bis zum Tor
    + [("zaun_schule", -2389.4 + 0.99716 * d, 1345.8 - 0.0753 * d, y, 4.3, 1.0, 1.0) for d, y in ((2.875, 23.1), (8.625, 23.0), (14.375, 22.93), (20.125, 22.84))]
    + [("zaun_schule_tor", -2365.67, 1344.01, 22.77, 4.3, 1.0, 1.0), ("zaun_schule_kurz", -2363.42, 1343.84, 22.74, 4.3, 1.0, 1.0)],
    # Gauben, Attika der Südseite und Spitzhelm nach Foto, Attika der Nordseite nur nach DOM1 (gleiche Höhe, Fenster angenommen)
    "DESNATPU1000FSRx": [("giebel_36", -1797.0, 1351.9, -2.7, -92, 1.0, 1.0), ("attika_36", -1805.06, 1359.77, 20.68, -182, 1.0, 1.0), ("attika_36", -1803.89, 1344.23, 20.68, -2, 0.79, 1.0),
                         ("gaube_36", -1797.09, 1345.7, 20.68, -92, 1.0, 1.0), ("gaube_36", -1797.16, 1347.7, 20.68, -92, 1.0, 1.0),
                         ("gaube_36", -1797.46, 1356.25, 20.68, -92, 1.0, 1.0), ("gaube_36", -1797.54, 1358.6, 20.68, -92, 1.0, 1.0), ("helm_36", -1805.0, 1351.6, 26.32, 0.0, 1.0, 1.0)],
    "DESNATPU1000D0lu": [("giebel_56", -1866.3, 1629.55, -2.9, -118, 1.0, 1.0)],
    "DESNATPU1000HydX": [("giebel_cz12", -2236.5, 1330.6, -2.9, -176, 0.97, 1.0)],
    "DESNATPU1000Hoqk": [("giebel_cz14", -2265.0, 1333.05, -2.9, -176, 1.0, 1.2)],
    "DESNATPU1000GpZK": [("eck_cz15", -2280.2, 1355.85, -2.9, -40, 1.0, 1.0)],
    "DESNATPU1000GBPQ": [("helm_kegel", -2077.5, 2139.7, 34.5, -171, 1.0, 0.97)],
    "DESNATPU1000JNd9": [("giebel_zier", -2159.9, 1322.6, 35.28, -176, 0.95, 0.95)],
    "DESNATPU1000JDQr": [("giebel_trapez", -1992.4, 1494.3, 28.58, -176, 0.85, 0.87), ("giebel_trapez", -1996.6, 1490.6, 28.58, 94, 0.92, 0.87)],
    "DESNATPU1000CLzF": [("turm_wald2", -2115.1, 1348.1, 0.0, -41, 1.0, 1.0)],
    "DESNATPU1000HDPp": [("turm_wald12", -2102.8, 1500.05, 0.0, -133, 1.0, 1.0)],
    "DESNATPU1000FvFT": [("turm_fra20", -2077.4, 1498.1, 0.94, -219, 1.0, 1.0)],
    "DESNATPU1000GRYX": [("turm_fra16", -2024.7, 1493.85, 0.0, -130, 1.0, 1.0)],
    "DESNATPU1000B334": [("turm_cz13", -2255.1, 1356.15, 0.0, -311, 1.0, 1.0)],
    "DESNATPU1000IrLP": [("dach_post34", -2126.35, 1197.4, 0.0, -130, 1.0, 1.0)],
    "DESNATPU1000G7Jf": [("giebel_sch17", -2169.2, 879.75, 30.4, -356, 1.0, 1.0), ("giebel_sch17", -2186.7, 880.75, 30.4, -356, 1.0, 1.0)],
    "DESNATPU1000Er6I": [("eck_66", -1940.45, 1489.3, "M", -130, 1.0, 1.1), ("giebel_hb10", -1943.7, 1490.6, 27.1, -176, 1.0, 1.0), ("giebel_hb10", -1939.7, 1486.2, 27.1, -86, 0.9, 1.0)],
    "DESNATPU1000BnhW": [("eck_66", -1918.21, 1487.84, "M", -221, 0.9, 1.08)],
    "DESNATPU1000DHzU": [("turm_kuppel", -1892.3, 1326.15, "M", -356, 1.15, 1.75)],
}


def rot(farbe):
    r, b = int(farbe[1:3], 16), int(farbe[5:7], 16)
    return r - b > 45


def mansarden(alle, look, schraege):
    """Mansarden aus mansarden.json eintragen: Fotos gehen vor. Rote Dächer behalten die Farbe der Karte, sonst Schiefer. ANNAHME: Gauben an jeder zweiten Achse"""
    n = 0
    for b in alle:
        m = schraege.get(b["id"])
        vor = look.get(b["gid"], {})
        if not m or b["gid"] in TEIL or "mansarde" in vor:
            continue
        f = {"gauben": 2, **vor, "st": m[0], "mansarde": [m[1], 0.9]}
        if rot(b["roof_col"]):
            f["roof"] = b["roof_col"]
        if "era" not in f and b["era"] >= 9:                    # Baujahr der Sanierung in der Karte. ANNAHME: um 1900
            f["era"] = 5
        look[b["id"]] = f
        n += 1
    print("  Mansarden aus OSM und DOM1:", n)


def main():
    tiles, heights, out = sys.argv[1:4]
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mansarden.json"), encoding="utf-8") as f:
        schraege = json.load(f)
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "traufen.json"), encoding="utf-8") as f:
        streifen = json.load(f)
    fuss = {k.split("_")[0]: v[1] for k, v in schraege.items()}
    offen = dict(LUFT)
    rest = set(HAUS) | set(HELM) | set(TEIL) | set(DETAIL)
    for key in ("408_5654", "408_5652"):
        with open(os.path.join(tiles, key, "city.json"), encoding="utf-8") as f:
            alle = json.load(f)["buildings"]
        for g in sorted({b["gid"] for b in alle}):               # Häuser nur aus dem Luftbild: Kennung an den letzten vier Stellen, Foto geht vor
            q = offen.pop(g[-4:], None)
            if q and g not in HAUS:
                HAUS[g] = q
                rest.add(g)
        low = [b for b in alle if not b["stacked"] and not b["elev"] and b["gid"] in rest]
        with open(os.path.join(heights, key + ".json"), encoding="utf-8") as f:
            err = json.load(f)
        top = {}
        for b in low:                     # Hauptteil: höchste Traufe, berichtigt wie im Spiel (tools/lod2_heights.py)
            e = err.get(b["id"].replace("DESNAT", "", 1), 0) * 0.01
            top[b["gid"]] = max(top.get(b["gid"], -99.0), b["ref"] + b["eave"] - (0.0 if b["eave"] - e < 2.2 else e))
        if not top:
            continue
        rest -= set(top)
        res = {"look": {g: HAUS[g][1] | DETAIL.get(g, {}) for g in sorted(top) if g in HAUS} | {g + t: f for g in sorted(top) for t, f in TEIL.get(g, {}).items()},
               "helme": [[m, x, z, round(top[g] - fuss[g] if h == "M" else h if h >= 15 else top[g] + h, 2), a, sb, sh] for g in sorted(top) for m, x, z, h, a, sb, sh in HELM.get(g, [])]}
        mansarden([b for b in alle if not b["stacked"]], res["look"], schraege)
        res["traufe"] = {b["id"]: streifen[b["id"]] for b in alle if b["id"] in streifen}
        with open(os.path.join(out, f"look_{key}.json"), "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, separators=(",", ":"))
        print(key, "Häuser", len(res["look"]), "Helme", len(res["helme"]))
        for h in res["helme"]:
            print("  ", h)
    print("ohne Haus in der Karte:", sorted(rest), sorted(offen))


main()
