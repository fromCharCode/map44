"""Schreibt assets/strasse/korrektur/<kachel>.json aus gemessenen Kanten. Aufruf: strassen_korrektur.py <tiles-ordner> [zielordner]
Kanten in Metern neben der alten Achse, links negativ, rechts positiv in Wegrichtung der Karte, abgelesen am geradegezogenen Luftbild.
Alle Einträge stehen hier, auch die der Brückendecks, sonst gingen sie beim nächsten Lauf verloren"""
import json, math, os, sys
D = sys.argv[1] + "/"
L = "Luftbild der Landesvermessung (20 cm), Kanten quer zur Achse gemessen: "
A = "Luftbild der Landesvermessung (20 cm), Parkreihe gemessen, die andere Kante liegt im Schatten und ist aus der Fahrgasse geschlossen: "
B = "Luftbild der Landesvermessung (20 cm), Bord alle 12 m quer zur Achse gemessen, Baumreihen der Karte als Gegenprobe: "
# Letztes Feld, darf fehlen: "ganz" Breite bis an die Wegenden, "schalter" siehe road_fix.gd, "reihen" im Luftbild gezählte geparkte Autos
# [Abstand der Wagenmitte von der alten Achse, Winkel zur Straße in Grad (0 = längs), Stellen längs der Wege in m]. Links der Achse zeigen sie
# gegen die Wegrichtung. Welche Autos dort stehen, ist angenommen, gezählt ist nur ihr Platz.
# Mit "neu" ersetzen sie die Autos der Kartendaten auf dem ganzen Weg, mit "baeume" bleiben Bäume zwischen den Parkständen stehen.
# Eine Liste von Wegen hängt in dieser Reihenfolge aneinander.
F26 = "Städtisches Luftbild vom März 2026 (20 cm), Bord alle 12 m quer zur Achse gemessen: "
ENG = "MAP44_BREITEN"                 # enge Fahrgassen in Löbtau, bis der Verkehr Begegnungen dort löst
# Kachel, Weg, linke Kante, rechte Kante, pl, pr, Abstand von/bis zu den Wegenden, Auslauf, Beleg. Auslauf mindestens 10 m mal Wurzel aus dem Versatz, sonst bremst der Verkehr auf gerader Strecke
W = [
 ("410_5656", 1165773249, -1.8, 6.8, 0.0, 5.0, (8, 0), (16, 14), A + "die Fahrbahn lief dicht an der Hauswand"),
 ("410_5656", 1165662183, -4.2, 4.2, 0.0, 2.0, (0, 0), (0, 0), L + "12 m waren der Abstand von Haus zu Grünfläche"),
 ("410_5654", 1165662183, -4.2, 4.2, 0.0, 2.0, (0, 0), (0, 0), "Fortsetzung aus 410_5656, damit die Breite an der Kachelgrenze gleich bleibt"),
 ("410_5656", 312932619, -1.75, 3.75, 0.0, 0.0, (12, 13), (12, 12), L + "die Fahrbahn lag 1 m unter den Markisen des Hauses"),
 ("410_5656", 25398721, -3.8, 7.5, 0.0, 5.0, (14, 14), (14, 14), L + "Querparker stehen bis 7,5 m rechts der Achse"),
 ("410_5656", 25398719, -6.0, 4.0, 5.0, 0.0, (10, 10), (10, 10), L + "Querparker bis 6 m links, Bord 4 m rechts der Achse"),
 ("410_5656", 391946832, -6.0, 7.5, 0.0, 5.0, (9, 9), (9, 9), L + "Querparker stehen bis 7,5 m rechts der Achse"),
 ("412_5656", 4539662, -5.7, 8.0, 0.0, 5.0, (11, 11), (11, 11), L + "Querparker stehen bis 8 m rechts der Achse"),
 ("412_5656", 8921195, -2.0, 7.0, 0.0, 4.6, (16, 16), (16, 16), A + "Schrägparker bis 7 m rechts der Achse"),
 ("412_5656", 9097446, -2.0, 6.7, 0.0, 4.6, (16, 16), (16, 16), A + "Schrägparker bis 6,7 m rechts der Achse"),
 ("412_5654", 383307825, -5.7, 7.1, 2.0, 4.6, (9, 9), (9, 9), L + "links Längsparker bis 5,7 m, rechts Schrägparker bis 7,1 m"),
 ("408_5654", [4259434, 124859631], -5.0, 2.6, 2.0, 2.0, (11, 11), (11, 11), F26 + "Bord 5,0 m links und 2,6 m rechts, beidseitig Längsparker. Der Abschnitt südlich der Hermsdorfer Straße ist darin fertig ausgebaut", {"ganz": 1}),
 ("408_5654", [163406903, 852025130, 8348044], -3.6, 3.9, 2.0, 2.0, (6, 6), (6, 6), F26 + "Bord 3,4 bis 3,8 m links und 3,3 bis 4,0 m rechts, im Mittel 7,5 m", {"ganz": 1}),
 ("408_5654", 28942496, -8.3, 8.7, 5.0, 4.5, (43, 25), (0, 0), B + "Querparker in Buchten, links von 3,3 bis 8,3 m, rechts von 4,2 bis 8,7 m neben der Achse", {"neu": 1, "baeume": 1,
  "reihen": [(-5.8, 90, [46.5, 54.8, 63.8, 67.4, 70.6, 73.8, 79, 82.4, 85.3, 88.3, 97]), (6.4, 90, [44.8, 58.5, 69.5, 75.5, 80.5, 86.5])]}),
 ("408_5654", 89549832, -4.9, 5.7, 1.9, 1.9, (18, 13), (9, 9), B + "Längsparker in Buchten auf beiden Seiten, links bis 4,9 m, rechts bis 5,7 m", {"neu": 1,
  "reihen": [(-3.95, 0, [24.5, 38.5, 49, 68.5, 73.9, 79.3, 91.2, 100.5, 136, 142, 149.7]), (4.75, 0, [61, 68, 78.8, 86, 93.5, 103, 108.6, 114.7, 130.5, 136, 141.5, 147, 153.5])]}),
 ("408_5654", 130639192, -5.0, 5.7, 1.9, 1.9, (14, 18), (9, 9), B + "Längsparker in Buchten auf beiden Seiten, links bis 5,0 m, rechts bis 5,7 m", {"neu": 1,
  "reihen": [(-4.05, 0, [19, 25, 39.5, 51.5, 58.7, 69, 79, 86.5, 98, 107.3, 117, 127.5, 136, 144.8]),
             (4.75, 0, [18.5, 24.5, 34, 41.5, 47, 61.6, 68.7, 80.3, 87, 94.9, 107.2, 114.8, 121, 130.3, 135.8, 141.2, 146.6, 156.8])]}),
 ("408_5654", 28942494, -4.7, 6.0, 2.1, 2.1, (33, 26), (9, 9), B + "Längsparker in Buchten auf beiden Seiten, links bis 4,7 m, rechts bis 6,0 m", {"neu": 1,
  "reihen": [(-3.65, 0, [36.2, 49.8, 60.7, 72.5, 83.5, 94.8, 108.5, 115, 121, 137, 156, 215.8, 222, 232.8, 238.3, 251.5, 257, 270.5, 276.4, 282.3, 288.5, 294.5, 300.6, 315.2, 326, 332]),
             (4.95, 0, [45.6, 51, 62.5, 68, 87, 106, 115.2, 128.8, 148, 154.3, 209, 220.2, 226.2, 233.2, 247.5, 254, 264.7, 272.5, 282, 299, 305, 316, 322.3, 331.5])]}),
 ("408_5654", 218457994, -2.7, 7.4, 2.0, 2.0, (16, 16), (16, 16), B + "Bord 2,7 m links und 7,4 m rechts, beidseitig Längsparker, dazwischen ein Asphaltband von 4 m", {"ganz": 1}),
 ("408_5654", [68925609, 31509462, 758080531], -5.7, 5.7, 0.0, 0.0, (0, 0), (0, 0), "Luftbild der Landesvermessung (20 cm, 2024): Bord 5,9 m links der Achse, rechts bei 5,4 m die Strichlinie vor der Parkbucht, "
  "beides auf der ganzen Länge. Mit 8,5 m fuhren die Autos auf dem Gleis", {"ganz": 1, "neu": 1, "reihen": [(6.4, 0, [17, 28, 35, 42.5, 48.5, 54.5, 99.8, 106.3, 121.5, 127]), (-7.2, 0, [120.3])]}),
 ("408_5654", 24765193, -2.3, 6.7, 0.0, 4.6, (15, 15), (15, 15), A + "Schrägparker bis 6,7 m rechts der Achse"),
 ("408_5654", 24765188, -2.3, 6.7, 0.0, 4.6, (15, 15), (15, 15), A + "Schrägparker bis 6,7 m rechts der Achse"),
 ("414_5654", 23837880, -7.5, 2.8, 4.7, 0.0, (16, 16), (16, 16), L + "Querparker bis 7,5 m links, Bord 2,8 m rechts der Achse"),
 ("414_5656", 24260867, -3.8, 8.0, 0.0, 4.7, (15, 15), (15, 15), L + "Querparker stehen bis 8 m rechts der Achse"),
 ("414_5656", 27058049, -7.6, 4.2, 5.0, 2.0, (13, 13), (13, 13), L + "links Querparker bis 7,6 m, rechts Längsparker bis 4,2 m"),
]
# Wohnstraßen in Löbtau. build_city.py hatte jede Straße mit Parkstreifen auf 9 m verbreitert, damit 5 m Gasse bleiben. In Wirklichkeit
# parken dort auf beiden Seiten Autos und zwischen ihnen bleiben 3 bis 4 m. Weg, linker und rechter Bord neben der Achse
WOHN = [(4189667, -3.6, 3.9), (1266911469, -4.2, 3.3), (4196815, -3.5, 3.8), (4259433, -3.9, 3.8), (1231446092, -3.8, 3.6), (1266912097, -3.7, 3.8),
        (1266912099, -3.8, 3.8), (220174824, -3.6, 3.8), (1081676133, -4.0, 3.5), (4189664, -3.2, 4.2), (105018140, -3.8, 3.6), (4189647, -4.6, 2.9),
        (31509353, -4.0, 3.5), (112188693, -3.4, 4.1), (208114192, -4.1, 3.8), (1187559814, -4.0, 3.9), (4919877, -3.9, 3.6), (21807537, -3.7, 3.0),
        (218037750, -3.7, 3.2), (28942054, -4.2, 3.0), (207546094, -3.8, 4.3), (1086217493, -3.6, 4.4), (1163677548, -3.8, 4.3)]
for w, li, re in WOHN:
    m = max(6, math.ceil(10 * math.sqrt(abs(li + re) / 2)))
    W.append(("408_5654", w, li, re, 2.0, 2.0, (m, m), (m, m), B + "Bord %s m links und %s m rechts, beidseitig Längsparker" % tuple(("%.1f" % abs(v)).replace(".", ",") for v in (li, re)),
              {"ganz": 1, "schalter": ENG}))
# Burgkstraße und westliche Grumbacher Straße nach dem Aufmaß für den Straßenraum (tools/loebtau/nord/burgk.py). Geparkte Autos setzt loebtau_burgk.gd.
# "rand": Die Allee läuft gerade über die Kachelgrenze bei z = 200, beide Einträge tragen dort denselben Versatz
G = "Städtisches Luftbild vom März 2026 und Luftbild der Landesvermessung (2024): Bordkanten 4,05 m nördlich und 3,7 m südlich der Geraden zwischen beiden Kreuzungen. Die Kartenachse schwankt dazwischen um 1 m. Eigene Gegenprobe im städtischen Luftbild: 7,3 bis 8,3 m breit"
BURGK = [
 ("408_5654", {"id": [61321482, 61321484], "von": [-2339.6, 200.71], "bis": [-2284.39, 442.07], "versatz": -0.5, "auslauf": [6, 6], "rand": True, "breite": 10.4, "pl": 2.2, "pr": 4.3,
  "grund": "Luftbild der Landesvermessung (20 cm, 2024): Bordkanten 5,7 m östlich und 4,7 m westlich der Achse, West Längsparker, Ost Schrägparker"}),
 ("408_5656", {"id": 61321482, "von": [-2339.91, 199.34], "bis": [-2356.53, 126.72], "versatz": 0.5, "auslauf": [6, 6], "rand": True, "breite": 10.4, "pl": 2.2, "pr": 4.3,
  "grund": "Luftbild der Landesvermessung (20 cm, 2024): wie Kachel 408_5654"}),
 ("408_5654", {"id": 23324295, "von": [-2587.77, 394.59], "bis": [-2563.68, 389.1], "versatz": 0.65, "auslauf": [22, 60], "grund": G}),
 ("408_5654", {"id": 23324295, "von": [-2614.15, 401.66], "bis": [-2434.19, 358.8], "versatz": 0.0, "auslauf": [0, 0], "breite": 7.7, "pl": 2.0, "pr": 2.0, "grund": G + ". Beiderseits Längsparker"}),
]
# Versetzte Brückendecks, gemessen am Deck: Kachel und fertiger Eintrag
DECKS = [
 ("416_5654", {"id": 818083307, "von": [6863.52, 749.49], "bis": [6869.82, 753.74], "versatz": 1.5, "auslauf": [8, 18],
  "grund": "Luftbild 0,2 m: sichtbare Nordostkante der Brücke 0,5 m neben der Deckkante, 1,0 m innerhalb des Fahrbahnrands der Karte. Kurzer Auslauf, weil die Achse 7 m davor wieder stimmt und dort eine Mauer am Rand steht"}),
 ("406_5656", {"id": 8415164, "von": [-4332.63, -1020.17], "bis": [-4349.72, -1013.01], "versatz": -1.1, "auslauf": [18, 18],
  "grund": "Luftbild 0,2 m: Süd- und Nordkante der Brücke passen auf 0,3 bis 0,5 m zum Deck, die Fahrbahn der Karte ragt nach Norden über. Zum Teil von Bäumen verdeckt"}),
]
DECKS.append(("408_5654", {"id": 236355942, "von": [-1467.11, 1080.48], "bis": [-1451.0, 1090.32], "versatz": 2.7, "auslauf": [8, 12],
  "grund": "Der Betriebsweg lief unter der Nossener Brücke durch zwei Stützen. Form und Aufreihung der Stützen nach Foto, ihre Lage quer zur Brücke ist verteilt, der Weg in der Karte dort nur grob"}))
# Schmale Brücken über Bäche: Die Karte gibt dem Weg auf der Brücke pauschal 6 m, die Wege davor und dahinter sind meist schmaler. Die Fahrbahn ragte über
# das Deck, dort fielen Räder in den Bach. Nur Stellen, an denen das Luftbild die Breite zeigt
SCHMAL = "Luftbild der Landesvermessung (20 cm): "
DECKS += [
 ("416_5664", {"id": 485534622, "von": [5283.11, -9703.58], "bis": [5282.82, -9701.6], "versatz": -0.75, "auslauf": [12, 12], "breite": 3.9,
  "grund": SCHMAL + "Fahrbahn 3,5 bis 4 m breit, Mitte 0,3 bis 0,8 m östlich der Achse, Ränder unscharf. Die Wege davor und dahinter haben in der Karte 4,95 und 3,5 m"}),
 ("424_5654", {"id": 526557555, "von": [14402.08, 1414.89], "bis": [14405.67, 1412.17], "versatz": -0.2, "auslauf": [4, 4], "breite": 4.8,
  "grund": SCHMAL + "4,8 m zwischen den beiden Kanten der Brücke, Mitte 0,2 m links der Achse"}),
 ("416_5648", {"id": 10300514, "von": [5519.13, 6470.24], "bis": [5518.41, 6459.77], "versatz": 0.15, "auslauf": [6, 6], "breite": 3.2,
  "grund": SCHMAL + "Bohlenbrücke 4,2 m breit samt Rand, dazwischen 3,2 bis 3,5 m Fahrbahn, Mitte auf 0,2 m an der Achse. 15 cm Versatz, damit beide Ränder auf dem Deck liegen"}),
 ("420_5652", {"id": 31969540, "von": [9400.48, 3403.01], "bis": [9400.76, 3410.5], "versatz": 0.15, "auslauf": [6, 6], "breite": 4.2,
  "grund": SCHMAL + "4,0 m zwischen den Rändern der Brücke, Mitte auf 0,2 m an der Achse. 15 cm Versatz, damit beide Ränder auf dem Deck liegen. Die Wege davor und dahinter haben in der Karte 4,95 und 5,05 m"}),
 ("420_5652", {"id": 26981530, "von": [9324.95, 3501.24], "bis": [9330.14, 3505.02], "versatz": 0.0, "auslauf": [0, 0], "breite": 4.7,
  "grund": SCHMAL + "Südwestrand am Geländer erkennbar, Nordostrand unter Bäumen, Breite 4,2 bis 4,7 m"}),
]
# Wege, die nicht auf dem Boden liegen: Kacheln und Wegnummern. In der Karte tragen sie eine Ebene, aber keine Brücke, darum lagen sie im Spiel
# auf dem Gelände unter dem Haus. Einkaufszentrum Peschelstraße: Fahrgassen des Parkdecks, drei Wendelrampen und drei Stummel, die ohne sie im Leeren enden
WEG = [
 (["408_5660", "408_5658"], [207467304, 207467306, 207467307, 207467314, 207467319, 207467321, 207467322, 207467324, 207882596, 207882597, 207882599,
  207882600, 207882601, 207882602, 207882603, 207882604, 207882605, 207467312, 207467316, 207882606, 207467320, 207882598, 207467315]),
 # IKEA: zwei Fahrgassen des Parkdecks liegen ganz im Hausumriss, zwei laufen davor an der Wand entlang und führten ohne sie nirgendwohin
 (["408_5660"], [34106775, 30115886, 30115904, 135167026]),
 # Fahrgassen und Rampen in Parkdecks und Tiefgaragen: Sie liegen im Hausumriss, das Spiel zöge sie als Straße durchs Erdgeschoss
 (["404_5654"], [145032588, 1304126723, 1304126724, 1304126725, 1304126726]),
 (["404_5656"], [368126010, 368126006]),
 (["406_5650"], [19851601, 242978399, 494211231]),
 (["406_5654"], [60705244, 60705242, 295491109, 60705245, 1567316102, 80617124, 75725452, 1567316101, 147566426, 146953884, 146953867, 146953871]),
 (["408_5654"], [1087556318, 346415330, 346415322, 100319581]),
 (["416_5650"], [108139447]),
 # Im Flug vom März 2026 geprüft: Parkdecks am Nickerner Platz und neben der Dohnaer Straße samt Rampe auf dem Dach, Lieferhof unter
 # der Schulgasse (oben liegt dort keine Straße), Stichweg in ein Klinikgebäude der Johannstadt
 (["414_5648"], [28805683]), (["414_5650"], [204002151]), (["414_5652"], [204002151, 34106350]), (["410_5654"], [1455259111]), (["414_5656"], [955654813]),
 # Fabrikstraße: ohne Luftbild, nach der Karte Ebene 1 und zu drei Vierteln im Hausumriss
 (["402_5662"], [445445902]),
]
# Stiche, die nur noch vor einem entfallenen Weg enden: Weg und Knoten der Kante, die für den Verkehr zu ist. Die Fahrbahn bleibt sichtbar
ZU = {
 "404_5654": [[145032562, -6926.53, 1047.9], [145032569, -6927.87, 1035.66], [145032577, -6931.14, 1002.0], [145032579, -6929.6, 1017.58]],
 "406_5650": [[19851598, -4653.27, 5010.8]],
 "410_5654": [[283133456, 622.43, 296.72]],
 "412_5652": [[1139498846, 3000.0, 4156.84]],
 "414_5648": [[1044439384, 4547.06, 6839.82]],
 "414_5652": [[1139498846, 3009.33, 4161.69]],
 "414_5656": [[955654815, 3393.17, -751.53]],
 "406_5654": [[146953883, -4324.99, 496.43]],
 "408_5654": [[171244144, -1887.57, 793.65], [1087556317, -1931.3, 792.4], [1087556316, -1885.0, 806.9]],
 "408_5658": [[207467308, -2212.82, -3793.6], [207467317, -2200.6, -3795.7], [400351718, -2243.9, -3768.8]],
 "408_5660": [[30099491, -2288.36, -4035.18], [207467310, -2262.66, -4004.28], [207467310, -2263.0, -4010.4], [207467311, -2263.3, -4014.1], [208248512, -2239.39, -3999.32]],
}
# Geparkte Autos der Kartendaten, die in der Fahrgasse stehen: Mitte des Wagens
FREI = {
 "408_5654": [[-2719.44, 430.27]],                 # Conertplatz, im Knick der Parkreihe quer zur Gasse
}
def punkt(p, s, st=1):
    for a, b in zip(p, p[1:]):
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        if s <= l: return [round(a[0] + (b[0] - a[0]) * s / l, st), round(a[1] + (b[1] - a[1]) * s / l, st)]
        s -= l
    return [round(p[-1][0], st), round(p[-1][1], st)]
ziel = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../godot/assets/strasse/korrektur"); os.makedirs(ziel, exist_ok=True); aus = {}
def wagen(p, reihen):
    """Geparkte Autos als [x, z, Drehung, Kennzahl] wie in city.json (Vorderseite -Z)"""
    res = []
    for quer, winkel, stellen in reihen:
        for s in stellen:
            a, b = punkt(p, s - 1, 3), punkt(p, s + 1, 3)
            l = math.hypot(b[0] - a[0], b[1] - a[1]); tx, tz = (b[0] - a[0]) / l, (b[1] - a[1]) / l
            x, z = (a[0] + b[0]) / 2 - tz * quer, (a[1] + b[1]) / 2 + tx * quer
            v = -1 if quer < 0 else 1; c, q = math.cos(math.radians(winkel)) * v, math.sin(math.radians(winkel)) * v
            fx, fz = tx * c - tz * q, tz * c + tx * q
            res.append([round(x, 2), round(z, 2), round(math.atan2(-fx, -fz), 3), int(abs(math.sin(x * 12.9898 + z * 78.233) * 43758.5453) % 1 * 1000)])
    return res
staemme = {}
for k, w, li, re, pl, pr, ab, lauf, grund, *mehr in W:
    stadt = json.load(open(D + k + "/city.json")); alle = stadt["roads"]; staemme[k] = stadt["trees"]; mehr = mehr[0] if mehr else {}
    r = [r for r in alle if r["id"] == w]
    if isinstance(w, list):
        r = [max((q for q in alle if q["id"] == i), key=lambda q: len(q["pts"])) for i in w]
        for a, b in zip(r, r[1:]):
            if math.dist(a["pts"][-1][:2], b["pts"][0][:2]) > 0.05: sys.exit("%s %s: Wege hängen nicht aneinander" % (k, w))
        r = [dict(r[0], pts=r[0]["pts"] + [q for a in r[1:] for q in a["pts"][1:]], width=-1 if len({q["width"] for q in r}) > 1 else r[0]["width"],
                  pl=-1 if len({q["pl"] for q in r}) > 1 else r[0]["pl"], pr=-1 if len({q["pr"] for q in r}) > 1 else r[0]["pr"])]
    if len(r) != 1: print("ACHTUNG", k, w, len(r), "Teile:", [round(sum(math.hypot(a[0]-b[0], a[1]-b[1]) for a, b in zip(q["pts"], q["pts"][1:]))) for q in r])
    if not r: continue
    r = max(r, key=lambda q: len(q["pts"])); p = r["pts"]; n = sum(math.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(p, p[1:]))
    e = {"id": w, "von": punkt(p, ab[0]), "bis": punkt(p, n - ab[1]), "versatz": round((li + re) / 2, 2), "auslauf": list(lauf)}
    if abs(re - li - r["width"]) > 0.05: e["breite"] = round(re - li, 2)
    if abs(pl - r["pl"]) > 0.05: e["pl"] = pl
    if abs(pr - r["pr"]) > 0.05: e["pr"] = pr
    if "ganz" in mehr: e["breite_ganz"] = True
    if "schalter" in mehr: e["schalter"] = mehr["schalter"]
    if "neu" in mehr: e["wagen_neu"] = True
    if "baeume" in mehr: e["baeume_bleiben"] = True
    if "reihen" in mehr:
        e["wagen"] = wagen(p, mehr["reihen"])
        for a in e["wagen"]:
            nah = [t for t in staemme[k] if math.dist(a[:2], t[:2]) < 1.3] if "baeume" in mehr else []
            if nah: print("   Auto %s steht am Baum %s" % (a[:2], nah[0][:2]))
    e["grund"] = grund; aus.setdefault(k, []).append(e)
    print(k, w, r["name"], "%.0f m, Breite %.2f -> %.2f, Versatz %.2f" % (n, r["width"], re - li, e["versatz"]))
for k, e in DECKS + BURGK: aus.setdefault(k, []).append(e)
weg = {}
for kk, ids in WEG:
    for k in kk: weg.setdefault(k, []).extend(ids); aus.setdefault(k, [])
for k in [*ZU, *FREI]: aus.setdefault(k, [])
for k, v in aus.items():
    liste = "[\n" + ",\n".join(json.dumps(e, ensure_ascii=False) for e in v) + "\n]" if v else "[]"
    open(ziel + "/" + k + ".json", "w").write('{"v": 1, "wege": ' + liste + (', "entfallen": ' + json.dumps(weg[k]) if k in weg else "") + (', "gesperrt": ' + json.dumps(ZU[k]) if k in ZU else "")
                                             + (', "wagen_weg": ' + json.dumps(FREI[k]) if k in FREI else "") + "}\n")
