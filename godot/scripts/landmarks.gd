class_name Landmarks
extends Node3D
## Handmodellierte Wahrzeichen an ihren echten Positionen (aus dem Luftbild bestimmt).

const DIR := "res://assets/models/landmarks/"
# Licht der Strahler im Zwinger: goldgelb wie auf neueren Nachtfotos, weniger orange als an den übrigen Bauwerken
const ABEND_ZWINGER := Color(1.0, 0.79, 0.53)

# file, x, z, yaw (Grad, Drehung um Y; Front = -Z), footprint w (x), d (z) nach der Drehung
# hell: Abschlag vom Alter des Steins (gereinigte Bauten heller als berußte), abend: eigene Farbe der Anstrahlung
const LIST := [
	# modell 2: maßstäblich nach LoD2-Grundriss und Aufmaßen gebaut (tools/blender/landmarks/), mit Figuren, eigener
	# Kollision und gebackener Anstrahlung. y = Pflasterhöhe am Bauwerk; remove_gid blendet das LoD2-Gebäude aus.
	{"file": "frauenkirche.glb", "modell": 2, "x": 797.6, "z": -155.7, "yaw": -15.4, "y": 1.1, "w": 0.0, "d": 0.0,
		"name": "Frauenkirche", "remove_gid": ["DESNATPU1000DFTR"]},
	{"file": "hofkirche.glb", "modell": 2, "x": 503.8, "z": -332.6, "yaw": -65.3, "y": -0.4, "w": 0.0, "d": 0.0,
		"name": "Hofkirche", "remove_gid": ["DESNATPU1000DTN0"]},
	{"file": "semperoper.glb", "modell": 2, "hell": 0.24, "x": 359.89, "z": -437.81, "yaw": -148.5, "y": -0.9, "w": 0.0, "d": 0.0,
		"name": "Semperoper", "remove_gid": ["DESNATPU1000CMT2"]},
	{"file": "semperoper_haus.glb", "modell": 2, "hell": 0.24, "x": 359.89, "z": -437.81, "yaw": -148.5, "y": -0.9, "w": 0.0, "d": 0.0, "name": "Semperoper Haus"},
	# Pantherquadriga, Tambour, Sphingen und Kartusche der Exedra: eigene Netze statt Figurenbibliothek, weil man sie immer aus der Ferne sieht
	{"file": "semper_exedra.glb", "modell": 2, "hell": 0.24, "x": 359.89, "z": -437.81, "yaw": -148.5, "y": -0.9, "w": 0.0, "d": 0.0, "name": "Semperoper Exedra"},
	# Residenzschloss in fünf Modellen mit gemeinsamem Ursprung. Der erste Eintrag blendet das ganze LoD2-Schloss samt Georgenbau
	# und dem Übergang zur Hofkirche aus (im OSM ein eigenes Gebäude), die Durchfahrt im Georgentor ist im Modell offen
	{"file": "schloss_west.glb", "modell": 2, "hell": 0.12, "x": 480.0, "z": -235.0, "yaw": -7.77, "y": -1.0, "w": 0.0, "d": 0.0,
		"name": "Residenzschloss West", "remove_gid": ["DESNATPU1000EjsO", "DESNATPU1000Fpnt", "osm307294168"]},
	{"file": "schloss_hof.glb", "modell": 2, "hell": 0.12, "x": 480.0, "z": -235.0, "yaw": -7.77, "y": -1.0, "w": 0.0, "d": 0.0,
		"name": "Residenzschloss Großer Hof", "hof": [-39.1, -37.2, 31.3, 5.5]},
	{"file": "schloss_ost.glb", "modell": 2, "hell": 0.12, "x": 480.0, "z": -235.0, "yaw": -7.77, "y": -1.0, "w": 0.0, "d": 0.0,
		"name": "Residenzschloss Ost"},
	{"file": "schloss_kleinhof.glb", "modell": 2, "hell": 0.12, "x": 480.0, "z": -235.0, "yaw": -7.77, "y": -1.0, "w": 0.0, "d": 0.0,
		"name": "Residenzschloss Kleiner Hof", "hof": [-8.5, 17.0, 23.5, 35.5]},
	{"file": "georgenbau.glb", "modell": 2, "hell": 0.12, "x": 480.0, "z": -235.0, "yaw": -7.77, "y": -1.0, "w": 0.0, "d": 0.0,
		"name": "Georgenbau"},
	# Der Turm ist im LoD2 Teil des Schlosses, die Teilkennungen stehen für den Fall ohne Schlossmodelle hier
	{"file": "hausmannsturm.glb", "modell": 2, "hell": 0.10, "x": 481.45, "z": -279.62, "yaw": -7.0, "y": -1.0, "w": 0.0, "d": 0.0,
		"name": "Hausmannsturm", "remove_gid": ["DESNATP1gB0001CU"],
		"remove_id": ["DESNATPU1000EjsO_18", "DESNATPU1000EjsO_27", "DESNATPU1000EjsO_36", "DESNATPU1000EjsO_49", "DESNATPU1000EjsO_54"]},
	# Gemäldegalerie zwischen Zwinger und Theaterplatz, Durchgang begehbar. Im LoD2 dieselbe Kennung wie die Nordgalerien
	# des Zwingers und ein Anbau, deshalb bei beiden Modellen nur die einzelnen Teile entfernen
	{"file": "semperbau.glb", "modell": 2, "hell": -0.30, "x": 315.19, "z": -320.99, "yaw": -58.56, "y": -0.8, "w": 0.0, "d": 0.0, "name": "Semperbau",
		"remove_id": ["DESNATPU1000GFQO", "DESNATPU1000GFQO_0", "DESNATPU1000GFQO_5", "DESNATPU1000GFQO_6", "DESNATPU1000GFQO_8",
			"DESNATPU1000GFQO_11", "DESNATPU1000GFQO_12", "DESNATPU1000GFQO_13", "DESNATPU1000GFQO_14", "DESNATPU1000GFQO_17"]},
	# Zwinger: Wallpavillon, Glockenspielpavillon und Kronentor, danach die vier Eckpavillons mit ihren Galerien
	{"file": "zwinger.glb", "modell": 2, "hell": 0.18, "abend": ABEND_ZWINGER, "x": 280.0, "z": -240.0, "yaw": -150.4, "y": -2.2, "w": 0.0, "d": 0.0, "name": "Zwinger",
		"remove_gid": ["DESNATPU1000E7Fv", "DESNATPU1000DU6s", "DESNATPU1000H4d5", "DESNATP19o0005XU", "DESNATP1BT0003Q5", "DESNATP1BT0003Q7"],
		"remove_id": ["DESNATPU1000GFQO_1", "DESNATPU1000GFQO_3", "DESNATPU1000GFQO_4", "DESNATPU1000GFQO_7", "DESNATPU1000GFQO_9",
			"DESNATPU1000GFQO_10", "DESNATPU1000GFQO_15", "DESNATPU1000GFQO_16"]},
	{"file": "zwinger_pavillons.glb", "modell": 2, "hell": 0.18, "abend": ABEND_ZWINGER, "x": 280.0, "z": -240.0, "yaw": -150.4, "y": -2.2, "w": 0.0, "d": 0.0, "name": "Wallpavillon und Glockenspielpavillon"},
	{"file": "zwinger_porzellan.glb", "modell": 2, "hell": 0.18, "abend": ABEND_ZWINGER, "x": 280.0, "z": -240.0, "yaw": -150.4, "y": -2.2, "w": 0.0, "d": 0.0, "name": "Porzellanpavillon"},
	{"file": "zwinger_salon.glb", "modell": 2, "hell": 0.18, "abend": ABEND_ZWINGER, "x": 280.0, "z": -240.0, "yaw": -150.4, "y": -2.2, "w": 0.0, "d": 0.0, "name": "Mathematisch-Physikalischer Salon"},
	{"file": "zwinger_franz.glb", "modell": 2, "hell": 0.18, "abend": ABEND_ZWINGER, "x": 280.0, "z": -240.0, "yaw": -150.4, "y": -2.2, "w": 0.0, "d": 0.0, "name": "Französischer Pavillon"},
	{"file": "zwinger_deutsch.glb", "modell": 2, "hell": 0.18, "abend": ABEND_ZWINGER, "x": 280.0, "z": -240.0, "yaw": -150.4, "y": -2.2, "w": 0.0, "d": 0.0, "name": "Deutscher Pavillon"},
	# Boden, Rasenfelder und Brunnen des Zwingerhofs, gleiche Lage wie der Zwinger
	{"file": "zwingerhof.glb", "modell": 2, "hell": 0.10, "abend": ABEND_ZWINGER, "x": 280.0, "z": -240.0, "yaw": -150.4, "y": -2.2, "w": 0.0, "d": 0.0, "name": "Zwingerhof"},
	# Mauer am Zwingergraben mit der Brücke zum Kronentor, sie fehlt in den Kartendaten
	{"file": "zwinger_graben.glb", "modell": 2, "hell": -0.24, "abend": ABEND_ZWINGER, "x": 280.0, "z": -240.0, "yaw": -150.4, "y": -2.2, "w": 0.0, "d": 0.0, "name": "Zwingergraben"},
	{"file": "nymphenbad.glb", "modell": 2, "hell": 0.14, "abend": ABEND_ZWINGER, "x": 280.0, "z": -240.0, "yaw": -150.4, "y": -2.2, "w": 0.0, "d": 0.0, "name": "Nymphenbad",
		"remove_id": ["DESNATPU1000GFQO_2"]},
	{"file": "kreuzkirche.glb", "modell": 2, "x": 625.8, "z": 200.9, "yaw": 81.57, "y": 1.1, "w": 0.0, "d": 0.0,
		"name": "Kreuzkirche", "remove_gid": ["DESNATPU1000GPQ8"]},
	# Nur der Turm: im LoD2 fünf gestapelte Teile des Rathauses
	{"file": "rathausturm.glb", "modell": 2, "x": 745.9, "z": 280.25, "yaw": 15.5, "y": 1.4, "w": 0.0, "d": 0.0, "name": "Rathausturm",
		"remove_id": ["DESNATPU1000D5Rr_5", "DESNATPU1000D5Rr_25", "DESNATPU1000D5Rr_11", "DESNATPU1000D5Rr_7", "DESNATPU1000D5Rr_27"]},
	# Yenidze: ganzer Bau mit Kuppel und Minarett-Schornstein
	{"file": "yenidze.glb", "modell": 2, "x": -226.2, "z": -965.2, "yaw": 55.7, "y": -2.5, "w": 0.0, "d": 0.0,
		"name": "Yenidze", "remove_gid": ["DESNATPU1000GSpd"]},
	# Reiterdenkmäler, vorn ist -z. Die Punkte der Kartendaten liegen 8,5 und 2,1 m daneben. Maßgeblich ist die Mitte der Sockelreste
	# im Höhenmodell, beim Goldenen Reiter zugleich die Mitte des Pollerrings. Blickrichtung nach Fotos: August reitet zur
	# Hauptstraße, Johann wendet der Oper den Rücken zu. filter_stadt nimmt die Einträge aus den Denkmälern der Kachel, sonst ständen sie doppelt
	{"file": "reiter_gold.glb", "modell": 2, "x": 790.4, "z": -841.25, "yaw": -36.36, "y": -0.88, "w": 0.0, "d": 0.0, "name": "Goldener Reiter"},
	{"file": "reiter_johann.glb", "modell": 2, "x": 400.2, "z": -373.8, "yaw": -148.56, "y": -1.29, "w": 0.0, "d": 0.0, "name": "König-Johann-Denkmal"},
	# Martin Luther auf dem Neumarkt: Lage und Drehung nach den Ecken der Bodenplatte im Luftbild, er wendet der Frauenkirche den Rücken zu
	{"file": "luther.glb", "modell": 2, "x": 756.85, "z": -112.4, "yaw": 135.0, "y": 0.78, "w": 0.0, "d": 0.0, "name": "Martin-Luther-Denkmal"},
	# Hochhaus „Pirnaisches Tor“ (Grunaer Str. 5, P 27) im Zustand 2019–22 mit dem Graffito NADDL.UND.RONNY.SIEGT!
	# (data/research/pirnaischer_platz_hochhaus.md, Modell: tools/blender/hochhaus/). LoD2 zeigt die Baustelle
	# 2023/24 (Turm unvollständig) -> ganze GID entfernen; Modell enthält Turm, Stelzen und Flachbau.
	# boxes: Kollision in Modellkoordinaten [x0, x1, y0, y1, z0, z1]
	{"file": "hochhaus_pirnaischer.glb", "x": 1148.32, "z": 138.35, "yaw": 59.6, "w": 0.0, "d": 0.0,
		"name": "Hochhaus Pirnaischer Platz", "remove_gid": ["DESNATPU1000G316"],
		"boxes": [[-26.92, 26.92, 5.45, 45.0, -8.605, 8.605], [-14.06, 26.62, 0.0, 5.8, -8.1, 8.1],
			[-14.1, 40.3, 0.0, 5.1, -42.6, -8.6],
			[-25.96, -25.5, 0.0, 5.45, -6.0, -3.6], [-25.96, -25.5, 0.0, 5.45, 3.6, 6.0],
			[-20.99, -20.53, 0.0, 5.45, -6.0, -3.6], [-20.99, -20.53, 0.0, 5.45, 3.6, 6.0],
			[-16.03, -15.57, 0.0, 5.45, -6.0, -3.6], [-16.03, -15.57, 0.0, 5.45, 3.6, 6.0]]},
	# Loschwitzer Brücke (tools/blender/blaueswunder/): Stahlüberbau; befahrbar bleibt das LoD2-Deck. Lage/Höhe/Drehung
	# aus blaues_wunder.json (Fahrbahnhöhe, nicht Boden)
	{"file": "blaues_wunder.glb", "json": "blaues_wunder.json", "x": 0.0, "z": 0.0, "yaw": 0.0, "w": 0.0, "d": 0.0,
		"name": "Blaues Wunder", "no_collision": true, "trimesh_kind": "bridge"},
]

# Echte Wandbilder als Fototextur vor der LoD2-Wand: Bild von links nach rechts = a -> b (vom Betrachter aus gesehen),
# h = dargestellte Wandhöhe. Der Fürstenzug (Augustusstraße, 102 m Meißner Porzellan): Foto Gerd Eichmann,
# CC BY-SA 4.0 (Wikimedia Commons, Dresden-Fuerstenzug-ganz-01-gje.jpg), in vier Teile geschnitten.
const TEX_DIR := "res://assets/textures/landmarks/"
# Liste in assets/textures/landmarks/walls.json (schreibt tools/photo_wall.py)

var terrain: Terrain
var mats := {}

static var _walls = null
static var _ersetzt := {}                 # Gebäudekennung -> Grundriss (Vector2) der durch Modelle ersetzten LoD2-Gebäude
static var _ersetzt_lock := Mutex.new()


static func photo_walls() -> Array:
	if _walls == null:
		var wf := TEX_DIR + "walls.json"
		var j = JSON.parse_string(FileAccess.get_file_as_string(wf)) if FileAccess.file_exists(wf) else null
		_walls = j if j is Array else []
	return _walls


static func on_photo_wall(p: Vector2) -> bool:
	## Liegt der Punkt (Mitte einer Fassadenkante) an einer Fotowand? Dort keine Balkone/Gitter davorsetzen.
	for pw in photo_walls():
		var a := Vector2(pw["a"][0], pw["a"][1])
		var b := Vector2(pw["b"][0], pw["b"][1])
		if Geometry2D.get_closest_point_to_segment(p, a, b).distance_to(p) < 0.8:
			return true
	return false


# Zwingerhof in Modellkoordinaten von zwinger.glb und seine Höhe (Spielhöhe, wie "y" in LIST)
const HOF := [[27.4, -4.0], [64.2, -4.5], [64.2, 100.8], [29.0, 102.0], [29.6, 134.0], [21.6, 146.1], [6.8, 143.6], [-8.0, 146.5], [-16.4, 135.6],
	[-17.5, 103.8], [-62.9, 105.3], [-63.0, -0.2], [-20.7, -1.4], [-21.4, -35.5], [-13.0, -47.3], [2.7, -45.6], [18.9, -48.0], [27.3, -37.0]]
const HOF_Y := -2.22
# offene Erdgeschosse der Pavillons [x0, z0, x1, z1, Anstieg]: Wallpavillon bis zur Rückwand im Wall, Glockenspielpavillon als Rampe zur Stadt
# Dritter Eintrag: Hof des Nymphenbads bis unter die Kaskade
# (sechs Zentimeter unter den Platten und gut einen Meter hinter die Wände, sonst ragt das Gelände zwischen zwei Rasterpunkten herein)
# Vierter Eintrag: Durchgang des Kronentors und Podest davor, das Gelände stand dort bis zu 30 cm über den Platten
# Fünfter Eintrag: Uferweg vor der Kronentorbrücke, eben unter der Pflasterkante, damit sie gerade abschließt
const HOF_HALLEN := [[-3.6, 140.0, 17.2, 153.4, 0.0], [-8.6, -62.4, 14.0, -44.0, 0.08], [-51.0, 113.0, -25.1, 150.4, 0.0, 0.64],
	[63.0, 40.0, 75.6, 56.4, 0.0], [105.4, 44.4, 108.4, 51.4, 0.0, -1.385]]
# Streifen am Fuß der Grabenmauer: Im Höhenmodell fällt das Ufer als Hang ab, der stände vor der senkrechten Mauer
const HOF_GRABEN := [[76.8, -14.0], [82.6, -14.0], [74.2, 172.0], [68.1, 172.0]]
const HOF_GRABEN_Y := -6.05
# Kronentorbrücke in den Kartendaten: Kennung des Belags und Weltrechteck (x, z) ihrer Geländer
const KRONBRUECKE_ID := "DESNATP1gB0001Bt"
const KRONBRUECKE := Rect2(158.0, -257.0, 49.0, 36.0)
# Durchfahrten, vor denen keine Tische und Sonnenschirme stehen dürfen [x0, z0, x1, z1]
const HOF_FREI := [[-2.5, -74.0, 8.0, -36.0], [55.0, 44.5, 110.0, 52.0]]
# Wallkrone hinter Nymphenbad und Bogengalerie: im Höhenmodell zur Baulücke hin abgeflacht, in Wirklichkeit eben bis an die Mauern
const HOF_WALL := [[-60.5, 138.0], [-49.7, 138.0], [-49.7, 147.8], [-26.8, 147.8], [-26.8, 137.4], [-25.6, 136.0], [-24.7, 140.5], [-22.0, 145.8],
	[-17.6, 151.2], [-11.8, 155.6], [-8.0, 158.0], [-12.0, 161.0], [-30.0, 158.0], [-49.7, 153.0], [-60.5, 149.0]]
const HOF_WALL_Y := 6.52


## Großer Schlosshof in den Koordinaten von schloss_hof.glb. Der Belag liegt als Fläche im Modell (schloss_hof.py, hofboden), das
## Gelände folgt derselben Ebene: Höhe = X + Y * v. Das Höhenmodell hat dort Buckel bis 37 cm von geparkten Baufahrzeugen
const SCHLOSSHOF := [[-39.1, -36.3], [31.3, -37.2], [22.9, 5.5], [-39.1, 5.0]]
const SCHLOSSHOF_EBENE := Vector2(-0.165, 0.00912)


static func _da(datei: String) -> bool:
	## Ist das Modell gebaut? Gelände, Mauern und Gebäude der Karte weichen ihm erst dann, sonst bliebe an seiner Stelle ein Loch
	return ResourceLoader.exists(DIR + datei)


static func _hallen() -> Array:
	## Teile von HOF_HALLEN, deren Modelle vorhanden sind: der Hof des Nymphenbads und der Durchgang des Kronentors sind eigene Bauten
	var aus: Array = HOF_HALLEN.slice(0, 2)
	if _da("nymphenbad.glb"):
		aus.append(HOF_HALLEN[2])
	if _da("zwinger_graben.glb"):
		aus.append(HOF_HALLEN[3])
		aus.append(HOF_HALLEN[4])
	return aus


static func _schlosshof_ring(rand: float) -> PackedVector2Array:
	var w := deg_to_rad(-7.77)
	var ring := PackedVector2Array()
	for q in SCHLOSSHOF:
		ring.append(Vector2(480.0, -235.0) + Vector2(q[0] * cos(w) + q[1] * sin(w), -q[0] * sin(w) + q[1] * cos(w)))
	if is_zero_approx(rand):
		return ring
	return Geometry2D.offset_polygon(ring, rand)[0]


static func _schlosshof_ebnen(h: PackedFloat32Array, breite: int, ecke: Vector2) -> void:
	## unter den Wänden zwei Meter weiter, danach läuft die Ebene auf drei Metern in das vorhandene Gelände aus
	var kern := _schlosshof_ring(2.0)
	var box := Rect2(kern[0], Vector2.ZERO)
	for q in kern:
		box = box.expand(q)
	box = box.grow(3.0)
	var w := deg_to_rad(-7.77)
	for r in range(maxi(0, int(box.position.y - ecke.y)), mini(breite, int(box.end.y - ecke.y) + 2)):
		for c in range(maxi(0, int(box.position.x - ecke.x)), mini(breite, int(box.end.x - ecke.x) + 2)):
			var p := ecke + Vector2(c, r)
			var anteil := 1.0
			if not Geometry2D.is_point_in_polygon(p, kern):
				var ab := INF
				for m in kern.size():
					ab = minf(ab, Geometry2D.get_closest_point_to_segment(p, kern[m], kern[(m + 1) % kern.size()]).distance_to(p))
				anteil = clampf(1.0 - ab / 3.0, 0.0, 1.0)
			if anteil > 0.0:
				var d := p - Vector2(480.0, -235.0)
				h[r * breite + c] = lerpf(h[r * breite + c], SCHLOSSHOF_EBENE.x + SCHLOSSHOF_EBENE.y * (d.x * sin(w) + d.y * cos(w)), anteil)


# Standflächen frei stehender Denkmäler [x, z, Halbmesser, Höhe]. Im Höhenmodell steckt dort noch der Stufensockel, am Goldenen
# Reiter gut 55 cm hoch, am König-Johann-Denkmal die Bordstufe mit 20 cm. Das Modell bringt beides selbst mit
const PLAETZE := [
	[790.4, -841.25, 6.5, -0.88],       # Goldener Reiter
	[400.2, -373.8, 7.2, -1.29],       # König Johann
	[705.7, 164.1, 4.8, 1.14],          # Gänsediebbrunnen: der Rest stand 50 cm hoch im Becken
	[287.5, -391.5, 3.0, -0.62],        # Carl Maria von Weber
	[756.85, -112.4, 5.7, 0.78],        # Martin Luther: die Bodenplatte stand als 10 cm hoher Rest im Gelände
]
const PLATZ_RAND := 5.0

# Denkmäler, deren Kartenpunkt danebenliegt [Modell, x, z]. Die neue Lage ist im Luftbild (Beckenring, Sockel, Pflasterring) abgelesen
# und stimmt auf gut einen halben Meter mit dem Sockelrest im Höhenmodell überein. Maßstab und Blickrichtung bleiben
const VERSETZT := [
	["mon_gaensediebbrunnen", 705.7, 164.1],        # war 5,7 m daneben
	["mon_weber", 287.5, -391.5],                   # war 4,1 m daneben
	# war 2,0 m daneben. Nur Rückfall: Steht denkmal_fa2.glb aus altstadt.gd, blendet dieses Skript den Eintrag an beiden Punkten aus
	["mon_friedrich_august_ii", 760.1, -50.2],
]
const VERSETZT_WEIT := 8.0


static func _plaetze_ebnen(h: PackedFloat32Array, breite: int, ecke: Vector2) -> void:
	for pl in PLAETZE:
		var o := Vector2(pl[0], pl[1])
		var weit := float(pl[2]) + PLATZ_RAND
		for r in range(maxi(0, int(o.y - weit - ecke.y)), mini(breite, int(o.y + weit - ecke.y) + 2)):
			for c in range(maxi(0, int(o.x - weit - ecke.x)), mini(breite, int(o.x + weit - ecke.x) + 2)):
				# Außerhalb wird nur abgetragen, was über eine Böschung von acht Prozent ragt. Der Platz selbst bleibt, wie er ist
				var d := maxf(0.0, (ecke + Vector2(c, r)).distance_to(o) - float(pl[2]))
				var i := r * breite + c
				h[i] = minf(h[i], float(pl[3]) + 0.02 + 0.08 * d)
				if d == 0.0:
					h[i] = maxf(h[i], float(pl[3]) - 0.02)


static func _plaetze_kollision(col: PackedFloat32Array, sicht: PackedFloat32Array, breite: int, ecke: Vector2) -> void:
	for pl in PLAETZE:
		var weit := float(pl[2]) + PLATZ_RAND
		for r in range(maxi(1, int(pl[1] - weit - ecke.y)), mini(breite, int(pl[1] + weit - ecke.y) + 1)):
			for c in range(maxi(1, int(pl[0] - weit - ecke.x)), mini(breite, int(pl[0] + weit - ecke.x) + 1)):
				var i := r * breite + c
				col[r * (breite + 1) + c] = (sicht[i] + sicht[i - 1] + sicht[i - breite] + sicht[i - breite - 1]) * 0.25


static func ebnen(h: PackedFloat32Array, breite: int, mitte: Vector2) -> PackedFloat32Array:
	## Trägt im Zwingerhof die Geländehaufen vor den Galerien ab. Im Höhenmodell ist dort das Gebäude nur unsauber
	## herausgerechnet: bis zu gut drei Meter Rest auf den ersten acht Metern vor der Wand, die Hofmitte selbst ist eben
	var lm := {}
	for e in LIST:
		if e["file"] == "zwinger.glb":
			lm = e
	var o := Vector2(lm["x"], lm["z"])
	var ecke := mitte - Vector2.ONE * (breite * 0.5 - 0.5)       # Lage des ersten Rasterpunkts
	_plaetze_ebnen(h, breite, ecke)
	if not Rect2(ecke, Vector2.ONE * breite).has_point(o):
		return h
	var w := deg_to_rad(float(lm["yaw"]))
	var ring := PackedVector2Array()
	for q in HOF:
		ring.append(o + Vector2(q[0] * cos(w) + q[1] * sin(w), -q[0] * sin(w) + q[1] * cos(w)))
	if _da("nymphenbad.glb"):
		_wall_auffuellen(h, breite, ecke, o, w)
	# vier Meter unter die Galerien hinein, damit an der Wand kein Grat stehen bleibt. Von der Hofkante an steigt die Grenze
	# mit acht Prozent, so entsteht in den Durchgängen eine Rampe und keine Stufe
	var flaechen: Array = Geometry2D.offset_polygon(ring, 4.0)
	var steigung: Array = [0.08]
	var fest: Array = [NAN]
	flaechen.resize(1)
	for q in _hallen():
		var halle := PackedVector2Array()
		for e in [Vector2(q[0], q[1]), Vector2(q[2], q[1]), Vector2(q[2], q[3]), Vector2(q[0], q[3])]:
			halle.append(o + Vector2(e.x * cos(w) + e.y * sin(w), -e.x * sin(w) + e.y * cos(w)))
		flaechen.append(halle)
		steigung.append(float(q[4]))
		# sechster Wert: feste Höhe, der Hof des Nymphenbads liegt 3 m über dem Zwingerhof
		fest.append(float(q[5]) if q.size() > 5 else NAN)
	for k in range(flaechen.size() - 1, -1, -1):
		var fl: PackedVector2Array = flaechen[k]
		var box := Rect2(fl[0], Vector2.ZERO)
		for q in fl:
			box = box.expand(q)
		for r in range(maxi(0, int(box.position.y - ecke.y)), mini(breite, int(box.end.y - ecke.y) + 2)):
			for c in range(maxi(0, int(box.position.x - ecke.x)), mini(breite, int(box.end.x - ecke.x) + 2)):
				var i := r * breite + c
				if h[i] <= HOF_Y:
					continue
				var p := ecke + Vector2(c, r)
				if not Geometry2D.is_point_in_polygon(p, fl):
					continue
				if not is_nan(fest[k]):
					h[i] = fest[k]
					continue
				var grenze := HOF_Y
				if float(steigung[k]) > 0.0 and not Geometry2D.is_point_in_polygon(p, ring):
					var ab := INF
					for m in ring.size():
						ab = minf(ab, Geometry2D.get_closest_point_to_segment(p, ring[m], ring[(m + 1) % ring.size()]).distance_to(p))
					grenze += ab * float(steigung[k])
				h[i] = minf(h[i], grenze)
	if _da("zwinger_graben.glb"):
		_graben_ausheben(h, breite, ecke, o, w)
	if _da("schloss_hof.glb"):
		_schlosshof_ebnen(h, breite, ecke)
	return h


static func _graben_ausheben(h: PackedFloat32Array, breite: int, ecke: Vector2, o: Vector2, w: float) -> void:
	## Grabensohle bis unter die Mauer führen (zwinger_graben.glb), Absatz und Podest darüber bringt das Modell mit
	var ring := PackedVector2Array()
	for q in HOF_GRABEN:
		ring.append(o + Vector2(q[0] * cos(w) + q[1] * sin(w), -q[0] * sin(w) + q[1] * cos(w)))
	var box := Rect2(ring[0], Vector2.ZERO)
	for q in ring:
		box = box.expand(q)
	for r in range(maxi(0, int(box.position.y - ecke.y)), mini(breite, int(box.end.y - ecke.y) + 2)):
		for c in range(maxi(0, int(box.position.x - ecke.x)), mini(breite, int(box.end.x - ecke.x) + 2)):
			var i := r * breite + c
			if h[i] > HOF_GRABEN_Y and Geometry2D.is_point_in_polygon(ecke + Vector2(c, r), ring):
				h[i] = HOF_GRABEN_Y


static func _wall_ring(o: Vector2, w: float) -> PackedVector2Array:
	var ring := PackedVector2Array()
	for q in HOF_WALL:
		ring.append(o + Vector2(q[0] * cos(w) + q[1] * sin(w), -q[0] * sin(w) + q[1] * cos(w)))
	return ring


static func _wall_auffuellen(h: PackedFloat32Array, breite: int, ecke: Vector2, o: Vector2, w: float) -> void:
	## Wallkrone auf volle Höhe bringen, nach außen fällt sie als Böschung ab. Geschieht vor dem Abtragen des Hofs
	var ring := _wall_ring(o, w)
	var box := Rect2(ring[0], Vector2.ZERO)
	for q in ring:
		box = box.expand(q)
	box = box.grow(7.0)
	for r in range(maxi(0, int(box.position.y - ecke.y)), mini(breite, int(box.end.y - ecke.y) + 2)):
		for c in range(maxi(0, int(box.position.x - ecke.x)), mini(breite, int(box.end.x - ecke.x) + 2)):
			var i := r * breite + c
			if h[i] >= HOF_WALL_Y:
				continue
			var p := ecke + Vector2(c, r)
			var ab := 0.0
			if not Geometry2D.is_point_in_polygon(p, ring):
				ab = INF
				for m in ring.size():
					ab = minf(ab, Geometry2D.get_closest_point_to_segment(p, ring[m], ring[(m + 1) % ring.size()]).distance_to(p))
			h[i] = maxf(h[i], HOF_WALL_Y - ab * 1.4)


static func ebnen_kollision(col: PackedFloat32Array, sicht: PackedFloat32Array, breite: int, mitte: Vector2) -> PackedFloat32Array:
	## Kollisionsraster (eine Zeile und Spalte mehr als das Sichtraster) im Zwingerhof dem eingeebneten Boden nachführen.
	## Ein Kollisionspunkt ist in den Kartendaten das Mittel der vier Sichtpunkte ringsum, das bleibt hier so
	var m := breite + 1
	if col.size() != m * m:
		return col
	var lm := {}
	for e in LIST:
		if e["file"] == "zwinger.glb":
			lm = e
	var o := Vector2(lm["x"], lm["z"])
	var ecke := mitte - Vector2.ONE * (breite * 0.5)
	_plaetze_kollision(col, sicht, breite, ecke)
	if not Rect2(ecke, Vector2.ONE * breite).has_point(o):
		return col
	var w := deg_to_rad(float(lm["yaw"]))
	var box := Rect2(o, Vector2.ZERO)
	var punkte: Array = HOF + (HOF_GRABEN if _da("zwinger_graben.glb") else [])
	for q in _hallen():
		punkte.append([q[0], q[1]])
		punkte.append([q[2], q[1]])
		punkte.append([q[2], q[3]])
		punkte.append([q[0], q[3]])
	for q in punkte:
		box = box.expand(o + Vector2(q[0] * cos(w) + q[1] * sin(w), -q[0] * sin(w) + q[1] * cos(w)))
	box = box.grow(8.0)
	var fuell := Rect2()
	if _da("nymphenbad.glb"):
		fuell = Rect2(_wall_ring(o, w)[0], Vector2.ZERO)
		for q in _wall_ring(o, w):
			fuell = fuell.expand(q)
		# auch der Hof des Nymphenbads liegt höher als das Gelände der Karte, sonst versinkt man dort im sichtbaren Boden
		for q in _hallen():
			if q.size() > 5:
				for e in [Vector2(q[0], q[1]), Vector2(q[2], q[1]), Vector2(q[2], q[3]), Vector2(q[0], q[3])]:
					fuell = fuell.expand(o + Vector2(e.x * cos(w) + e.y * sin(w), -e.x * sin(w) + e.y * cos(w)))
		fuell = fuell.grow(8.0)
	for r in range(maxi(1, int(box.position.y - ecke.y)), mini(breite, int(box.end.y - ecke.y) + 1)):
		for c in range(maxi(1, int(box.position.x - ecke.x)), mini(breite, int(box.end.x - ecke.x) + 1)):
			var i := r * breite + c
			var neu := (sicht[i] + sicht[i - 1] + sicht[i - breite] + sicht[i - breite - 1]) * 0.25
			# im aufgefüllten Wall gilt der neue Boden auch dort, wo er höher liegt
			col[r * m + c] = neu if fuell.has_point(ecke + Vector2(c, r)) else minf(col[r * m + c], neu)
	if not _da("schloss_hof.glb"):
		return col
	var innen := _schlosshof_ring(4.0)
	var hof := Rect2(innen[0], Vector2.ZERO)
	for q in innen:
		hof = hof.expand(q)
	for r in range(maxi(1, int(hof.position.y - ecke.y)), mini(breite, int(hof.end.y - ecke.y) + 1)):
		for c in range(maxi(1, int(hof.position.x - ecke.x)), mini(breite, int(hof.end.x - ecke.x) + 1)):
			var i := r * breite + c
			if Geometry2D.is_point_in_polygon(ecke + Vector2(c, r), innen):
				col[r * m + c] = (sicht[i] + sicht[i - 1] + sicht[i - breite] + sicht[i - breite - 1]) * 0.25
	return col


static func ersetzt(p: Vector2) -> bool:
	## Liegt der Punkt an der Wand eines Gebäudes, das ein Modell ersetzt? Fotofassaden (PhotoFacades) sind auf die alten
	## LoD2-Wände gerechnet und schimmerten sonst durch Fenster und Nischen des Modells
	_ersetzt_lock.lock()
	var ringe: Array = _ersetzt.values()
	_ersetzt_lock.unlock()
	for r in ringe:
		var q: PackedVector2Array = r
		for i in q.size():
			if Geometry2D.get_closest_point_to_segment(p, q[i], q[(i + 1) % q.size()]).distance_to(p) < 1.0:
				return true
	return false


static func filter_stadt(city: Dictionary) -> void:
	## Mauern, Treppen und Brunnenbecken der Kartendaten, die im Zwinger und im Nymphenbad schon als Modell stehen, aus den
	## Kacheldaten nehmen. Sonst lägen graue Mauern in den Freitreppen und Wasserflächen über den Becken
	var lm := {}
	for e in LIST:
		if e["file"] == "zwinger.glb":
			lm = e
	var o := Vector2(lm["x"], lm["z"])
	var w := deg_to_rad(float(lm["yaw"]))
	var flaechen: Array = []
	if _da("nymphenbad.glb"):
		flaechen.append([[-50.2, 112.0], [-26.6, 112.0], [-26.6, 156.0], [-50.2, 156.0]])
	if _da("zwingerhof.glb"):
		flaechen.append(HOF.duplicate())
		for q in _hallen():
			flaechen.append([[q[0], q[1]], [q[2], q[1]], [q[2], q[3]], [q[0], q[3]]])
	var ringe: Array = []
	var box := Rect2(o, Vector2.ZERO)
	for f in flaechen:
		var ring := PackedVector2Array()
		for q in f:
			ring.append(o + Vector2(q[0] * cos(w) + q[1] * sin(w), -q[0] * sin(w) + q[1] * cos(w)))
			box = box.expand(ring[-1])
		for r in Geometry2D.offset_polygon(ring, 1.5):
			ringe.append(r)
	box = box.grow(3.0)
	# die Freitreppe vor dem Durchgang der Gemäldegalerie bleibt, sie gehört zu keinem Modell
	var frei := o + Vector2(-51.2 * cos(w) + 51.6 * sin(w), 51.2 * sin(w) + 51.6 * cos(w))
	for art in ["water", "steps", "barriers"]:
		if not city.has(art):
			continue
		var rest: Array = []
		for e in city[art]:
			var pts: Array = e["rings"][0] if art == "water" else e["pts"]
			var drin := 0
			for q in pts:
				var p := Vector2(q[0], q[1])
				if box.has_point(p) and p.distance_to(frei) > 6.0:
					for r in ringe:
						if Geometry2D.is_point_in_polygon(p, r):
							drin += 1
							break
			if pts.is_empty() or drin * 2 <= pts.size():
				rest.append(e)
		city[art] = rest
	var denkmale: Array = (city.get("life", {}) as Dictionary).get("monuments", [])
	for k in range(denkmale.size() - 1, -1, -1):
		if String(denkmale[k][0]) in ["mon_reiter_gold", "mon_reiter", "mon_luther"]:
			denkmale.remove_at(k)
			continue
		for v in VERSETZT:
			# nur der Eintrag in der Nähe, gleichnamige Modelle an anderer Stelle bleiben
			if String(denkmale[k][0]) == String(v[0]) and Vector2(denkmale[k][1], denkmale[k][2]).distance_to(Vector2(v[1], v[2])) < VERSETZT_WEIT:
				denkmale[k][1] = v[1]
				denkmale[k][2] = v[2]
	var moebel: Array = (city.get("life", {}) as Dictionary).get("furniture", [])
	for k in range(moebel.size() - 1, -1, -1):
		if not String(moebel[k][0]).begins_with("cafe_"):
			continue
		var d := Vector2(moebel[k][1], moebel[k][2]) - o
		var p := Vector2(d.x * cos(w) - d.y * sin(w), d.x * sin(w) + d.y * cos(w))
		for q in HOF_FREI:
			if Rect2(q[0], q[1], q[2] - q[0], q[3] - q[1]).has_point(p):
				moebel.remove_at(k)
				break
	if _da("zwinger_graben.glb"):
		# Die Kronentorbrücke der Kartendaten (LoD2) lag mit ihrem Belag über den Bohlen des Modells
		var decks: Array = city.get("bridge_meshes", [])
		for k in range(decks.size() - 1, -1, -1):
			if String(decks[k].get("id", "")) == KRONBRUECKE_ID:
				decks.remove_at(k)
		var holme: Array = city.get("bridge_rails", [])
		for k in range(holme.size() - 1, -1, -1):
			if KRONBRUECKE.has_point(Vector2(holme[k][0], holme[k][1])) and KRONBRUECKE.has_point(Vector2(holme[k][2], holme[k][3])):
				holme.remove_at(k)
	if _da("schloss_hof.glb"):
		# Im Großen Schlosshof steht kein Baum (Fotos von 2012 bis 2025), der Eintrag der Kartendaten ist überholt
		var hof := _schlosshof_ring(0.0)
		var baeume: Array = city.get("trees", [])
		for k in range(baeume.size() - 1, -1, -1):
			if Geometry2D.is_point_in_polygon(Vector2(baeume[k][0], baeume[k][1]), hof):
				baeume.remove_at(k)


static func filter_buildings(blds: Array) -> Array:
	## Entfernt OSM-Gebäude, deren Mittelpunkt in der Grundfläche eines Wahrzeichens liegt.
	var out: Array = []
	var gebaut: Array = LIST.filter(func(e: Dictionary) -> bool: return _da(e["file"]))
	for b in blds:
		var p: Array = b["pos"]
		var inside := false
		for lm in gebaut:
			if lm.has("remove_gid") and (lm["remove_gid"] as Array).has(str(b.get("gid", ""))):
				inside = true
				break
			if lm.has("remove_id") and (lm["remove_id"] as Array).has(str(b.get("id", ""))):
				inside = true
				break
			if float(lm["w"]) <= 0.0:
				continue
			if lm.has("core"):
				var cr: Array = lm["core"]
				if absf(p[0] - cr[0]) < cr[2] * 0.5 and absf(p[1] - cr[1]) < cr[3] * 0.5:
					inside = true
					break
			if absf(p[0] - lm["x"]) < lm["w"] * 0.5 + 3.0 and absf(p[1] - lm["z"]) < lm["d"] * 0.5 + 3.0:
				# Wahrzeichen mit min_h: nur das hohe Gebäude ersetzen (der Rest, z. B. Schloßflügel, bleibt)
				if lm.has("min_h") and float(b["eave"]) < float(lm["min_h"]):
					continue
				inside = true
				break
		if not inside:
			out.append(b)
			continue
		var ring := PackedVector2Array()
		for q in (b["rings"][0] if not (b.get("rings", []) as Array).is_empty() else []):
			ring.append(Vector2(q[0], q[1]))
		_ersetzt_lock.lock()
		_ersetzt[str(b.get("id", ""))] = ring
		_ersetzt_lock.unlock()
	return out


func _photo_walls(t: Terrain) -> void:
	for pw in photo_walls():
		var a := Vector2(pw["a"][0], pw["a"][1])
		var b := Vector2(pw["b"][0], pw["b"][1])
		var mid := (a + b) * 0.5
		if not t.contains(mid.x, mid.y):
			continue
		var texs: Array = pw["tex"]
		var dir := (b - a).normalized()
		# a -> b ist für den Betrachter „nach rechts“; die Wandnormale zeigt zu ihm: n = dir x up
		var n3 := Vector3(dir.x, 0.0, dir.y).cross(Vector3.UP).normalized()
		var y0 := INF
		for k in 9:
			var q := a.lerp(b, float(k) / 8.0)
			y0 = minf(y0, terrain.height_at(q.x + n3.x * 1.5, q.y + n3.z * 1.5))
		y0 += float(pw.get("y0", 0.0)) - 0.15
		var h := float(pw["h"])
		# "top" = Höhe der Traufe: Das Bild hängt dann von oben (Fürstenzug: Fensterband direkt unter dem Dachgesims),
		# darunter bleibt die glatte Wand frei
		if pw.has("top"):
			y0 = float(pw["top"]) - h
		for i in texs.size():
			var path: String = TEX_DIR + String(texs[i])
			if not ResourceLoader.exists(path):
				continue
			var p0 := a.lerp(b, float(i) / float(texs.size()))
			var p1 := a.lerp(b, float(i + 1) / float(texs.size()))
			var off := n3 * 0.09
			var v0 := Vector3(p0.x, y0, p0.y) + off
			var v1 := Vector3(p1.x, y0, p1.y) + off
			var st := SurfaceTool.new()
			st.begin(Mesh.PRIMITIVE_TRIANGLES)
			var vs := [v0, v1, v1 + Vector3(0, h, 0), v0 + Vector3(0, h, 0)]
			var uvs := [Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)]
			for idx in [0, 2, 1, 0, 3, 2]:        # im Uhrzeigersinn vom Betrachter aus = Vorderseite
				st.set_normal(n3)
				st.set_uv(uvs[idx])
				st.add_vertex(vs[idx])
			st.generate_tangents()
			var m := StandardMaterial3D.new()
			m.albedo_texture = load(path)
			m.roughness = float(pw.get("rough", 0.6))
			m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
			var mi := MeshInstance3D.new()
			mi.mesh = st.commit()
			Ladetakt.menge(Ladetakt.NETZ * 2)
			mi.material_override = m
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.visibility_range_end = 700.0
			mi.name = "%s_%d" % [String(pw["name"]), i]
			add_child(mi)


func build(t: Terrain, noise: ImageTexture) -> void:
	terrain = t
	_make_materials(noise)
	_photo_walls(t)
	for lm in LIST:
		var path: String = DIR + lm["file"]
		if not ResourceLoader.exists(path):
			continue
		var x: float = lm["x"]
		var z: float = lm["z"]
		var fixed_y = null
		var yaw_deg: float = lm["yaw"]
		if lm.has("json"):
			var jp: String = DIR + String(lm["json"])
			if not FileAccess.file_exists(jp):
				continue
			var j = JSON.parse_string(FileAccess.get_file_as_string(jp))
			if not (j is Dictionary):
				continue
			x = float(j.get("x", 0.0))
			z = float(j.get("z", 0.0))
			fixed_y = float(j.get("y", 0.0))
			yaw_deg = float(j.get("yaw_deg", 0.0))
		if not t.contains(x, z):
			continue
		if int(lm.get("modell", 1)) == 2:
			_modell2(lm, path)
			continue
		var root := (load(path) as PackedScene).instantiate() as Node3D
		var hw: float = lm["w"] * 0.5
		var hd: float = lm["d"] * 0.5
		var gy := 0.0
		for off in [Vector2(-hw, -hd), Vector2(hw, -hd), Vector2(-hw, hd), Vector2(hw, hd), Vector2(0, 0)]:
			gy += terrain.height_at(x + off.x * 0.8, z + off.y * 0.8)
		gy /= 5.0
		root.position = Vector3(x, gy - 0.25 if fixed_y == null else float(fixed_y), z)
		root.rotation.y = deg_to_rad(yaw_deg)
		root.name = lm["name"]
		if lm.has("keep"):
			_clip_to_box(root, lm["keep"])
		_apply_materials(root, float(lm.get("gain", 1.0)))
		add_child(root)
		if lm.has("boxes"):
			# Kollision aus Boxen im Modellsystem (gedreht wie das Modell)
			var bb := StaticBody3D.new()
			bb.collision_layer = 1
			bb.transform = root.transform
			for bx in lm["boxes"]:
				var c2 := CollisionShape3D.new()
				var s2 := BoxShape3D.new()
				s2.size = Vector3(bx[1] - bx[0], bx[3] - bx[2], bx[5] - bx[4])
				c2.shape = s2
				c2.position = Vector3((bx[0] + bx[1]) * 0.5, (bx[2] + bx[3]) * 0.5, (bx[4] + bx[5]) * 0.5)
				bb.add_child(c2)
			add_child(bb)
			continue
		if lm.has("trimesh_kind"):
			# Kollision aus den Modelldreiecken (Träger, Pylone, Pfeiler, Geländer); Fahrbahn bleibt das LoD2-Deck
			_trimesh_body(root, String(lm["trimesh_kind"]))
		if lm.get("no_collision", false):
			continue
		# Kollision: einfache Box über der Grundfläche
		var body := StaticBody3D.new()
		body.collision_layer = 1
		var cs := CollisionShape3D.new()
		var bs := BoxShape3D.new()
		bs.size = Vector3(lm["w"] * 0.92, 30.0, lm["d"] * 0.92)
		cs.shape = bs
		cs.position = Vector3(x, gy + 15.0, z)
		if lm.has("keep"):
			var kb: Array = lm["keep"]
			bs.size = Vector3((kb[1] - kb[0]) * 0.92, 30.0, (kb[3] - kb[2]) * 0.92)
			cs.position = Vector3((kb[0] + kb[1]) * 0.5, gy + 15.0, (kb[2] + kb[3]) * 0.5)
		body.add_child(cs)
		add_child(body)


# Sichtweiten der Einzelteile neuer Modelle in Metern: Docken wechseln bei NAH_WEITE auf vierkantige Stäbe
const NAH_WEITE := 40.0
# Ab diesem Abstand vom Rand eines Bauwerks steht statt aller Einzelteile seine Fernstufe (ein Netz, siehe stufen.py)
const GROB_AB := 70.0
const WEIT_AB := 200.0         # ab hier das flache Netz mit Umriss, Giebeln und Türmen (weit_0): Der Import vereinfacht die Fernstufe kaum
# Figuren aus der Bibliothek (figurstufen.py): Das Grundmodell steht immer und wirft den Schatten, darüber liegen bis FIGUR_MITTEL
# die mittlere und bis FIGUR_NAH die feine Stufe. Jede Figur schaltet für sich, die Auswahl trifft die Sichtweite der Engine
# Der Wechsel bei 12 m war an Bärten und Trauben zu sehen. Jetzt beginnt die mittlere Stufe unter der noch deckenden feinen, die
# danach über FIGUR_BLENDE hinweg ausblendet
const FIGUR_NAH := 18.0
const FIGUR_BLENDE := 2.0
const FIGUR_MITTEL := 45.0
# Sichtweite der Grundmodelle nach Figurenhöhe: bis 1,6 m, bis 3 m, darüber
const GRUND_WEITE := [300.0, 800.0, 3500.0]
# Die Bibliothek liegt in zwei Teilen, je ein GLB mit eigenen Karten, damit keine Datei über 25 MB kommt (figurstufen.py)
const FIGUR_TEILE := 2
const FIGUR_BIB := "figuren_%d.glb"
static var _figuren_netze := {}
static var _figuren_karten := {}                 # Stufe_Teil -> Texture2D, nur vorhandene
static var _figuren_teil := {}                   # Netzname -> Nummer des Bibliotheksteils
static var _figuren_geladen := false
# Eigene Sperre: Das Laden dauert, und auf _shared_lock wartet beim Tag-Nacht-Wechsel auch der Hauptfaden (set_night)
static var _figuren_lock := Mutex.new()
static var _gewarnt := {}
# Gleiche Figuren in einem Feld dieser Größe werden mit einem Aufruf gezeichnet
const BUND_FELD := 24.0
# Umbaute Höfe: Rand um das Hoffeld (reicht in die Durchgänge) und Kamerahöhe über dem Hof, ab der man über die Dächer hineinsieht
const HOF_RAND := 8.0
const HOF_EINBLICK := 24.0
var _hoefe: Array = []
const FIG_WEITE := 900.0


func _modell2(lm: Dictionary, path: String) -> void:
	## Neue Wahrzeichen: Knotennamen steuern Sichtweite und Rolle (siehe tools/blender/landmarks/build.py)
	var root := (load(path) as PackedScene).instantiate() as Node3D
	root.position = Vector3(float(lm["x"]), float(lm["y"]), float(lm["z"]))
	root.rotation.y = deg_to_rad(float(lm["yaw"]))
	root.name = lm["name"]
	var stack: Array = [root]
	var teile: Array = []
	var figuren: Array = []
	var plaetze: Array = []
	var grob: MeshInstance3D = null
	var weit: MeshInstance3D = null
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		for c in n.get_children():
			stack.append(c)
		if String(n.name).begins_with("figur__"):
			plaetze.append(n)
			continue
		if not (n is MeshInstance3D):
			continue
		var mi := n as MeshInstance3D
		var nm := String(mi.name)
		if nm.begins_with("grob"):
			grob = mi
		elif nm.begins_with("weit"):
			weit = mi
		elif nm.begins_with("fig"):
			figuren.append(mi)
		elif not nm.begins_with("kollision") and not nm.begins_with("grund"):
			teile.append(mi)
		if nm.begins_with("kollision"):
			var body := StaticBody3D.new()
			body.collision_layer = 1
			body.transform = root.transform
			var cs := CollisionShape3D.new()
			var sh := ConcavePolygonShape3D.new()
			sh.backface_collision = true
			sh.set_faces(Ladetakt.flaechen(mi.mesh))
			cs.shape = sh
			body.add_child(cs)
			add_child(body)
			mi.get_parent().remove_child(mi)
			mi.free()
			continue
		mi.visibility_range_end = 3500.0
		if nm.begins_with("nah"):
			mi.visibility_range_end = NAH_WEITE
			mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		elif nm.begins_with("fern"):
			mi.visibility_range_begin = NAH_WEITE
			mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		elif nm.begins_with("grund"):
			# grund_Größenklasse_Nummer. Die Engine misst bis zur Mitte des Netzes, das hier mehrere Figuren umfasst
			var gb := mi.get_aabb().size
			mi.visibility_range_end = GRUND_WEITE[clampi(nm.split("_")[1].to_int(), 0, 2)] + Vector2(gb.x, gb.z).length() * 0.5
			# Zu stark vereinfacht ragte es durch die mittlere Stufe. Die steht bis 45 m und liegt bei zwei Metern Größe 2,4 cm weiter
			# außen; ein Bildpunkt misst dort knapp 5 cm, ein Drittel davon ist der erlaubte Fehler
			mi.lod_bias = 3.0
			mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		elif nm.begins_with("fig"):
			# Kapitelle, Masken und Vasen sind weit weg nur noch Bildpunkte, Kuppelzier und Giebelwappen bleiben stehen
			mi.visibility_range_end = clampf(mi.mesh.get_aabb().size.length() * mi.scale.x * 150.0, 150.0, FIG_WEITE)
			mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		for i in mi.mesh.get_surface_count():
			var m := mi.mesh.surface_get_material(i)
			var mn := String(m.resource_name) if m != null else ""
			if mats.has("2:" + mn):
				mi.set_surface_override_material(i, _aufgehellt(mn, float(lm.get("hell", 0.0)), lm.get("abend")))
			elif mats.has(mn):
				mi.set_surface_override_material(i, mats[mn])
	figuren = _buendeln(root, figuren)
	var fein := _figuren_setzen(plaetze, float(lm.get("hell", 0.0)), lm.get("abend"))
	if grob != null:
		_fernstufe(lm, root, grob, teile, figuren, fein)
		if weit != null:
			_weitstufe(grob, weit)
	add_child(root)


func _figuren_setzen(plaetze: Array, hell: float, abend: Variant = null) -> Array:
	## Besetzt die Plätze eines Bauwerks mit der feinen und der mittleren Stufe aus der gemeinsamen Bibliothek
	var aus: Array = []
	if plaetze.is_empty():
		return aus
	_figuren_laden()
	# Ohne Bibliothek oder Karte fehlt nur die betroffene Stufe: Das Grundmodell der Figur steckt im Bauwerk und bleibt auch nah stehen
	if _figuren_netze.is_empty():
		return aus
	for p in plaetze:
		var teil := String(p.name).split("__")             # figur__Nummer__Name__Werkstoff
		for stufe in ["nah", "mittel"]:
			var nm := "%s__%s" % [stufe, teil[2]]
			var netz: Mesh = _figuren_netze.get(nm)
			if netz == null:
				_einmal_warnen("Figur fehlt in der Bibliothek: " + teil[2])
				continue
			var stoff := _figur_stoff(teil[3], hell, "%s_%d" % [stufe, _figuren_teil[nm]], abend)
			if stoff == null:
				continue
			var mi := MeshInstance3D.new()
			mi.name = "stufe_" + stufe
			mi.mesh = netz
			mi.material_override = stoff
			mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			if stufe == "nah":
				mi.visibility_range_end = FIGUR_NAH + FIGUR_BLENDE
				mi.visibility_range_end_margin = FIGUR_BLENDE
				mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
				# eine automatisch vereinfachte Hülle läge stellenweise unter dem Grundmodell
				mi.lod_bias = 20.0
			else:
				mi.visibility_range_begin = FIGUR_NAH
				mi.visibility_range_end = FIGUR_MITTEL
				mi.visibility_range_end_margin = 5.0
				mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				mi.lod_bias = 20.0
			(p as Node3D).add_child(mi)
			aus.append(mi)
	return aus


func _figuren_laden() -> void:
	## Bibliothek und Karten der Figuren, einmal je Spielstart. Geprüft wird das Ergebnis des Ladens: ResourceLoader.exists meldet
	## auch dann einen Treffer, wenn nur die .import-Datei vorhanden ist
	_figuren_lock.lock()
	if not _figuren_geladen:
		_figuren_geladen = true
		var t0 := Time.get_ticks_msec()
		for t in range(1, FIGUR_TEILE + 1):
			var datei := DIR + FIGUR_BIB % t
			var bib := load(datei) as PackedScene if ResourceLoader.exists(datei) else null
			if bib == null:
				push_error("Figurenbibliothek fehlt (%s), ihre Figuren stehen nur als Grundmodell" % datei.get_file())
				continue
			var wurzel := bib.instantiate()
			for k in wurzel.find_children("*", "MeshInstance3D", true, false):
				_figuren_netze[String(k.name)] = (k as MeshInstance3D).mesh
				_figuren_teil[String(k.name)] = t
			wurzel.free()
			for stufe in ["nah", "mittel"]:
				var pfad := TEX_DIR + "figuren_%s_%d.png" % [stufe, t]
				var karte := load(pfad) as Texture2D if ResourceLoader.exists(pfad) else null
				if karte == null:
					push_error("Figurenkarte fehlt (%s), diese Stufe entfällt" % pfad.get_file())
				else:
					_figuren_karten["%s_%d" % [stufe, t]] = karte
		print("Figurenbibliothek: %d ms, Hauptfaden: %s" % [Time.get_ticks_msec() - t0, OS.get_thread_caller_id() == OS.get_main_thread_id()])
	_figuren_lock.unlock()


func _einmal_warnen(text: String) -> void:
	_shared_lock.lock()
	var neu := not _gewarnt.has(text)
	_gewarnt[text] = true
	_shared_lock.unlock()
	if neu:
		push_warning(text)


func _figur_stoff(mn: String, hell: float, stufe: String, abend: Variant = null) -> Material:
	## Werkstoff einer Figur mit der Karte ihrer Stufe und ihres Bibliotheksteils (nah_1, mittel_2), null ohne Karte. Gold hat keinen Steinshader und kommt ohne Karte aus
	var grund := _aufgehellt(mn, hell, abend)
	if not (grund is ShaderMaterial):
		return grund
	if not _figuren_karten.has(stufe):
		return null
	var k := "2:%s@%.2f%s#%s" % [mn, hell if mn in ["Stone", "Bossen"] else 0.0, "" if abend == null else "@" + (abend as Color).to_html(false), stufe]
	return _variante(k, grund as ShaderMaterial, {"figur": true, "fig_tex": _figuren_karten[stufe]})


func _variante(k: String, grund: ShaderMaterial, werte: Dictionary) -> Material:
	## Abwandlung eines Werkstoffs aus dem gemeinsamen Vorrat, beim ersten Mal gebaut. Gebaut wird außerhalb der Sperre, denn
	## Aufrufe an den Renderer können auf den Hauptfaden warten, und der darf dabei nicht selbst vor der Sperre stehen
	_shared_lock.lock()
	var m: Material = mats.get(k)
	_shared_lock.unlock()
	if m != null:
		return m
	var v := RenderUtil.kopie(grund)
	for w in werte:
		v.set_shader_parameter(w, werte[w])
	_shared_lock.lock()
	if not mats.has(k):
		if _night_last >= 0.0:
			v.set_shader_parameter("flut", _night_last)      # falls die Anstrahlung während des Bauens gewechselt hat
		mats[k] = v
	m = mats[k]
	_shared_lock.unlock()
	return m


func _buendeln(root: Node3D, figuren: Array) -> Array:
	## Fasst gleiche Figuren eines Felds zu einem MultiMesh zusammen, Lage und Größe jeder Figur bleiben erhalten.
	## Gibt alle danach vorhandenen Knoten zurück
	var gruppen := {}
	for f in figuren:
		var mi := f as MeshInstance3D
		var key := "%d %d %d" % [mi.mesh.get_instance_id(), floori(mi.position.x / BUND_FELD), floori(mi.position.z / BUND_FELD)]
		if not gruppen.has(key):
			gruppen[key] = []
		gruppen[key].append(mi)
	var aus: Array = []
	for key in gruppen:
		var g: Array = gruppen[key]
		var erste := g[0] as MeshInstance3D
		if g.size() < 2 or erste.get_parent() != root:
			aus.append_array(g)
			continue
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = erste.mesh
		mm.instance_count = g.size()
		var bund := MultiMeshInstance3D.new()
		bund.name = "bund_" + String(erste.name)
		bund.material_override = erste.get_surface_override_material(0)
		bund.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		for i in g.size():
			var mi := g[i] as MeshInstance3D
			mm.set_instance_transform(i, mi.transform)
			bund.visibility_range_end = maxf(bund.visibility_range_end, mi.visibility_range_end)
		bund.multimesh = mm
		bund.set_meta(&"lagen", g.map(func(f: Node3D) -> Transform3D: return f.transform))       # für nahbau.gd
		root.add_child(bund)
		for mi in g:
			root.remove_child(mi)
			mi.free()
		aus.append(bund)
	return aus


func _fernstufe(lm: Dictionary, root: Node3D, grob: MeshInstance3D, teile: Array, figuren: Array, fein: Array) -> void:
	## Aus der Ferne steht ein einziges grobes Netz für das ganze Bauwerk. In der Nähe wirft es, selbst unsichtbar, den Schatten:
	## Gesimsprofile und Sprossen in jeder Schattenstufe neu zu zeichnen kostet viel und ist im Schatten nicht zu sehen
	var hb := grob.get_aabb()
	var ab := GROB_AB + Vector2(hb.size.x, hb.size.z).length() * 0.5
	grob.visibility_range_begin = ab
	grob.visibility_range_begin_margin = 6.0
	grob.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	var schatten := MeshInstance3D.new()
	schatten.name = "schattenkoerper"
	schatten.mesh = grob.mesh
	schatten.transform = grob.transform
	for i in grob.mesh.get_surface_count():
		schatten.set_surface_override_material(i, grob.get_surface_override_material(i))
	schatten.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	schatten.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	schatten.visibility_range_end = ab
	root.add_child(schatten)
	# Die Einzelteile hängen an der Fernstufe: Sie erscheinen genau dann, wenn diese ausgeblendet ist, ohne Lücke und ohne Doppelbild
	var weg := NodePath("../" + String(grob.name))
	for t in teile:
		var mi := t as GeometryInstance3D
		mi.visibility_parent = weg
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for f in figuren:
		(f as GeometryInstance3D).visibility_parent = weg
	if lm.has("hof"):
		var q: Array = lm["hof"]
		var innen: Array = teile + figuren + fein
		innen.append(schatten)
		grob.set_meta(&"hof_zu", true)               # bis zur ersten Prüfung gelten die Netze der Einzelteile als nicht gebraucht
		_hoefe.append({"root": root, "grob": grob, "ab": ab, "teile": innen, "offen": true,
			"feld": Rect2(q[0], q[1], q[2] - q[0], q[3] - q[1]).grow(HOF_RAND)})
		if _hoefe.size() == 1:
			var uhr := Timer.new()
			uhr.wait_time = 0.2
			uhr.autostart = true
			uhr.timeout.connect(_hoefe_pruefen)
			add_child(uhr)


func _weitstufe(grob: MeshInstance3D, weit: MeshInstance3D) -> void:
	## Drittes Netz für den Blick über die Stadt. Die Fernstufe hängt daran wie die Einzelteile an der Fernstufe: Sie erscheint
	## genau dann, wenn die Weitstufe wegen Nähe ausgeblendet ist
	var hb := weit.get_aabb()
	weit.visibility_range_begin = WEIT_AB + Vector2(hb.size.x, hb.size.z).length() * 0.5
	weit.visibility_range_begin_margin = 10.0
	weit.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	grob.visibility_parent = NodePath("../" + String(weit.name))
	# Den Schatten der Fernstufe wirft schon das leichte Netz: Aus siebzig Metern Entfernung sind im Schatten keine Leibungen mehr
	# zu unterscheiden, in jeder Schattenstufe spart das vier Fünftel der Dreiecke
	grob.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var schatten := MeshInstance3D.new()
	schatten.name = "schatten_fern"
	schatten.mesh = weit.mesh
	schatten.transform = weit.transform
	for i in weit.mesh.get_surface_count():
		schatten.set_surface_override_material(i, weit.get_surface_override_material(i))
	schatten.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	schatten.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	schatten.visibility_range_begin = grob.visibility_range_begin
	schatten.visibility_range_begin_margin = grob.visibility_range_begin_margin
	schatten.visibility_range_end = weit.visibility_range_begin
	schatten.visibility_range_end_margin = weit.visibility_range_begin_margin
	weit.get_parent().add_child(schatten)
	for h in _hoefe:
		if h["grob"] == grob:
			h["schatten_fern"] = schatten


func _hoefe_pruefen() -> void:
	## Umbaute Höfe sieht man nur von innen oder von oben. Steht die Kamera draußen, genügt die Fernstufe: Durch ein Tor
	## fällt der Blick aus mindestens 15 m darauf, über den Dächern stehen nur Giebel und Turmhauben
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	for h in _hoefe:
		var p: Vector3 = (h["root"] as Node3D).global_transform.affine_inverse() * cam.global_position
		var offen: bool = (h["feld"] as Rect2).has_point(Vector2(p.x, p.z)) or p.y > HOF_EINBLICK
		(h["grob"] as Node).set_meta(&"hof_zu", not offen)
		if offen == h["offen"]:
			continue
		h["offen"] = offen
		for g in [h["grob"], h.get("schatten_fern")]:
			if g != null:
				# Fehlen die Netze der Einzelteile noch (nahbau.gd), bleibt die Fernstufe stehen
				(g as GeometryInstance3D).visibility_range_begin = h["ab"] if offen and not (g as Node).has_meta(&"nah_fehlt") else 0.0
		for t in h["teile"]:
			(t as Node3D).visible = offen


func _aufgehellt(mn: String, hell: float, abend: Variant = null) -> Material:
	## Steinmaterial eines gereinigten Bauwerks: gleiche Farben, aber weniger Kruste. Negative Werte stehen für nie gereinigten,
	## dunklen Stein (Semperbau, Grabenmauer). Varianten liegen im gemeinsamen Vorrat, damit set_night auch sie anstrahlt
	var grund: Material = mats["2:" + mn]
	var p := {}
	var k := "2:" + mn
	if not is_zero_approx(hell) and mn in ["Stone", "Bossen"]:
		k += "@%.2f" % hell
		p["jung"] = 0.24 + hell
		# Auf gereinigten Wänden stechen auch einzelne Steine weniger hervor (Fotos von Georgenbau und Semperoper), auf nie
		# gereinigten gehen sie in der Kruste unter: Ein paar schwarze Steine wirkten an der Grabenmauer wie zufällig gesetzt
		p["ton"] = float(WETTER[mn][3]["ton"]) * ((1.0 - 2.4 * hell) if hell > 0.0 else 0.5)
		p["alt"] = float(WETTER[mn][3]["alt"]) * ((1.0 - 3.0 * hell) if hell > 0.0 else 0.5)
		if hell < 0.0:
			p["schwarz"] = float(WETTER[mn][3].get("schwarz", 0.0)) * 0.5
	if abend != null and grund is ShaderMaterial and WETTER.has(mn):
		k += "@" + (abend as Color).to_html(false)
		p["flut_farbe"] = abend
	return grund if p.is_empty() else _variante(k, grund as ShaderMaterial, p)


# Verwitternde Oberflächen (shaders/landmark_stone.gdshader): Farben linear als [hell, mittel, dunkel], dazu abweichende Parameter
const WETTER := {
	"Stone": [[0.60, 0.51, 0.385], [0.40, 0.338, 0.258], [0.125, 0.114, 0.100], {"alt": 0.07, "ton": 0.24, "streu": 0.15, "kipp": 0.035, "schwarz": 0.6}],
	# schwarze Gipskruste: Kapitelle, Kartuschen und Bildwerke, die der Regen nicht abwäscht (Zwinger)
	"SteinDunkel": [[0.40, 0.345, 0.275], [0.185, 0.165, 0.140], [0.070, 0.066, 0.061], {"fuge": 0.0, "alt": 0.0, "ton": 0.0, "neu": 0.0, "jung": 0.10}],
	# Postament des Goldenen Reiters: fast schwarze Kruste, nur geschützte Flächen und die Stufen zeigen graubraunen Stein
	"SteinReiter": [[0.30, 0.262, 0.215], [0.135, 0.120, 0.103], [0.050, 0.047, 0.043], {"quader": [1.60, 5.0], "fuge": 0.006, "alt": 0.0, "ton": 0.16, "neu": 0.0, "jung": 0.14, "streu": 0.10, "schar": 0.6}],
	"Granit": [[0.235, 0.230, 0.218], [0.150, 0.148, 0.142], [0.070, 0.070, 0.068], {"quader": [1.70, 6.0], "fuge": 0.005, "alt": 0.0, "ton": 0.10, "neu": 0.0, "jung": 0.10, "streu": 0.10, "schar": 0.0, "korn": 0.35, "rau": 0.62}],
	# Lutherdenkmal: polierter grüngrauer Syenit und fast schwarze Bronze mit blanken Graten
	"Syenit": [[0.115, 0.135, 0.125], [0.078, 0.094, 0.088], [0.038, 0.045, 0.043], {"fuge": 0.0, "alt": 0.0, "ton": 0.06, "neu": 0.0, "jung": 0.0, "streu": 0.05, "schar": 0.0, "korn": 0.12, "rau": 0.34}],
	"BronzeDunkel": [[0.105, 0.118, 0.105], [0.046, 0.054, 0.050], [0.018, 0.021, 0.020], {"fuge": 0.0, "korn": 0.12, "rau": 0.42, "metall": 0.45, "neu": 0.0}],
	"Blattgold": [[0.92, 0.64, 0.22], [0.82, 0.54, 0.16], [0.40, 0.25, 0.08], {"fuge": 0.0, "korn": 0.05, "ton": 0.0, "neu": 0.0, "rau": 0.36, "metall": 0.80}],
	# Wiederaufbau aus hellem Postaer Sandstein mit eingestreuten schwarzen Steinen der Ruine
	"SteinNeu": [[0.66, 0.56, 0.42], [0.52, 0.43, 0.31], [0.085, 0.077, 0.068], {"alt": 0.10, "schwarz": 0.75, "neu": 0.0, "jung": 0.0, "ton": 0.10, "streu": 0.10, "kipp": 0.03, "schar": 0.8, "wolken": 0.35, "fahnen": 0.04, "quader": [1.05, 0.46]}],
	"Bossen": [[0.56, 0.47, 0.35], [0.37, 0.312, 0.24], [0.12, 0.109, 0.096], {"bosse": 0.055, "fuge": 0.012, "quader": [0.98, 0.46], "ton": 0.26, "alt": 0.05, "streu": 0.12, "kipp": 0.05, "rau": 0.94}],
	# Kreuzkirche: nach dem Brand 1945 rauchgeschwärzt, mit vielen hellen Austauschsteinen
	"SteinKreuz": [[0.58, 0.50, 0.38], [0.345, 0.296, 0.23], [0.108, 0.100, 0.090], {"neu": 0.17, "alt": 0.08, "schwarz": 0.5, "ton": 0.28, "streu": 0.15, "kipp": 0.035, "jung": 0.12, "quader": [1.2, 0.5], "flut_kraft": 0.010}],
	"Plaster": [[0.60, 0.53, 0.41], [0.48, 0.415, 0.31], [0.24, 0.21, 0.17], {"fuge": 0.0, "korn": 0.35, "ton": 0.0}],
	# Yenidze: heller Kunststein mit roten Bändern (G in der Eckpunktfarbe schaltet sie), rote Bögen, grüne Mansardziegel
	"YeStein": [[0.68, 0.61, 0.51], [0.57, 0.505, 0.415], [0.32, 0.28, 0.23], {"fuge": 0.0, "korn": 0.3, "ton": 0.0, "band": [0.86, 0.34]}],
	"YeRot": [[0.54, 0.285, 0.21], [0.44, 0.23, 0.17], [0.22, 0.12, 0.09], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"YeZiegel": [[0.16, 0.245, 0.105], [0.095, 0.165, 0.065], [0.045, 0.07, 0.038], {"quader": [0.20, 0.30], "fuge": 0.010, "ton": 0.35, "neu": 0.0, "korn": 0.3, "rau": 0.45, "schar": 0.0}],
	"CopperGreen": [[0.30, 0.45, 0.37], [0.155, 0.295, 0.24], [0.045, 0.068, 0.056], {"fuge": 0.0, "korn": 0.2, "rau": 0.68, "neu": 0.0}],
	"CopperDark": [[0.135, 0.105, 0.085], [0.080, 0.064, 0.054], [0.036, 0.033, 0.031], {"fuge": 0.0, "falz": 0.55, "korn": 0.15, "rau": 0.55, "metall": 0.25, "neu": 0.0}],
	"RoofMetal": [[0.21, 0.21, 0.20], [0.125, 0.125, 0.122], [0.065, 0.066, 0.066], {"fuge": 0.0, "falz": 0.62, "korn": 0.12, "rau": 0.52, "metall": 0.3, "neu": 0.0}],
	"RoofCopper": [[0.32, 0.46, 0.39], [0.18, 0.32, 0.265], [0.06, 0.085, 0.07], {"fuge": 0.0, "falz": 0.62, "korn": 0.15, "rau": 0.66, "neu": 0.0}],
	"RoofBrown": [[0.17, 0.105, 0.078], [0.115, 0.074, 0.058], [0.060, 0.044, 0.038], {"fuge": 0.0, "falz": 0.62, "korn": 0.12, "rau": 0.5, "metall": 0.3, "neu": 0.0}],
	# Kronentorbrücke: vergraute Bohlen, dunkles Balkenwerk
	"Bohlen": [[0.36, 0.325, 0.28], [0.255, 0.225, 0.19], [0.125, 0.110, 0.095], {"fuge": 0.0, "korn": 0.25, "ton": 0.0, "neu": 0.0, "rau": 0.9}],
	"Balken": [[0.19, 0.160, 0.135], [0.125, 0.104, 0.088], [0.058, 0.050, 0.044], {"fuge": 0.0, "korn": 0.25, "ton": 0.0, "neu": 0.0, "rau": 0.88}],
	"Slate": [[0.10, 0.105, 0.115], [0.060, 0.063, 0.070], [0.030, 0.031, 0.034], {"quader": [0.28, 0.21], "fuge": 0.004, "ton": 0.3, "neu": 0.0, "korn": 0.3, "rau": 0.6, "schar": 0.0}],
	# Residenzschloss: Putzfassaden, geputzter und steinerner Hof, Biberschwanzdach, Marmorsäulen der Loggia, Turmhauben
	"SchlossPutz": [[0.60, 0.485, 0.34], [0.53, 0.42, 0.288], [0.33, 0.268, 0.195], {"fuge": 0.0, "korn": 0.25, "ton": 0.0, "neu": 0.0}],
	"SchlossRosa": [[0.65, 0.53, 0.42], [0.58, 0.46, 0.36], [0.35, 0.285, 0.23], {"fuge": 0.0, "korn": 0.25, "ton": 0.0, "neu": 0.0}],
	"SchlossWeiss": [[0.68, 0.655, 0.60], [0.61, 0.585, 0.53], [0.40, 0.38, 0.345], {"fuge": 0.0, "korn": 0.2, "ton": 0.0, "neu": 0.0}],
	"HofStein": [[0.64, 0.615, 0.555], [0.56, 0.535, 0.48], [0.32, 0.305, 0.28], {"fuge": 0.0, "korn": 0.35, "ton": 0.0, "neu": 0.0}],
	# Biberschwanzdoppeldeckung: Ziegel 18 cm breit, 15,5 cm sichtbare Reihen, jede Reihe um einen halben Ziegel versetzt
	"Biber": [[0.43, 0.142, 0.072], [0.31, 0.098, 0.052], [0.13, 0.058, 0.042], {"quader": [0.18, 0.155], "ziegel": 0.155, "fuge": 0.0, "ton": 0.30, "streu": 0.20, "kipp": 0.05, "neu": 0.0, "korn": 0.25, "rau": 0.82, "schar": 0.0, "wolken": 0.45, "fahnen": 0.06}],
	"Marmor": [[0.46, 0.50, 0.55], [0.33, 0.37, 0.42], [0.15, 0.165, 0.185], {"fuge": 0.0, "korn": 0.12, "ton": 0.0, "neu": 0.0, "rau": 0.38}],
	"Haubenblech": [[0.24, 0.25, 0.26], [0.165, 0.17, 0.18], [0.085, 0.088, 0.095], {"fuge": 0.0, "falz": 0.55, "korn": 0.12, "rau": 0.5, "metall": 0.3, "neu": 0.0}],
	"Kuppelblech": [[0.12, 0.135, 0.13], [0.073, 0.083, 0.082], [0.034, 0.037, 0.038], {"fuge": 0.0, "falz": 0.6, "korn": 0.15, "rau": 0.52, "metall": 0.3, "neu": 0.0}],
	"Bronze": [[0.14, 0.19, 0.155], [0.070, 0.092, 0.076], [0.030, 0.034, 0.030], {"fuge": 0.0, "korn": 0.2, "rau": 0.5, "metall": 0.35, "neu": 0.0}],
}


func _wetter_materialien(noise: Texture2D) -> void:
	var sh: Shader = load("res://shaders/landmark_stone.gdshader")
	for nm in WETTER:
		var w: Array = WETTER[nm]
		var m := ShaderMaterial.new()
		m.shader = sh
		m.set_shader_parameter("noise_tex", noise)
		m.set_shader_parameter("fleck_tex", TexLib.texture("concrete", "albedo"))
		m.set_shader_parameter("korn_tex", TexLib.texture("plaster_a", "normal"))
		m.set_shader_parameter("c_hell", Vector3(w[0][0], w[0][1], w[0][2]))
		m.set_shader_parameter("c_mittel", Vector3(w[1][0], w[1][1], w[1][2]))
		m.set_shader_parameter("c_dunkel", Vector3(w[2][0], w[2][1], w[2][2]))
		for k in w[3]:
			var v = w[3][k]
			m.set_shader_parameter(k, Vector2(v[0], v[1]) if v is Array else v)
		mats["2:" + String(nm)] = m
	# Fenster: Scheiben mit Spiegelbild, Vorhang und Raum dahinter
	for f in [["Glass", 0.0], ["GlassLit", 0.55]]:       # GlassLit: Foyerfenster, abends von innen beleuchtet
		var gl := ShaderMaterial.new()
		gl.shader = load("res://shaders/landmark_glas.gdshader")
		gl.set_shader_parameter("noise_tex", noise)
		gl.set_shader_parameter("licht", f[1])
		mats["2:" + String(f[0])] = gl
	# Laternen im Zwinger: klare Scheiben, dahinter elektrische Kerzen
	var lg := StandardMaterial3D.new()
	lg.albedo_color = Color(0.72, 0.78, 0.76, 0.20)
	lg.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	lg.cull_mode = BaseMaterial3D.CULL_DISABLED
	lg.roughness = 0.08
	lg.emission = Color(1.0, 0.72, 0.40)
	mats["2:LaternenGlas"] = lg
	var kz := StandardMaterial3D.new()
	kz.albedo_color = Color(0.82, 0.79, 0.72)
	kz.roughness = 0.35
	kz.emission = Color(1.0, 0.74, 0.42)
	mats["2:Kerze"] = kz
	var ks := StandardMaterial3D.new()
	ks.albedo_color = Color(0.42, 0.17, 0.10)
	ks.roughness = 0.6
	mats["2:Kerzenschaft"] = ks
	# Vergoldung: rau genug, dass sie auch ohne Spiegelung der Umgebung golden wirkt
	var gd := StandardMaterial3D.new()
	gd.albedo_color = Color(0.86, 0.60, 0.21)
	gd.metallic = 0.75
	gd.roughness = 0.34
	mats["2:Gold"] = gd
	for f in [["TafelGelb", Color(0.66, 0.47, 0.20), 0.35], ["TafelRot", Color(0.42, 0.14, 0.11), 0.35],
			# Marmorfelder in der Nische der Semperoper: grüner Grund, helle Rahmenfelder, grauvioletter Streifen
			["TafelGruen", Color(0.040, 0.085, 0.068), 0.30], ["TafelHell", Color(0.60, 0.45, 0.30), 0.40], ["TafelGrau", Color(0.33, 0.28, 0.30), 0.40],
			["TafelBlau", Color(0.05, 0.10, 0.27), 0.35], ["Zink", Color(0.40, 0.42, 0.43), 0.45], ["Porzellan", Color(0.88, 0.88, 0.86), 0.12],
			# Vorhänge im Festsaal der Zwingerpavillons. Das Glas davor ist im Farbton und in der Glätte schon enthalten
			["Vorhang", Color(0.50, 0.55, 0.55), 0.16]]:
		var tm := StandardMaterial3D.new()
		tm.albedo_color = f[1]
		tm.roughness = f[2]
		mats["2:" + String(f[0])] = tm
	# Glaskuppel der Kunstakademie: helles, leicht grünliches Mattglas, abends von innen beleuchtet
	var gk := StandardMaterial3D.new()
	gk.albedo_color = Color(0.40, 0.47, 0.48)
	gk.roughness = 0.16
	gk.metallic = 0.15
	gk.metallic_specular = 0.8
	gk.emission = Color(1.0, 0.82, 0.58)
	mats["2:GlasKuppel"] = gk
	# gemalte Flächen (tools/blender/landmarks/bilder.py), Maßstab über die UV: Mosaik und Uhr 0..1, Sgraffito in Metern
	for b in [["Mosaik", "oper_mosaik.png", 0.45], ["Sgraffito", "oper_sgraffito.png", 0.9], ["Uhr", "turmuhr.png", 0.45]]:
		var bp := TEX_DIR + String(b[1])
		if not ResourceLoader.exists(bp):
			continue
		var bm := StandardMaterial3D.new()
		bm.albedo_texture = load(bp)
		bm.roughness = b[2]
		if b[0] == "Sgraffito":
			bm.uv1_scale = Vector3(1.0 / 2.7, 1.0 / 1.75, 1.0)
		bm.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		# nachts im Licht der Bodenstrahler: gleichmäßiger schwacher Schein statt schwarzer Flächen
		bm.emission_texture = bm.albedo_texture
		bm.emission = Color(1.0, 0.86, 0.66)
		bm.emission_operator = BaseMaterial3D.EMISSION_OP_MULTIPLY
		mats["2:" + String(b[0])] = bm
	# Yenidze-Kuppel: tags dunkles Glas, nachts leuchtet die Zeichnung von innen
	var yk := StandardMaterial3D.new()
	yk.roughness = 0.42
	yk.metallic_specular = 0.3
	yk.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	if ResourceLoader.exists(TEX_DIR + "yenidze_kuppel.png"):
		yk.albedo_texture = load(TEX_DIR + "yenidze_kuppel.png")
		yk.emission_texture = load(TEX_DIR + "yenidze_kuppel_nacht.png")
	yk.emission = Color(1.0, 1.0, 1.0)
	yk.emission_operator = BaseMaterial3D.EMISSION_OP_MULTIPLY
	mats["2:YeKuppel"] = yk
	var yf := StandardMaterial3D.new()
	yf.roughness = 0.28
	yf.uv1_scale = Vector3(1.0 / 1.2, 1.0 / 1.2, 1.0)
	yf.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	if ResourceLoader.exists(TEX_DIR + "yenidze_fliesen.png"):
		yf.albedo_texture = load(TEX_DIR + "yenidze_fliesen.png")
	mats["2:YeFliese"] = yf
	# Schmuckfelder der Portale: glasierte Kacheln, Glasfenster und Mosaik in einem Bild
	if ResourceLoader.exists(TEX_DIR + "yenidze_portal.png"):
		var yp := StandardMaterial3D.new()
		yp.roughness = 0.34
		yp.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		yp.albedo_texture = load(TEX_DIR + "yenidze_portal.png")
		mats["2:YePortal"] = yp
	for f in [["YeKuppelDunkel", Color(0.030, 0.024, 0.020), 0.25], ["YeBlau", Color(0.045, 0.10, 0.30), 0.4]]:
		var ym := StandardMaterial3D.new()
		ym.albedo_color = f[1]
		ym.roughness = f[2]
		mats["2:" + String(f[0])] = ym
	for f in [["Frame", Color(0.24, 0.21, 0.18), 0.6], ["FrameWhite", Color(0.74, 0.72, 0.67), 0.5], ["Wood", Color(0.20, 0.15, 0.11), 0.55]]:
		var fm := StandardMaterial3D.new()
		fm.albedo_color = f[1]
		fm.roughness = f[2]
		mats["2:" + String(f[0])] = fm


func _schloss_materialien(noise: Texture2D) -> void:
	## Residenzschloss: eigene Bildtexturen (tools/blender/landmarks/schloss_bilder.py) und einfache Farben
	var sh: Shader = load("res://shaders/landmark_bild.gdshader")
	for b in [["SchlossSg", "schloss_sgraffito.png", 0.84], ["SchlossSchrift", "schloss_schrift.png", 0.9], ["SchlossFresko", "schloss_fresko.png", 0.95]]:
		var m := ShaderMaterial.new()
		m.shader = sh
		m.set_shader_parameter("noise_tex", noise)
		m.set_shader_parameter("bild", load(TEX_DIR + String(b[1])))
		m.set_shader_parameter("hell", b[2])
		mats["2:" + String(b[0])] = m
	# Dasselbe Reliefbild in Sandstein, hellem Hofstein und Kupfer
	for r in [["Relief", "Stone", 0.24], ["ReliefHell", "HofStein", 0.24], ["ReliefKupfer", "CopperGreen", 0.24]]:
		var w: Array = WETTER[r[1]]
		var m := ShaderMaterial.new()
		m.shader = sh
		m.set_shader_parameter("noise_tex", noise)
		m.set_shader_parameter("relief", true)
		m.set_shader_parameter("relief_tex", load(TEX_DIR + "schloss_relief.png"))
		m.set_shader_parameter("c_hell", Vector3(w[0][0], w[0][1], w[0][2]))
		m.set_shader_parameter("c_mittel", Vector3(w[1][0], w[1][1], w[1][2]))
		m.set_shader_parameter("c_dunkel", Vector3(w[2][0], w[2][1], w[2][2]))
		m.set_shader_parameter("jung", r[2])
		mats["2:" + String(r[0])] = m
	for f in [["FrameBraun", Color(0.36, 0.24, 0.20), 0.5, 0.0], ["FrameGruen", Color(0.20, 0.34, 0.30), 0.5, 0.0], ["Gruen", Color(0.20, 0.38, 0.32), 0.45, 0.0],
			["Eisen", Color(0.15, 0.15, 0.16), 0.5, 0.35], ["Eiche", Color(0.36, 0.23, 0.13), 0.55, 0.0], ["Stahl", Color(0.40, 0.42, 0.44), 0.4, 0.55]]:
		var fm := StandardMaterial3D.new()
		fm.albedo_color = f[1]
		fm.roughness = f[2]
		fm.metallic = f[3]
		mats["2:" + String(f[0])] = fm
	# Dächer der Höfe lassen Licht durch. Alphamischung wirft im Schattendurchgang keinen Schatten, der Hof bleibt darunter hell
	for g in [["Membran", Color(0.80, 0.84, 0.87, 0.62), 0.28], ["SchlossGlasdach", Color(0.22, 0.28, 0.31, 0.58), 0.08]]:
		var gm := StandardMaterial3D.new()
		gm.albedo_color = g[1]
		gm.roughness = g[2]
		gm.metallic_specular = 0.6
		gm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		gm.cull_mode = BaseMaterial3D.CULL_DISABLED
		mats["2:" + String(g[0])] = gm


func _hof_materialien(noise: Texture2D) -> void:
	## Zwingerhof und Großer Schlosshof: Boden, Beete, Wasser
	var sh: Shader = load("res://shaders/landmark_boden.gdshader")
	# Name, Textur, Farbe (linear), mittlere Leuchtdichte der Textur, Kachel in Metern, Farbanteil der Textur, Rauheit, zweite Lage,
	# Härte (Pfützen), nächtliches Streulicht der angestrahlten Wände
	for b in [["Splitt", "gravel", Vector3(0.265, 0.158, 0.112), 0.217, 1.3, 0.12, 0.96, 0.5, 0.35, 0.0], ["Platten", "paving_sandstone", Vector3(0.232, 0.214, 0.186), 0.337, 4.8, 0.32, 0.86, 0.0, 1.0, 0.0],
			["Rasengrund", "grass", Vector3(0.070, 0.098, 0.030), 0.196, 2.2, 0.2, 0.95, 0.5, 0.0, 0.0],
			# Böschung vor dem Semperbau, nur falls das Material der Rasenfelder fehlt (siehe unten)
			["RasenHang", "grass", Vector3(0.056, 0.082, 0.026), 0.196, 2.0, 0.75, 0.95, 0.5, 0.0, 0.0],
			# Wegekreuz im Zwingerhof: glatte graubeige Decke, so hell wie der Splitt daneben. Rundbeete: heller Splitt
			["HofSplitt", "gravel", Vector3(0.265, 0.158, 0.112), 0.217, 1.3, 0.12, 0.96, 0.5, 0.35, 0.26], ["HofVorplatz", "paving_sandstone", Vector3(0.232, 0.214, 0.186), 0.337, 4.8, 0.32, 0.86, 0.0, 1.0, 0.26],
			["HofWeg", "gravel", Vector3(0.225, 0.176, 0.145), 0.217, 0.55, 0.06, 0.92, 0.5, 0.8, 0.26], ["SplittHell", "gravel", Vector3(0.40, 0.33, 0.235), 0.217, 0.9, 0.1, 0.95, 0.5, 0.1, 0.0],
			["HofPlatten", "paving_sandstone", Vector3(0.170, 0.147, 0.120), 0.337, 4.8, 0.45, 0.88, 0.0, 1.0, 0.20], ["HofAsphalt", "asphalt_worn", Vector3(0.098, 0.097, 0.095), 0.063, 3.0, 0.3, 0.92, 0.5, 1.0, 0.20]]:
		var m := ShaderMaterial.new()
		m.shader = sh
		m.set_shader_parameter("noise_tex", noise)
		m.set_shader_parameter("struktur", TexLib.texture(b[1], "albedo"))
		m.set_shader_parameter("normalen", TexLib.texture(b[1], "normal"))
		m.set_shader_parameter("farbe", b[2])
		m.set_shader_parameter("mittel", b[3])
		m.set_shader_parameter("kachel", b[4])
		m.set_shader_parameter("buntheit", b[5])
		m.set_shader_parameter("rau", b[6])
		m.set_shader_parameter("zweit", b[7])
		m.set_shader_parameter("hart", b[8])
		m.set_shader_parameter("streulicht", b[9])
		if String(b[0]) in ["HofSplitt", "HofVorplatz", "HofWeg"]:
			m.set_shader_parameter("flut_farbe", ABEND_ZWINGER)
		if b[0] == "HofWeg":
			m.set_shader_parameter("relief", 0.25)      # festgetretene Decke, das Korn zeichnet kaum
		mats["2:" + String(b[0])] = m
	for w in [["Beckenwasser", "landmark_wasser"], ["Fontaene", "landmark_fontaene"]]:
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/%s.gdshader" % w[1])
		m.set_shader_parameter("noise_tex", noise)
		mats["2:" + String(w[0])] = m
	# Die Böschung bekommt dasselbe Material wie die Rasenfelder daneben (ground_cover.gd, _add_hof), sonst weicht sie bei jeder Änderung
	# der Rasenfarbe wieder ab. Die Texturfelder liegen schon im Speicher: Das Gelände einer Kachel entsteht vor ihren Wahrzeichen
	var boden: Dictionary = Terrain._arrays_cache.get("a", {})
	if boden.get("albedo") != null and boden.get("rh") != null:
		var weiss := Image.create_empty(1, 1, false, Image.FORMAT_R8)
		weiss.fill(Color.WHITE)
		var rm := ShaderMaterial.new()
		rm.shader = load("res://shaders/rasenfeld.gdshader")
		rm.set_shader_parameter("albedo_arr", boden["albedo"])
		rm.set_shader_parameter("rh_arr", boden["rh"])
		rm.set_shader_parameter("noise_tex", noise)
		rm.set_shader_parameter("feld_tex", ImageTexture.create_from_image(weiss))      # Maske überall offen
		mats["2:RasenHang"] = rm
	# Kanten der Beete und Ornamentbänder: verwitterter Klinker. Dunkle Erde stand aus Augenhöhe als schwarzer Strich im Gras
	for f in [["Beeterde", Color(0.47, 0.36, 0.28), 0.95]]:
		var fm := StandardMaterial3D.new()
		fm.albedo_color = f[1]
		fm.roughness = f[2]
		mats["2:" + String(f[0])] = fm


func _trimesh_body(root: Node3D, kind: String) -> void:
	var faces := PackedVector3Array()
	var stack: Array = [[root, root.transform]]
	while not stack.is_empty():
		var it: Array = stack.pop_back()
		var n: Node = it[0]
		var xf: Transform3D = it[1]
		for c in n.get_children():
			if c is Node3D:
				stack.append([c, xf * (c as Node3D).transform])
		if n is MeshInstance3D and (n as MeshInstance3D).mesh != null:
			var f := Ladetakt.flaechen((n as MeshInstance3D).mesh)
			for i in f.size():
				f[i] = xf * f[i]
			faces.append_array(f)
	if faces.is_empty():
		return
	var body := StaticBody3D.new()
	body.collision_layer = 1
	body.set_meta("kind", kind)
	var cs := CollisionShape3D.new()
	var sh := ConcavePolygonShape3D.new()
	sh.backface_collision = true
	sh.set_faces(faces)
	cs.shape = sh
	body.add_child(cs)
	add_child(body)


func _clip_to_box(root: Node3D, kb: Array) -> void:
	## Behält nur Dreiecke, deren Schwerpunkt (Weltkoordinaten x/z) in kb = [x0, x1, z0, z1] liegt.
	var stack: Array = [[root, root.transform]]
	while not stack.is_empty():
		var it: Array = stack.pop_back()
		var n: Node = it[0]
		var xf: Transform3D = it[1]
		for c in n.get_children():
			if c is Node3D:
				stack.append([c, xf * (c as Node3D).transform])
		if not (n is MeshInstance3D):
			continue
		var mi := n as MeshInstance3D
		var src := mi.mesh
		if src == null:
			continue
		var dst := ArrayMesh.new()
		for si in src.get_surface_count():
			var arr := src.surface_get_arrays(si)
			var verts: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
			var idx: PackedInt32Array = arr[Mesh.ARRAY_INDEX] if arr[Mesh.ARRAY_INDEX] != null else PackedInt32Array()
			if idx.is_empty():
				idx.resize(verts.size())
				for k in verts.size():
					idx[k] = k
			var keep := PackedInt32Array()
			for t in range(0, idx.size() - 2, 3):
				var cpos := xf * ((verts[idx[t]] + verts[idx[t + 1]] + verts[idx[t + 2]]) / 3.0)
				if cpos.x >= kb[0] and cpos.x <= kb[1] and cpos.z >= kb[2] and cpos.z <= kb[3]:
					keep.append_array([idx[t], idx[t + 1], idx[t + 2]])
			if keep.is_empty():
				continue
			arr[Mesh.ARRAY_INDEX] = keep
			dst.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
			Ladetakt.netz(arr)
			dst.surface_set_material(dst.get_surface_count() - 1, src.surface_get_material(si))
		mi.mesh = dst


static var _shared_mats := {}
static var _shared_lock := Mutex.new()


func _make_materials(noise: Texture2D) -> void:
	# Materialien sind für alle Kacheln gleich -> einmal bauen und teilen
	_shared_lock.lock()
	var have := not _shared_mats.is_empty()
	if have:
		mats = _shared_mats
	_shared_lock.unlock()
	if have:
		return
	_build_materials()
	_wetter_materialien(noise)
	_schloss_materialien(noise)
	_hof_materialien(noise)
	_shared_lock.lock()
	if _shared_mats.is_empty():
		_shared_mats = mats
		_night_last = -1.0        # bei Nachtstart waren die Materialien noch nicht da: Anstrahlung neu setzen
	mats = _shared_mats
	_shared_lock.unlock()


static func freigeben() -> void:
	## Statische Vorräte leeren, bevor die Engine herunterfährt (Aufruf in main.gd, _release_statics)
	_shared_mats.clear()
	_figuren_netze.clear()
	_figuren_karten.clear()
	_figuren_teil.clear()
	_figuren_geladen = false


static var _night_last := -1.0


static func set_night(v: float) -> void:
	## Wahrzeichen werden nachts angestrahlt: Stein und Putz leuchten warm (wie von Strahlern am Boden), stufenlos
	## mit der Dämmerung. Ab 1 Uhr nachts wird die Anstrahlung abgeschaltet (wie in echt).
	var late := Timetable.hours >= 1.0 and Timetable.hours < 5.0
	var k := clampf(v, 0.0, 1.0) * (0.0 if late else 1.0)
	if absf(k - _night_last) < 0.02:
		return
	# Der Hauptfaden wartet nie auf den Kachelbau: Ist der Vorrat gerade belegt, folgt die Anstrahlung im nächsten Bild
	if not _shared_lock.try_lock():
		return
	_night_last = k
	for nm in _shared_mats.keys():
		if _shared_mats[nm] is ShaderMaterial:
			(_shared_mats[nm] as ShaderMaterial).set_shader_parameter("flut", k)
			continue
		if nm in ["2:Mosaik", "2:Uhr", "2:Sgraffito"]:
			var bl: StandardMaterial3D = _shared_mats[nm]
			bl.emission_enabled = k > 0.03
			bl.emission_energy_multiplier = 0.10 * k
			continue
		if nm == "2:YeKuppel":
			var yk: StandardMaterial3D = _shared_mats[nm]
			yk.emission_enabled = k > 0.03
			yk.emission_energy_multiplier = 0.30 * k
			continue
		if nm == "2:GlasKuppel":
			var ku: StandardMaterial3D = _shared_mats[nm]
			ku.emission_enabled = k > 0.03
			ku.emission_energy_multiplier = 0.10 * k
			continue
		if nm in ["2:Kerze", "2:LaternenGlas"]:
			var lm: StandardMaterial3D = _shared_mats[nm]
			lm.emission_enabled = k > 0.03
			lm.emission_energy_multiplier = (2.4 if nm == "2:Kerze" else 0.12) * k
			continue
		if String(nm).begins_with("Sandstone") or nm == "Plaster":
			var m: StandardMaterial3D = _shared_mats[nm]
			m.emission_enabled = k > 0.03
			if k > 0.03:
				var ec := Color(1.0, 0.80, 0.52) * m.albedo_color
				var emax := maxf(ec.r, 1.0)             # aufgehellte Modelle nicht stärker anstrahlen als die übrigen
				m.emission = Color(ec.r / emax, ec.g / emax, ec.b / emax)
				m.emission_texture = m.albedo_texture
				m.emission_energy_multiplier = 0.035 * k      # Nachtbelichtung ist sehr empfindlich: wenig genügt
	_shared_lock.unlock()


func _build_materials() -> void:
	var st_tex := TexLib.texture("sandstone", "albedo")
	var st_n := TexLib.texture("sandstone", "normal")
	var sc := 1.0 / TexLib.tile_size("sandstone")

	var sandstone := StandardMaterial3D.new()
	sandstone.albedo_texture = st_tex
	sandstone.normal_enabled = true
	sandstone.normal_texture = st_n
	sandstone.vertex_color_use_as_albedo = true
	sandstone.albedo_color = Color(0.82, 0.78, 0.72)
	sandstone.uv1_triplanar = true
	sandstone.uv1_world_triplanar = true
	sandstone.uv1_scale = Vector3(sc, sc, sc)
	sandstone.roughness = 0.9
	mats["Sandstone"] = sandstone

	var dark := sandstone.duplicate() as StandardMaterial3D
	dark.albedo_color = Color(0.5, 0.47, 0.43)
	mats["SandstoneDark"] = dark

	var pl := StandardMaterial3D.new()
	pl.albedo_texture = TexLib.texture("plaster_a", "albedo")
	pl.normal_enabled = true
	pl.normal_texture = TexLib.texture("plaster_a", "normal")
	pl.vertex_color_use_as_albedo = true
	pl.albedo_color = Color(0.9, 0.86, 0.76)
	pl.uv1_triplanar = true
	pl.uv1_world_triplanar = true
	var pc := 1.0 / TexLib.tile_size("plaster_a")
	pl.uv1_scale = Vector3(pc, pc, pc)
	pl.roughness = 0.9
	mats["Plaster"] = pl

	var glass := StandardMaterial3D.new()
	glass.albedo_color = Color(0.03, 0.045, 0.06)
	glass.roughness = 0.06
	glass.metallic = 0.3
	glass.metallic_specular = 0.9
	mats["Glass"] = glass

	var gold := StandardMaterial3D.new()
	gold.albedo_color = Color(0.9, 0.7, 0.25)
	gold.metallic = 1.0
	gold.roughness = 0.28
	mats["Gold"] = gold

	var copper := StandardMaterial3D.new()
	copper.albedo_color = Color(0.32, 0.55, 0.47)
	copper.metallic = 0.35
	copper.roughness = 0.55
	mats["CopperGreen"] = copper

	var slate := StandardMaterial3D.new()
	slate.albedo_color = Color(0.17, 0.18, 0.2)
	slate.roughness = 0.65
	mats["Slate"] = slate


func _apply_materials(root: Node, gain := 1.0) -> void:
	## gain: Helligkeitsfaktor für den Sandstein dieses Modells (die Modelle tragen unterschiedlich dunkle
	## Vertexfarben; ohne Ausgleich wirken Frauenkirche und Semperoper dunkelbraun statt sandsteinhell)
	var stack: Array = [root]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		for c in n.get_children():
			stack.append(c)
		if n is MeshInstance3D:
			var mi := n as MeshInstance3D
			mi.visibility_range_end = 2500.0
			for i in mi.mesh.get_surface_count():
				var m := mi.mesh.surface_get_material(i)
				if m == null:
					continue
				var nm := String(m.resource_name)
				if mats.has(nm):
					var mm: Material = mats[nm]
					if gain != 1.0 and nm == "Sandstone":
						var gk := "Sandstone@%.2f" % gain
						_shared_lock.lock()
						if not mats.has(gk):
							var d := (mm as StandardMaterial3D).duplicate() as StandardMaterial3D
							d.albedo_color = Color(d.albedo_color.r * gain * 0.94, d.albedo_color.g * gain * 0.96, d.albedo_color.b * gain * 1.08)
							mats[gk] = d
						mm = mats[gk]
						_shared_lock.unlock()
					mi.set_surface_override_material(i, mm)
