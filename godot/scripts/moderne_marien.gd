extends RefCounted
## Marienstraße 5 bis 15 mit den Rückseiten an der Wallstraße: Liste, Werkstoffe und Kartenanpassung für moderne.gd. Aufbau der Tabellen wie in moderne_altmarkt.gd.

const GID := "DESNATP1cN0000nq"                         # fehlt in der Karte, die Hausergänzung setzt dort einen Kasten hin
const GRUPPE := "Marienstrasse"
const NORD_GID := "DESNATP1gB0001In"                    # Marienstraße 5, 7 und 9 mit den Läden an der Wallstraße
const NORD_GRUPPE := "Marienstrasse5"
const WARM := Vector3(1.0, 0.88, 0.70)
const FERN := {}

const BAUTEN := [
	# Jede Zeile ist 82 m lang und die Sichtweite zählt ab ihrer Mitte, deshalb längere Nahstufen
	{"file": "ma_west.glb", "x": 204.2737, "y": 0.0, "z": 168.8610, "yaw": 0.0, "name": "Marienstrasse11", "gruppe": GRUPPE, "gids": [GID], "gegen": [Vector4(16.0, 70.0, 12.0, 20.0), Vector4(25.4, 20.0, 22.5, 22.0)], "fern": FERN, "stufen": Vector2(95.0, 250.0)},
	{"file": "ma_ost.glb", "x": 232.1322, "y": 0.0, "z": 162.8483, "yaw": 0.0, "name": "Wallstrasse10", "gruppe": GRUPPE, "gids": [], "gegen": [Vector4(16.0, 20.0, 12.0, 22.0), Vector4(25.4, 22.0, 22.5, 20.0)], "fern": FERN, "stufen": Vector2(95.0, 250.0)},
	{"file": "nb_west.glb", "x": 186.9114, "y": 0.0, "z": 83.7451, "yaw": 0.0, "name": "Marienstrasse7", "gruppe": NORD_GRUPPE, "gids": [NORD_GID], "gegen": [Vector4(14.0, 70.0, 16.0, 20.0), Vector4(25.4, 20.0, 22.5, 22.0)], "fern": FERN, "stufen": Vector2(95.0, 250.0)},
	{"file": "nb_nord.glb", "x": 200.1075, "y": 0.0, "z": 80.8970, "yaw": 0.0, "name": "Marienstrasse5", "gruppe": NORD_GRUPPE, "gids": [], "gegen": [Vector4(20.0, 70.0, 16.0, 20.0), Vector4(22.5, 20.0, 22.5, 22.0)], "fern": FERN, "stufen": Vector2(95.0, 250.0)},
	{"file": "nb_ost.glb", "x": 217.2136, "y": 0.0, "z": 77.2051, "yaw": 0.0, "name": "Wallstrasse2", "gruppe": NORD_GRUPPE, "gids": [], "gegen": [Vector4(14.0, 20.0, 16.0, 18.0), Vector4(25.4, 22.0, 22.5, 21.0)], "fern": FERN, "stufen": Vector2(95.0, 250.0)},
]

const FLAECHEN := {}

# [Farbe linear, Rauheit, Metall, {deckt: Durchsicht}]
const EINFACH := {
	"QBruestung": [Color(0.420, 0.500, 0.500), -1.0, 0.0, {"deckt": 0.20}],
	"QStahl": [Color(0.420, 0.430, 0.435), 0.35, 0.7],
	"QStahlD": [Color(0.030, 0.031, 0.033), 0.45, 0.4],
	"QFolie": [Color(0.022, 0.025, 0.028), 0.35, 0.0],
	"QLoch": [Color(0.040, 0.036, 0.033), 0.90, 0.0],
	"QFuge": [Color(0.050, 0.038, 0.015), 0.80, 0.2],
	"QZahl": [Color(0.760, 0.640, 0.300), 0.40, 0.3],
	"QSchild": [Color(0.720, 0.480, 0.020), 0.40, 0.0],
	"QSchildD": [Color(0.014, 0.018, 0.045), 0.45, 0.0],
	"QRinde": [Color(0.125, 0.095, 0.066), 0.90, 0.0],
	"QLampe": [Color(0.740, 0.735, 0.700), 0.30, 0.0],
}
const INNEN := {}

# Putz, Bleche und Beläge (moderne_halle.gdshader): [Farbe linear, Rauheit, Metall, Wetterspuren, Muster, weitere Werte]
const HALLE := {
	"QPutz": [Color(0.345, 0.318, 0.288), 0.90, 0.0, 0.16, 0, {}],
	"QWeissputz": [Color(0.700, 0.690, 0.660), 0.88, 0.0, 0.18, 0, {}],
	"QTextil": [Color(0.400, 0.350, 0.060), 0.80, 0.0, 0.06, 0, {}],
	# goldfarben beschichtetes Lochblech: Tafeln 98 cm breit, Niete alle 28,5 cm
	"QGold": [Color(0.600, 0.462, 0.190), 0.44, 0.35, 0.10, 9, {"platte": Vector2(0.98, 0.285), "fuge": 0.005, "wechsel": 0.035, "offen": 0.30}],
	"QWeiss": [Color(0.560, 0.565, 0.560), 0.50, 0.15, 0.14, 9, {"platte": Vector2(0.98, 0.285), "fuge": 0.005, "wechsel": 0.02, "offen": 0.30}],
	"QGoldTafel": [Color(0.620, 0.478, 0.196), 0.38, 0.40, 0.08, 0, {}],
	"QGoldKante": [Color(0.650, 0.505, 0.215), 0.38, 0.40, 0.05, 0, {}],
	"QRahmen": [Color(0.160, 0.145, 0.130), 0.45, 0.3, 0.05, 0, {}],
	"QRahmenW": [Color(0.170, 0.168, 0.164), 0.45, 0.3, 0.05, 0, {}],
	"QBlech": [Color(0.090, 0.084, 0.078), 0.45, 0.4, 0.20, 0, {}],
	"QKappe": [Color(0.640, 0.625, 0.550), 0.50, 0.2, 0.25, 0, {}],
	"QTuer": [Color(0.180, 0.163, 0.146), 0.50, 0.2, 0.12, 0, {}],
	"QTor": [Color(0.225, 0.215, 0.205), 0.45, 0.3, 0.20, 0, {}],
	"QBeton": [Color(0.360, 0.350, 0.330), 0.85, 0.0, 0.35, 0, {}],
	"QBetonD": [Color(0.290, 0.285, 0.275), 0.85, 0.0, 0.25, 0, {}],
	"QRost": [Color(0.260, 0.268, 0.272), 0.50, 0.6, 0.30, 1, {"platte": Vector2(0.033, 0.033), "fuge": 0.024, "wechsel": 0.0, "versatz": 0.0}],
	"QGranit": [Color(0.300, 0.295, 0.285), 0.70, 0.0, 0.35, 1, {"platte": Vector2(0.95, 0.60), "fuge": 0.004, "wechsel": 0.05}],
	"QPlatten": [Color(0.270, 0.262, 0.245), 0.85, 0.0, 0.40, 1, {"platte": Vector2(0.60, 0.40), "fuge": 0.005, "wechsel": 0.10}],
	"QTerrasse": [Color(0.360, 0.335, 0.290), 0.85, 0.0, 0.35, 1, {"platte": Vector2(0.50, 0.50), "fuge": 0.005, "wechsel": 0.06, "versatz": 0.0}],
	"QRasen": [Color(0.072, 0.120, 0.034), 0.95, 0.0, 0.90, 0, {}],
	"QSand": [Color(0.560, 0.440, 0.270), 0.95, 0.0, 0.30, 0, {}],
	"QGummi": [Color(0.480, 0.115, 0.040), 0.90, 0.0, 0.25, 0, {}],
	"QErde": [Color(0.075, 0.050, 0.032), 0.95, 0.0, 0.70, 0, {}],
}

# [Farbe linear, Lichtfarbe, Leuchtdichte am Tag, bei Nacht]
const LEUCHTEN := {
	"QLeuchte": [Color(0.80, 0.78, 0.71), Color(1.0, 0.86, 0.66), 0.0, 7.0],
	"QSchrift": [Color(0.78, 0.78, 0.77), Color(1.0, 0.97, 0.92), 0.0, 2.2],
}
const KLAR := {}
const DURCHSICHTIG := ["QBruestung"]

# Hausecken in Spielkoordinaten (Kataster), von Nordwest im Uhrzeigersinn
const UMRISS: Array[Vector2] = [Vector2(190.21, 129.85), Vector2(234.18, 120.36), Vector2(251.52, 200.69), Vector2(207.58, 210.17)]
# Das Laserbild ist unter dem Haus nur ergänzt. Vor den Eingängen liegt das Pflaster auf Schwellenhöhe, sonst stünde man vor einer Stufe oder das
# Gelände käme durch die Platten; [Umriss, Höhe, Auslauf]
const BOEDEN := [
	[[Vector2(188.75, 129.96), Vector2(203.59, 198.57), Vector2(205.01, 198.27), Vector2(190.17, 129.65)], -0.47, 3.0],
	[[Vector2(232.59, 120.50), Vector2(234.25, 120.14), Vector2(251.69, 200.78), Vector2(250.03, 201.13)], -0.34, 3.5],
	[[Vector2(234.76, 202.90), Vector2(249.71, 199.67), Vector2(250.03, 201.13), Vector2(235.07, 204.36)], -0.34, 3.5],
	[[Vector2(220.95, 205.98), Vector2(234.78, 202.99), Vector2(235.07, 204.36), Vector2(221.24, 207.35)], -0.40, 3.0],
]
const UMRISS_NORD: Array[Vector2] = [Vector2(173.87, 54.13), Vector2(217.84, 44.64), Vector2(231.23, 106.67), Vector2(187.26, 116.16)]
# Ringsum steigt das Laserbild unter den Kragtürmen bis 15 cm über den Ladenboden
const BOEDEN_NORD := [
	[[Vector2(172.36, 54.25), Vector2(175.49, 53.58), Vector2(188.96, 116.00), Vector2(185.83, 116.67)], -0.47, 3.0],
	[[Vector2(182.55, 50.72), Vector2(217.72, 43.13), Vector2(218.39, 46.26), Vector2(183.22, 53.85)], -0.44, 3.0],
	[[Vector2(216.13, 44.80), Vector2(219.26, 44.13), Vector2(232.73, 106.55), Vector2(229.61, 107.23)], -0.44, 3.0],
	[[Vector2(201.86, 111.27), Vector2(231.06, 104.97), Vector2(231.74, 108.10), Vector2(202.53, 114.40)], -0.44, 3.0],
]
const ORTE := [
	# Die Fahrradbügel der Karte stehen bis 3 m vor der Westfront, das Modell bringt die gezählten Bügel mit
	{"gid": GID, "gids": [GID], "umriss": UMRISS, "boeden": BOEDEN, "ohne": ["bicycle_parking"], "ohne_rand": 3.4},
	{"gid": NORD_GID, "gids": [NORD_GID], "umriss": UMRISS_NORD, "boeden": BOEDEN_NORD, "ohne": ["bicycle_parking"], "ohne_rand": 3.4},
]
