class_name Postplatz
extends Node3D
## Postplatz: Käseglocke, Postmeilensäule, Haus Postplatz und die Haltestellenanlage mit Pylonen und Glasdächern.
##
## Aufruf in tile.gd vor den Gebäuden: Die ersetzten Häuser der Karte entfallen (WEG), ebenso Wartehallen, Masten und Laternen
## unter den Glasdächern (_raeumen). Jedes Modell bringt seine Kollision mit.
## Modelle: tools/blender/postplatz, Knoten <teil>_nah, _mittel, _fern und _kollision. Werkstoffe werden am Namen erkannt.

const WERKSTOFF_VORRAT := preload("res://scripts/werkstoff_vorrat.gd")
const DIR := "res://assets/models/postplatz/"
const KACHEL := Vector2i(410, 5656)

## ort: Nullpunkt des Modells. boden: Höhe aus dem Gelände nehmen, sonst gilt ort.y. nah, mittel, weit: Entfernungen der Stufen in Metern
const LISTE := [
	{"datei": "kaeseglocke", "ort": Vector3(180.34, 0.0, -71.6), "boden": true, "nah": 55.0, "mittel": 170.0, "weit": 1400.0},
	{"datei": "schirme", "ort": Vector3(180.34, 0.0, -71.6), "boden": true, "nah": 45.0, "mittel": 120.0, "weit": 700.0},
	{"datei": "postsaeule", "ort": Vector3(-57.3, 0.0, -30.6), "boden": true, "nah": 22.0, "mittel": 80.0, "weit": 600.0},
	{"datei": "haltestelle", "ort": Vector3(229.5, 0.0, -36.7), "boden": false, "nah": 95.0, "mittel": 260.0, "weit": 2600.0},
	{"datei": "haus_postplatz", "ort": Vector3(190.0, 0.0, 3.0), "boden": false, "nah": 90.0, "mittel": 260.0, "weit": 4000.0},
	{"datei": "annenhoefe", "ort": Vector3(-34.0, 0.0, -108.0), "boden": false, "nah": 85.0, "mittel": 260.0, "weit": 4000.0},
	{"datei": "kopfbau", "ort": Vector3(-36.0, 0.0, -29.0), "boden": false, "nah": 90.0, "mittel": 260.0, "weit": 4000.0},
	{"datei": "arkadenhaus", "ort": Vector3(30.0, 0.0, -20.0), "boden": false, "nah": 85.0, "mittel": 260.0, "weit": 4000.0},
	{"datei": "forum", "ort": Vector3(74.0, 0.0, -74.0), "boden": false, "nah": 85.0, "mittel": 260.0, "weit": 4000.0},
	{"datei": "brunnen", "ort": Vector3(157.2, 0.0, -112.0), "boden": true, "nah": 40.0, "mittel": 120.0, "weit": 900.0},
]
## Häuser der Karte, die ein Modell ersetzt, als Anfang ihrer Kennung: Käseglocke (Klotz ohne Dach), Haus Postplatz (weiße Lochfassade
## mit Balkonen), Annenhöfe (Glasfassade statt Klinker), vom Block an der Hertha-Lindner-Straße nur der Riegel auf Stützen und der Erker,
## Arkadenhaus (beige Lochfassade ohne Arkade), Zwinger-Forum (Plattenbauwand)
const WEG := {
	"kaeseglocke": ["DESNATPU1000DDpy"], "haus_postplatz": ["DESNATP1gB0001Ik"], "annenhoefe": ["DESNATP1gB0001Jg"],
	"kopfbau": ["DESNATPU1000Eoro_7", "DESNATPU1000Eoro_9"], "arkadenhaus": ["DESNATP1gB0001Hg"], "forum": ["DESNATP19o0005XM"],
}
## Glasdächer der Bahnsteige: Punkt auf der Mittellinie, Richtung, Anfang und Ende längs, halbe Breite. Darunter entfällt, was die Karte dort
## aufstellt und was am Ort an den Rahmen hängt: Wartehallen, Fahrleitungsmasten, Laternen
const BAHNSTEIGE := [
	[Vector2(280.34, -31.46), Vector2(0.9744, 0.2249), -15.0, 64.5, 8.2],
	[Vector2(230.65, 0.51), Vector2(0.2119, 0.9773), -0.4, 91.8, 8.2],
]
const PYLONE := [Vector2(229.5, -36.7), Vector2(211.9, -54.6)]

# Verwitternde Oberflächen (shaders/landmark_stone.gdshader): Farben linear als [hell, mittel, dunkel], dazu abweichende Parameter
const STEIN := {
	"Glockenputz": [[0.650, 0.590, 0.465], [0.605, 0.548, 0.430], [0.410, 0.370, 0.290], {"fuge": 0.0, "korn": 0.35, "ton": 0.0, "neu": 0.0, "wolken": 0.25, "fahnen": 0.06}],
	"Glockenblech": [[0.150, 0.145, 0.126], [0.108, 0.104, 0.091], [0.052, 0.050, 0.046], {"fuge": 0.0, "korn": 0.15, "rau": 0.52, "metall": 0.25, "neu": 0.0, "fahnen": 0.16}],
	"Glockenstufe": [[0.330, 0.318, 0.295], [0.255, 0.245, 0.226], [0.130, 0.125, 0.115], {"fuge": 0.0, "ton": 0.0, "korn": 0.6, "neu": 0.0, "schar": 0.0}],
	"Saeulenstein": [[0.560, 0.470, 0.325], [0.500, 0.418, 0.285], [0.345, 0.290, 0.205], {"fuge": 0.0, "korn": 0.4, "ton": 0.0, "neu": 0.0, "wolken": 0.5, "fahnen": 0.10}],
	"Bordgranit": [[0.300, 0.292, 0.280], [0.235, 0.229, 0.219], [0.125, 0.121, 0.115], {"fuge": 0.008, "quader": Vector2(1.0, 4.0), "ton": 0.10, "korn": 0.6, "neu": 0.0, "schar": 0.0}],
	"Hausklinker": [[0.500, 0.452, 0.378], [0.405, 0.362, 0.300], [0.215, 0.192, 0.162], {"fuge": 0.006, "bosse": 0.003, "quader": Vector2(0.49, 0.071), "ton": 0.30, "streu": 0.10, "rau": 0.90, "neu": 0.0, "ruhe": 1.0, "schar": 0.0, "wolken": 0.3, "fahnen": 0.06}],
	"Hausdach": [[0.180, 0.176, 0.168], [0.135, 0.132, 0.126], [0.075, 0.073, 0.070], {"fuge": 0.0, "korn": 0.7, "ton": 0.0, "neu": 0.0, "schar": 0.0}],
	"Klinkerrotbraun": [[0.215, 0.105, 0.075], [0.160, 0.074, 0.054], [0.080, 0.040, 0.032], {"fuge": 0.006, "bosse": 0.003, "quader": Vector2(0.25, 0.077), "ton": 0.32, "streu": 0.12, "rau": 0.90, "neu": 0.0, "ruhe": 1.0, "schar": 0.0, "wolken": 0.3, "fahnen": 0.05}],
	"Sichtbeton": [[0.400, 0.390, 0.365], [0.370, 0.360, 0.336], [0.290, 0.282, 0.262], {"fuge": 0.0, "korn": 0.2, "ton": 0.0, "neu": 0.0, "schar": 0.0, "wolken": 0.3, "fahnen": 0.05}],
	"Dachputz": [[0.640, 0.630, 0.605], [0.570, 0.560, 0.535], [0.330, 0.322, 0.305], {"fuge": 0.0, "korn": 0.3, "ton": 0.0, "neu": 0.0, "schar": 0.0, "wolken": 0.3, "fahnen": 0.06}],
	"Travertin": [[0.620, 0.585, 0.520], [0.520, 0.485, 0.425], [0.280, 0.258, 0.222], {"fuge": 0.005, "quader": Vector2(1.05, 0.48), "korn": 0.7, "ton": 0.16, "streu": 0.06, "neu": 0.0, "schar": 0.0, "wolken": 0.5, "fahnen": 0.06}],
	"Rasterstein": [[0.540, 0.520, 0.475], [0.450, 0.432, 0.392], [0.240, 0.228, 0.206], {"fuge": 0.005, "quader": Vector2(3.30, 1.62), "korn": 0.4, "ton": 0.05, "streu": 0.04, "neu": 0.0, "schar": 0.0, "wolken": 0.4, "fahnen": 0.06}],
	"Forumstein": [[0.600, 0.545, 0.450], [0.505, 0.456, 0.372], [0.265, 0.238, 0.194], {"fuge": 0.005, "quader": Vector2(1.21, 0.555), "korn": 0.5, "ton": 0.07, "streu": 0.05, "neu": 0.0, "schar": 0.0, "wolken": 0.4, "fahnen": 0.06}],
	"Forumsockel": [[0.265, 0.245, 0.215], [0.215, 0.198, 0.173], [0.110, 0.101, 0.088], {"fuge": 0.005, "quader": Vector2(1.21, 0.80), "korn": 0.5, "ton": 0.07, "streu": 0.05, "neu": 0.0, "schar": 0.0, "wolken": 0.4, "fahnen": 0.06}],
	"Beckenstein": [[0.120, 0.124, 0.130], [0.085, 0.088, 0.093], [0.045, 0.047, 0.050], {"fuge": 0.0, "korn": 0.5, "ton": 0.0, "neu": 0.0, "schar": 0.0, "rau": 0.75}],
	"Beckenplatten": [[0.330, 0.325, 0.315], [0.265, 0.260, 0.250], [0.140, 0.138, 0.133], {"fuge": 0.006, "quader": Vector2(1.5, 0.75), "korn": 0.5, "ton": 0.10, "neu": 0.0, "schar": 0.0}],
	"Beckenmauer": [[0.560, 0.480, 0.340], [0.470, 0.398, 0.280], [0.220, 0.188, 0.140], {"fuge": 0.006, "quader": Vector2(1.6, 0.43), "korn": 0.5, "ton": 0.10, "neu": 0.0}],
	"Pylonblech": [[0.330, 0.335, 0.340], [0.275, 0.280, 0.285], [0.170, 0.173, 0.176], {"fuge": 0.004, "quader": Vector2(2.44, 3.0), "korn": 0.12, "ton": 0.05, "rau": 0.55, "metall": 0.15, "neu": 0.0, "schar": 0.0, "wolken": 0.3, "fahnen": 0.08}],
}
# glatte Werkstoffe: [Farbe linear, Rauheit, Metall]
const GLATT := {
	"Glockenrahmen": [Color(0.640, 0.630, 0.590), 0.42, 0.0], "Glockeneisen": [Color(0.030, 0.031, 0.033), 0.5, 0.3], "Glockenblende": [Color(0.300, 0.285, 0.240), 0.7, 0.0],
	"Uhrschwarz": [Color(0.015, 0.015, 0.016), 0.5, 0.0], "Schacht": [Color(0.030, 0.029, 0.027), 0.9, 0.0],
	"Dachstahl": [Color(0.052, 0.056, 0.064), 0.45, 0.25], "Dachseil": [Color(0.150, 0.155, 0.160), 0.4, 0.6], "Pylonstahl": [Color(0.075, 0.080, 0.090), 0.45, 0.25], "Banksitz": [Color(0.260, 0.265, 0.270), 0.4, 0.5],
	"Gold": [Color(0.720, 0.440, 0.100), 0.32, 0.75], "Kronrot": [Color(0.200, 0.015, 0.025), 0.6, 0.0], "Krongruen": [Color(0.012, 0.150, 0.055), 0.45, 0.0],
	"Hausrahmen": [Color(0.040, 0.041, 0.044), 0.45, 0.2], "Hausmetall": [Color(0.110, 0.108, 0.104), 0.5, 0.3],
	"Kuebel": [Color(0.190, 0.190, 0.185), 0.8, 0.0], "Geflecht": [Color(0.160, 0.095, 0.050), 0.75, 0.0], "Tischplatte": [Color(0.300, 0.290, 0.270), 0.5, 0.0], "Laubkuebel": [Color(0.055, 0.115, 0.030), 0.7, 0.0],
	"Fensteralu": [Color(0.300, 0.305, 0.310), 0.4, 0.5], "Bronzerahmen": [Color(0.210, 0.142, 0.060), 0.42, 0.55], "Bogenrot": [Color(0.300, 0.035, 0.060), 0.7, 0.0],
	"Pollereisen": [Color(0.020, 0.022, 0.026), 0.42, 0.3], "Tafelstahl": [Color(0.330, 0.340, 0.350), 0.35, 0.7],
}
# Leuchtende Flächen: [Farbe am Tag linear, Lichtfarbe, Stärke bei Nacht]. COLOR.a trägt das gebackene Raumlicht
const LICHT := {
	"Glockeinnen": [Vector3(0.560, 0.520, 0.430), Vector3(1.0, 0.80, 0.55), 0.75], "Glockenboden": [Vector3(0.150, 0.125, 0.100), Vector3(1.0, 0.80, 0.55), 0.85],
	"Glockenholz": [Vector3(0.190, 0.105, 0.052), Vector3(1.0, 0.80, 0.55), 0.95], "Glockenlampe": [Vector3(0.600, 0.580, 0.520), Vector3(1.0, 0.80, 0.55), 3.2],
	"Uhrglas": [Vector3(0.480, 0.480, 0.450), Vector3(1.0, 0.86, 0.66), 1.6], "Pylonlicht": [Vector3(0.560, 0.575, 0.580), Vector3(1.0, 0.95, 0.86), 1.1],
	"Schirmtuch": [Vector3(0.620, 0.610, 0.580), Vector3(1.0, 0.82, 0.60), 0.10],
	"Dachlicht": [Vector3(0.500, 0.500, 0.490), Vector3(1.0, 0.90, 0.74), 3.0], "Aushang": [Vector3(0.520, 0.530, 0.530), Vector3(0.90, 0.96, 1.0), 0.3],
}
const LICHT_CODE := """shader_type spatial;
render_mode cull_disabled;
global uniform float night;
global uniform float wetness;
uniform vec3 farbe = vec3(0.5);
uniform vec3 licht = vec3(1.0);
uniform float kraft = 1.0;
void fragment() {
	ALBEDO = farbe;
	ROUGHNESS = 0.6;
	AO = COLOR.r;
	// Am Tag brennt innen nur wenig Licht, sonst wirkten die Räume hinter den Scheiben schwarz
	EMISSION = licht * farbe * kraft * COLOR.a * mix(0.10, 1.6, night);
}
"""
## Flächen, deren COLOR.a kein Raumlicht trägt (0 im Netz), leuchten im Ganzen
const GANZ := ["Uhrglas", "Pylonlicht", "Dachlicht", "Aushang"]

var _tile: Tile              # bis die Schwellen im Rasengleis ausgeblendet sind

static var _mats := {}
static var _schloss := Mutex.new()
static var _stand := -1.0


static func einbauen(tile: Tile, noise: Texture2D) -> void:
	if Vector2i(tile.e_km, tile.n_km) != KACHEL:
		return
	werkstoffe(noise)
	var modul := Postplatz.new()
	modul.name = "Postplatz"
	for e: Dictionary in LISTE:
		if World.quitting:
			break
		var pfad: String = DIR + e["datei"] + ".glb"
		var szene := (load(pfad) as PackedScene) if ResourceLoader.exists(pfad) else null
		if szene == null:
			push_warning("Postplatz: %s fehlt" % e["datei"])
			continue
		var ort: Vector3 = e["ort"]
		if e["boden"]:
			ort.y = tile.terrain.height_at(ort.x, ort.z)
		var root := szene.instantiate()
		modul._setzen(root, ort, e)
		root.free()
		if WEG.has(e["datei"]):
			var weg: Array = WEG[e["datei"]]
			var bleibt := func(id: String) -> bool: return not weg.any(func(w: String) -> bool: return id.begins_with(w))
			tile.city["buildings"] = (tile.city["buildings"] as Array).filter(func(b: Dictionary) -> bool: return bleibt.call(String(b.get("id", ""))))
			var life: Dictionary = tile.city.get("life", {})         # Ladenschilder des alten Hauses säßen vor der neuen Wand
			life["shops"] = (life.get("shops", []) as Array).filter(func(l: Array) -> bool: return bleibt.call(String(l[0])))
		if e["datei"] == "haltestelle":
			_raeumen(tile)
			_bahnsteige_heben(tile)
	PostplatzFreiberger.einbauen(tile)
	PostplatzFreiberger.borde(tile.terrain, modul, _mats["Bordgranit"])
	modul._tile = tile
	tile._mods.append(modul)


static func _unter_dach(x: float, z: float) -> bool:
	var p := Vector2(x, z)
	for b: Array in BAHNSTEIGE:
		var d: Vector2 = b[1]
		var v: Vector2 = p - (b[0] as Vector2)
		var s := v.dot(d)
		if s > b[2] and s < b[3] and absf(d.cross(v)) < b[4]:
			return true
	return PYLONE.any(func(m: Vector2) -> bool: return m.distance_to(p) < 3.0)


static func _bahnsteige_heben(tile: Tile) -> void:
	## Der Belag der Bahnsteige spannt sich zwischen den Randpunkten der Karte, das Pflaster darunter ist gewölbt und stieß bis 6 cm hindurch.
	## Jeden Randpunkt so weit heben, dass der Boden unter den angrenzenden Dreiecken 2 cm tiefer liegt. stops.gd liest die Höhen danach
	for b: Dictionary in (tile.city.get("stops", {}) as Dictionary).get("platforms", []):
		var pts: Array = b["pts"]
		var mitte := Vector2.ZERO
		for p: Array in pts:
			mitte += Vector2(p[0], p[1]) / pts.size()
		if not _unter_dach(mitte.x, mitte.y):
			continue
		var heben := PackedFloat32Array()
		heben.resize(pts.size())
		var tris: Array = b["tris"]
		for i in range(0, tris.size() - 2, 3):
			var e := [int(tris[i]), int(tris[i + 1]), int(tris[i + 2])]
			var v: Array[Vector3] = []
			for k: int in e:
				v.append(Vector3(pts[k][0], pts[k][2], pts[k][1]))
			var n := clampi(ceili(maxf(v[0].distance_to(v[1]), maxf(v[1].distance_to(v[2]), v[2].distance_to(v[0]))) / 0.5), 1, 16)
			var hoch := 0.0
			for j in n + 1:
				for k in n + 1 - j:
					var q := v[0] + (v[1] - v[0]) * (float(j) / n) + (v[2] - v[0]) * (float(k) / n)
					hoch = maxf(hoch, tile.terrain.height_at(q.x, q.z) + 0.02 - q.y)
			for k: int in e:
				heben[k] = maxf(heben[k], minf(hoch, 0.15))
		for i in pts.size():
			pts[i][2] = float(pts[i][2]) + heben[i]


static func _raeumen(tile: Tile) -> void:
	var city: Dictionary = tile.city
	var halt: Dictionary = city.get("stops", {})
	halt["shelters"] = (halt.get("shelters", []) as Array).filter(func(h: Array) -> bool: return not _unter_dach(h[1], h[2]))
	for k: String in ["tram_poles", "tram_poles0", "lamps", "lamps0"]:
		if city.has(k):
			city[k] = (city[k] as Array).filter(func(m: Array) -> bool: return not _unter_dach(m[0], m[1]))
	var life: Dictionary = city.get("life", {})
	life["furniture"] = (life.get("furniture", []) as Array).filter(func(m: Array) -> bool:
		return not (String(m[0]) in ["bus_stop", "stop_pole"] and _unter_dach(m[1], m[2])))


func _setzen(root: Node, ort: Vector3, e: Dictionary) -> void:
	var teile := {}          # Teil -> {Stufe: Netz}
	for n in root.find_children("*", "MeshInstance3D", true, false):
		var k := String(n.name).rsplit("_", true, 1)
		if not teile.has(k[0]):
			teile[k[0]] = {}
		teile[k[0]][k[1]] = (n as MeshInstance3D).mesh
	for t: String in teile:
		var netze: Dictionary = teile[t]
		# Gemeinsame Hülle: visibility_range misst ab deren Mitte, so wechseln alle Stufen bei derselben Entfernung
		var huelle: AABB = (netze["nah"] as Mesh).get_aabb().merge((netze["mittel"] as Mesh).get_aabb()).merge((netze["fern"] as Mesh).get_aabb())
		for s: Array in [["nah", 0.0, e["nah"]], ["mittel", e["nah"], e["mittel"]], ["fern", e["mittel"], e["weit"]]]:
			var mi := MeshInstance3D.new()
			mi.name = "%s_%s" % [t, s[0]]
			mi.mesh = netze[s[0]]
			mi.position = ort
			mi.custom_aabb = huelle
			mi.visibility_range_begin = s[1]
			mi.visibility_range_end = s[2]
			mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			for i in mi.mesh.get_surface_count():
				var m := mi.mesh.surface_get_material(i)
				var nm := String(m.resource_name) if m != null else ""
				if _mats.has(nm):
					mi.set_surface_override_material(i, _mats[nm])
				else:
					push_warning("Postplatz: Werkstoff fehlt: %s" % nm)
			add_child(mi)
		var body := StaticBody3D.new()
		body.name = t + "_koerper"
		body.position = ort
		body.collision_layer = 1
		body.set_meta("kind", "landmark")
		var cs := CollisionShape3D.new()
		var sh := ConcavePolygonShape3D.new()
		sh.backface_collision = true
		sh.set_faces(Ladetakt.flaechen(netze["kollision"] as Mesh))
		cs.shape = sh
		body.add_child(cs)
		add_child(body)


static func werkstoffe(noise: Texture2D) -> void:
	_schloss.lock()
	if _mats.is_empty():
		_stand = -1.0
		for nm: String in STEIN:
			var m := ShaderMaterial.new()
			m.shader = load("res://shaders/landmark_stone.gdshader")
			m.set_shader_parameter("noise_tex", noise)
			m.set_shader_parameter("fleck_tex", TexLib.texture("concrete", "albedo"))
			m.set_shader_parameter("korn_tex", TexLib.texture("plaster_a", "normal"))
			for i in 3:
				m.set_shader_parameter(["c_hell", "c_mittel", "c_dunkel"][i], Vector3(STEIN[nm][i][0], STEIN[nm][i][1], STEIN[nm][i][2]))
			for k: String in STEIN[nm][3]:
				m.set_shader_parameter(k, STEIN[nm][3][k])
			_mats[nm] = m
		for nm: String in GLATT:
			var s := StandardMaterial3D.new()
			s.albedo_color = (GLATT[nm][0] as Color).linear_to_srgb()
			s.roughness = GLATT[nm][1]
			s.metallic = GLATT[nm][2]
			_mats[nm] = s
		var sl: Shader = WERKSTOFF_VORRAT.eigener(LICHT_CODE)
		var sg: Shader = WERKSTOFF_VORRAT.eigener(LICHT_CODE.replace("COLOR.a * ", ""))
		for nm: String in LICHT:
			var l := ShaderMaterial.new()
			l.shader = sg if nm in GANZ else sl
			l.set_shader_parameter("farbe", LICHT[nm][0])
			l.set_shader_parameter("licht", LICHT[nm][1])
			l.set_shader_parameter("kraft", LICHT[nm][2])
			_mats[nm] = l
		var au: ShaderMaterial = _mats["Aushang"]    # Liniennetz, Abfahrten und Umgebungsplan (tools/blender/postplatz/aushang.py)
		au.shader = WERKSTOFF_VORRAT.eigener(LICHT_CODE.replace("COLOR.a * ", "").replace("void fragment() {",
				"uniform sampler2D bild : source_color, filter_linear_mipmap_anisotropic;\nvoid fragment() {\n\tvec3 farbe = texture(bild, UV).rgb * 0.75;").replace("uniform vec3 farbe = vec3(0.5);\n", ""))
		au.set_shader_parameter("bild", load(DIR + "aushang.png"))
		var g := ShaderMaterial.new()                # Scheiben mit gerechnetem Raum dahinter
		g.shader = load("res://shaders/haus_glas.gdshader")
		_mats["GlasHaus"] = g
		_mats["Glockenglas"] = _klarglas(Color(0.55, 0.60, 0.58, 0.16), 0.03)
		_mats["Dachglas"] = _klarglas(Color(0.50, 0.62, 0.60, 0.30), 0.12)
		var w := StandardMaterial3D.new()            # flaches Becken: dunkler Spiegel, durch den der Stein scheint
		w.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		w.albedo_color = Color(0.10, 0.17, 0.19, 0.62)
		w.roughness = 0.06
		w.metallic_specular = 0.6
		_mats["Beckenwasser"] = w
		_mats["Speierwasser"] = _klarglas(Color(0.85, 0.90, 0.92, 0.45), 0.1)
		var bild: Texture2D = load(DIR + "saeule_bild.png")
		var b := StandardMaterial3D.new()
		b.albedo_texture = bild
		b.roughness = 0.5
		_mats["Saeulenbild"] = b
		var f := StandardMaterial3D.new()
		f.albedo_texture = bild
		f.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		f.roughness = 0.8
		_mats["Saeulenschrift"] = f
	_schloss.unlock()


static func _klarglas(farbe: Color, rau: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.albedo_color = farbe
	m.roughness = rau
	m.metallic_specular = 0.7
	return m


func _process(_d: float) -> void:
	# Erst wenn world.gd alle Teile der Kachel eingehängt hat: Der Straßenbau hängt Bilder früher in der Szene als seine Schwellen
	if _tile != null and _tile._mods.is_empty():
		PostplatzFreiberger.schwellen(_tile.roads_node)
		_tile = null
	# Die Strahler unter dem Rundbau folgen dem Schalter der Wahrzeichen, gerechnet wird nur bei einer Änderung
	var flut := maxf(Landmarks._night_last, 0.0)
	if is_equal_approx(flut, _stand):
		return
	if not _schloss.try_lock():      # nie warten: Ein Kachelfaden kann die Sperre beim Laden halten. Dann eben im nächsten Bild
		return
	if not _mats.is_empty():         # main.gd leert die statischen Felder beim Beenden
		_stand = flut
		for nm: String in STEIN:
			(_mats[nm] as ShaderMaterial).set_shader_parameter("flut", flut)
	_schloss.unlock()
