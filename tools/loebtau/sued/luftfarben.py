"""Wandfarben und Material der Häuser ohne Foto, abgelesen an Luftbildern.

Senkrechte Luftbilder zeigen auch Wände: Abseits des Bildmittelpunkts kippen Häuser um 0,1 bis 0,3 m je Meter Höhe nach außen, in jedem Jahrgang
anders. Ausgewertet sind die Jahrgänge 2003 bis 2025 der Landeshauptstadt Dresden (WMS, offen) gegen das lagetreue Bild DOP20 des GeoSN. Belegt sind
Farbton (hell, gelblich, rötlich), Klinker oder Putz und das ungefähre Baualter (fehlt das Haus 2015, ist es neu). Fensterzahl und Schmuck sind so nicht
lesbar und bleiben dem Baukasten überlassen. Die Bilder sind bei Sonne überbelichtet, der genaue Farbwert ist deshalb geschätzt. Mit "2025" ist der
Dienst "Orthophotos 2025/2026" gemeint, der die nordwestliche Stadthälfte im Stand vom 13.03.2026 zeigt.

Würfelhäuser mit Klinker nur zur Straße: Der Klinker läuft rund 3 m um die Ecke, die übrige Seitenwand und die Rückseite sind hell verputzt. Dafür
steht das Feld "seiten": {"az": Azimute der Klinkerfronten, "um": Länge des Klinkers an der Seitenwand in m, "wall": Putzfarbe}.
"""
WEISS, CREME, SAND, PFIRSICH, ROSE, GRAU = "e4e0d6", "e6dcc6", "e0d0b0", "e6d2bf", "e2cfc6", "d6d5cf"


def putz(farbe, **mehr):
    return {"style": 0, "wall": farbe, **mehr}


def klinker(farbe, seite=None, az=(), um=3.0, **mehr):
    r = {"style": 6, "era": 6, "wall": farbe, **mehr}
    return r | ({"seiten": {"az": list(az), "um": um, "wall": seite}} if seite else {})


# Kennung (letzte vier Stellen): (Adresse, Felder, Jahrgänge und Seiten, in denen es zu sehen ist)
LUFT = {
    "GifZ": ("Reisewitzer Straße 2", putz(WEISS), "2021 S, 2006 N"),
    "BkPr": ("Reisewitzer Straße 3", putz(CREME), "2021 S"),
    "HM2K": ("Reisewitzer Straße 16", putz("e6dcbc"), "2021 S, blassgelb"),
    "00ir": ("Reisewitzer Straße 21", putz(WEISS, era=12), "2021 und 2025 S; 2018 noch Baulücke"),
    "FZDb": ("Reisewitzer Straße 22", putz(CREME), "2012 S, 2015 N"),
    "DK27": ("Reisewitzer Straße 23", putz(WEISS), "2012 S, 2015 N; kein Klinker"),
    "IgTT": ("Reisewitzer Straße 24", putz("e4dccb"), "2012 S, 2015 N; kein Klinker"),
    "HUGU": ("Reisewitzer Straße 28", putz("b9574a"), "2015 S und O, kräftig rot"),
    "EMit": ("Reisewitzer Straße 29", putz(GRAU), "2015 S, hellgrau mit dunklem Gurt"),
    "I7o1": ("Reisewitzer Straße 30", putz(ROSE), "2015 S, blassrosa"),
    "FwTd": ("Reisewitzer Straße 31", putz(CREME), "2015 S"),
    "EeeU": ("Reisewitzer Straße 32", putz(PFIRSICH), "2015 S"),
    "Dtfj": ("Reisewitzer Straße 33", putz(PFIRSICH), "2015 S"),
    "Cjrq": ("Reisewitzer Straße 34, Hinterhaus", putz(CREME), "2015 S"),
    "IwQJ": ("Reisewitzer Straße 34", putz(WEISS), "2015 und 2018 S; kein Klinker"),
    "Cx70": ("Reisewitzer Straße 35", putz(PFIRSICH), "2015 und 2018 S; kein Klinker"),
    "EtnE": ("Reisewitzer Straße 36", putz(PFIRSICH), "2015 und 2018 S"),
    "FYgq": ("Reisewitzer Straße 39", putz(WEISS), "2018 S, 2003 O"),
    "BX5N": ("Reisewitzer Straße 41", klinker("a65f48", WEISS, (270,)), "2018 S: Klinkerstreifen an der Straßenecke"),
    "GmlJ": ("Reisewitzer Straße 42", putz(CREME), "2018 S"),
    "GFpr": ("Reisewitzer Straße 43", klinker("a2583f", CREME, (270,)), "2012 und 2018 S, 2009 W: Klinker nur zur Straße und um die Ecke"),
    "FDtH": ("Reisewitzer Straße 44", putz(CREME), "2012 und 2015 S"),
    "JW36": ("Reisewitzer Straße 45", klinker("ac6646", CREME, (270,)), "2012 und 2018 S, 2009 W: Klinker nur zur Straße und um die Ecke"),
    "IeBX": ("Reisewitzer Straße 46", putz("e4d5b8"), "2015 und 2018 S: cremefarben mit gelbbraunen Bändern; kein roter Klinker"),
    "DPbO": ("Reisewitzer Straße 47", klinker("a9614a", WEISS, (270,)), "2018 S, 2009 W: Klinker nur zur Straße und um die Ecke"),
    "DX7m": ("Reisewitzer Straße 48", putz("e2d2b6"), "2015 und 2018 S: cremefarben mit gelbbraunen Bändern; kein roter Klinker"),
    "FQ9M": ("Reisewitzer Straße 50", putz(CREME), "2018 S"),
    "GUYN": ("Reisewitzer Straße 53", klinker("99694c", WEISS, (270, 0, 180), 0.0), "2009 N: brauner Klinker über die ganze Seite, 2003 O: Rückseite weiß"),
    "Cczb": ("Reisewitzer Straße 54", putz(WEISS), "2009 N; kein Klinker"),
    "BU2f": ("Reisewitzer Straße 55", klinker("b06a4a", WEISS, (270,)), "2009 N, 2003 O: Klinker zur Straße und um die Ecke, Seite und Rückseite weiß"),
    "H6KM": ("Reisewitzer Straße 56", putz(CREME), "2009 N; kein Klinker"),
    "HMcB": ("Reisewitzer Straße 57", klinker("a4533f", WEISS, (270, 0, 180), 0.0), "2009 N: roter Klinker über die ganze Seite, 2003 O: Rückseite weiß"),
    "E9Sp": ("Reisewitzer Straße 58", putz("d79a80"), "2009 N, lachsfarben"),
    "B98E": ("Reisewitzer Straße 59", putz("cdbfa6"), "2009 N, beige"),
    "CreI": ("Reisewitzer Straße 60", putz(ROSE), "2009 N, blassrosa"),
    "GuMj": ("Reisewitzer Straße 62", klinker("a44a3c"), "2009 N, rot"),
    "B05w": ("Reisewitzer Straße 67", putz("dfc096"), "2006 S, 2025 N, ocker"),
    "Efpi": ("Reisewitzer Straße 68", putz("e4cfa6"), "2025 N, 2015 O"),
    "C67b": ("Reisewitzer Straße 69", putz("e0b890"), "2025 N, 2021 W, apricot"),
    "Ch4I": ("Reisewitzer Straße 71", putz("dccbb0"), "2025 N"),
    "HQxP": ("Reisewitzer Straße 72", putz(WEISS), "2006 S, 2025 N; kein Klinker"),
    "00Za": ("Reisewitzer Straße 75", {"wall": "e2e2de"}, "2021 und 2025 N, Neubau nach 2006"),
    "DWDA": ("Reisewitzer Straße 76", putz(PFIRSICH), "2006 S, 2025 N"),
    "HEvu": ("Reisewitzer Straße 78", putz(WEISS, era=12), "2025 N; 2006 und 2015 noch unbebaut"),
    "00ZX": ("Reisewitzer Straße 79", {"wall": "e4e4e0"}, "2021 und 2025 N"),
    "00ZT": ("Reisewitzer Straße 81", {"wall": "e4e4e0"}, "2021 und 2025 N"),
    "ISIU": ("Reisewitzer Straße 80", {"wall": "ad8a78"}, "2021 und 2025 N, rötlichbraun"),
    "HDKr": ("Tharandter Straße 3", putz(WEISS), "2018 S, 2021 O"),
    "FDUv": ("Tharandter Straße 5, Hinterhaus", putz("e4dccb"), "2018 S"),
    "EyZE": ("Tharandter Straße 8", putz(CREME), "2015 S, 2003 O, 2006 W; kein Klinker"),
    "ILw2": ("Tharandter Straße 10", putz("d9d2c2"), "2015 S, 2006 W, 2025 O; nicht ocker"),
    "JOYV": ("Tharandter Straße 11", putz(PFIRSICH), "2015 S"),
    "IRh4": ("Tharandter Straße 11a", putz(WEISS), "2018 S"),
    "D9LW": ("Tharandter Straße 13", {"wall": "e2dccc"}, "2021 O, 2018 W; türkise Felder an der Westseite fehlen"),
    "Ead1": ("Tharandter Straße 21", putz(CREME), "2012 W"),
    "F5MW": ("Tharandter Straße 35", {"wall": "ddd8cc"}, "2015 O"),
    "DxuD": ("Tharandter Straße 42", putz(CREME), "2009 N, 2012 W; kein Klinker"),
    "JA73": ("Tharandter Straße 43", putz(WEISS), "2009 S, 2015 O"),
    "F3zh": ("Tharandter Straße 45a", putz(CREME), "2009 S, 2025 N"),
    "JMZj": ("Tharandter Straße 45b", putz(CREME), "2009 S, 2025 N"),
    "Dz86": ("Tharandter Straße 45c", putz(CREME), "2006 S, 2025 N"),
    "HIjR": ("Tharandter Straße 47", putz("dfe0d2"), "2009 S, 2012 W, 2025 N; kein Klinker"),
    "HciQ": ("Tharandter Straße 62", klinker("a8674f"), "2015 N, rötlich; ob Klinker oder Putz, ist nicht sicher"),
    "CJuv": ("Tharandter Straße 64", putz(ROSE), "2006 S, 2015 N"),
    "I5wD": ("Tharandter Straße 78", klinker("ad5c46"), "2021 N, 2025 S"),
    "FE59": ("Tharandter Straße 80", klinker("b8694f"), "2025 S und W"),
    "D6JO": ("Tharandter Straße 33", {"wall": "dcd9d0"}, "2015 O, hell"),
    "GDtO": ("Tharandter Straße 37", {"wall": "dcd9d0"}, "2015 O, hell"),
    "00Ye": ("Tharandter Straße 74", {"wall": "e2dccb"}, "2021 und 2025 S, hell"),
    "JeSs": ("Bienertstraße 2", putz(WEISS), "2025 S und O"),
    "GRYX": ("Frankenbergstraße 16", klinker("a04a3b"), "2009 N, rot"),
    "C5Um": ("Frankenbergstraße 18", putz(WEISS), "2009 N"),
    "BhzO": ("Frankenbergstraße 4", putz(WEISS), "2009 N, 2015 W, 2003 O"),
    "F71c": ("Mohorner Straße 8", putz("d9b6b6"), "2015 bis 2025 N, rosa; Westseite heller"),
    "BHkz": ("Mohorner Straße 4", putz(GRAU), "2015 N, 2021 W"),
    "BiiS": ("Mohorner Straße 1", putz(WEISS), "2006 S, 2003 O; nicht ocker"),
    "H35o": ("Hainsberger Straße 13", putz(PFIRSICH), "2025 N"),
    "FUDr": ("Hainsberger Straße 15", putz(GRAU), "2025 N"),
    "FAKC": ("Fritz-Schulze-Straße 4", klinker("b2614a"), "2025 S: orangerot mit hellen Einfassungen und Gurten"),
    "HpIL": ("neben Paschkystraße 2", putz(CREME), "2025 S"),
    "CGvP": ("Paschkystraße 4", putz(WEISS), "2021 S"),
    "BCkY": ("Paschkystraße 6", putz(WEISS), "2021 S"),
    "BAch": ("Schillingstraße 1b", putz(PFIRSICH), "2015 S"),
    "GYHF": ("Schillingstraße 2", putz("e6dab9"), "2021 S, 2025 O, blassgelb"),
    "EZlg": ("Schillingstraße 4", putz(CREME), "2021 S, 2015 N und W, 2025 O; kein Klinker"),
    "HbjU": ("Schillingstraße 7", putz(CREME), "2015 S"),
    "JVuw": ("Schillingstraße 9", putz(CREME), "2015 S; nicht grün"),
    "CG5Z": ("Anton-Weck-Straße 4", putz(PFIRSICH), "2015 S"),
    "00hs": ("Anton-Weck-Straße 9", {"wall": WEISS}, "2018 Rohbau, 2021 S"),
    "DXtd": ("Anton-Weck-Straße 10", putz(CREME), "2015 S; nicht ocker"),
    "J4gy": ("Wernerstraße 35", putz("e6dab9"), "2021 S, blassgelb"),
    "GhrF": ("Waldheimer Straße 7", putz(PFIRSICH), "2009 N"),
    "HBRU": ("Waldheimer Straße 9", putz("dfbd9c"), "2009 N, apricot"),
    "Bskf": ("Waldheimer Straße 17", putz(WEISS), "2006 S, 2015 O"),
    "IdGq": ("östlich der Tharandter Straße (-1795, 1135)", putz(PFIRSICH), "2015 S; nicht braun"),
    "FaOi": ("hinter Reisewitzer Straße 27 (-2032, 897)", putz("d8d3c4"), "2015 S, hellgrau"),
    "BLdh": ("nördlich der Kesselsdorfer Straße (-2049, 727)", putz(CREME), "2021 S"),
    "Dczr": ("Löbtauer Straße (-2055, 553)", putz("e6dab9"), "2021 S; kein Klinker"),
    "BYtq": ("Hof der Tharandter Straße (-1823, 1354)", putz(CREME), "2009 N, 2003 O; kein Klinker"),
    "Fqib": ("Tharandter Straße 5", putz("e2d6bb", roof="#8f4a38"), "2015 und 2018 S, 2009 W: rotes Dach, heller Südgiebel ohne Fenster, Hofseite cremefarben"),
    "00Fz": ("Tharandter Straße 10a", putz(WEISS, era=12), "2015 und 2018 S: Neubau, 2009 noch unbebaut, weiß, das zurückgesetzte Geschoss ist rötlich"),
    "GS13": ("Tharandter Straße 19", putz(WEISS), "2015 und 2018 S und O"),
    "BK0M": ("Würzburger Straße 14", putz(CREME, roof="#b0583a"), "2015 bis 2021 S: orangerotes Dach mit Gauben, heller Putz"),
    "I1q2": ("Hinterhaus Waldheimer Straße 7", putz(WEISS), "2009 N und W; nicht ocker"),
}

# Baualter der Karte (9 bis 12) passt nicht: Mansarddach über drei bis vier Geschossen von rund 4 m Höhe, das Haus steht schon 2003. Das ist die Bauart
# der Würfelhäuser um 1900. Annahme nach Dachform und Geschosshöhe, ein Baujahr ist nicht belegt
UM_1900 = ["Dtfj", "FYgq", "E9Sp", "B98E", "DWDA", "F71c", "BHkz", "HbjU", "JVuw", "H35o", "FUDr", "CJuv", "JMZj", "Dz86", "FaOi"]
for kennung in UM_1900:
    LUFT[kennung][1]["era"] = 6
