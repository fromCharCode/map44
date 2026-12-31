class_name StadtteilBauten
extends Node3D
## Prägende Einzelbauten der Stadtteile mit eigenem Modell: Technische Sammlungen in Striesen, weitere folgen.
##
## Aufruf in tile.gd vor den Gebäuden: Die ersetzten Häuser der Karte entfallen, das Modell bringt seine Kollision mit.
## Modelle: tools/blender/stadtteile, Knoten <teil>_nah, _mittel, _fern und _kollision. Werkstoffe werden am Namen erkannt.

const WERKSTOFF_VORRAT := preload("res://scripts/werkstoff_vorrat.gd")
const DIR := "res://assets/models/stadtteile/"
const NAH := 110.0
const MITTEL := 380.0
const WEIT := 4500.0

const FIRMENNAMEN := false        # echte Firmennamen an den Bauten (Wandschrift der Technischen Sammlungen); true zeigt sie, Entscheidung steht aus

## "an": false lässt den Bau weg, dann bleiben an seiner Stelle die Häuser der Karte stehen
const LISTE := [
	{"kachel": Vector2i(414, 5654), "datei": "technische_sammlungen", "an": true, "ort": Vector3(4700.0, 0.0, 1000.0),
		"weg": ["DESNATPU1000CNKc", "DESNATPU1000FeOq", "DESNATPU1000Boys", "DESNATP1aL000037", "DESNATP1aL000039"]},
	{"kachel": Vector2i(412, 5656), "datei": "pfunds_molkerei", "an": true, "ort": Vector3(2090.0, 0.0, -1450.0), "weg": ["DESNATPU1000BkN6"]},
	{"kachel": Vector2i(410, 5658), "datei": "ballhaus_watzke", "an": true, "ort": Vector3(-961.0, 0.0, -3025.0), "weg": ["DESNATPU1000DRUI", "DESNATPU1000E9uT", "DESNATPU1000IVnb"]},
	{"kachel": Vector2i(408, 5656), "datei": "dresdner_muehle", "an": true, "ort": Vector3(-1265.0, 0.0, -1375.0),
		"weg": ["DESNATPU1000HoeQ", "DESNATPU1000EZql", "DESNATPU1000G9iZ", "DESNATPU1000EU8O", "DESNATPU1000Fwou"]},
	{"kachel": Vector2i(418, 5652), "datei": "laubegaster_werft", "an": true, "ort": Vector3(7850.0, 0.0, 3666.0), "weg": ["DESNATPU1000Jdjx", "DESNATPU1000CNos"]},
]

# Verwitternde Oberflächen (shaders/landmark_stone.gdshader): Farben linear als [hell, mittel, dunkel], dazu abweichende Parameter
# Museum, Sandstein, Dachziegel und Silos sind an freien Fotos gemessen, Wand gegen weiße Fensterrahmen oder Putz im selben Bild. wolken und fahnen
# (Altersflecken, Ablauffahnen) wertet erst die neuere Fassung des Shaders aus, die ältere übergeht sie
const STEIN := {
	"Fluegelputz": [[0.285, 0.205, 0.134], [0.225, 0.158, 0.102], [0.135, 0.095, 0.062], {"fuge": 0.0, "korn": 0.6, "ton": 0.0, "wolken": 0.6, "fahnen": 0.12}],
	"Steinputz": [[0.285, 0.232, 0.172], [0.225, 0.181, 0.132], [0.135, 0.107, 0.079], {"fuge": 0.0, "korn": 0.6, "ton": 0.0, "wolken": 0.6, "fahnen": 0.12}],
	"Pfeilerputz": [[0.305, 0.250, 0.186], [0.250, 0.203, 0.149], [0.140, 0.112, 0.083], {"fuge": 0.0, "korn": 0.6, "ton": 0.0, "wolken": 0.6, "fahnen": 0.1}],
	"Brueckenputz": [[0.270, 0.218, 0.158], [0.205, 0.163, 0.115], [0.095, 0.076, 0.056], {"fuge": 0.0, "korn": 0.7, "ton": 0.0, "jung": 0.10, "wolken": 0.6, "fahnen": 0.14}],
	"PutzHell": [[0.600, 0.565, 0.435], [0.500, 0.468, 0.358], [0.275, 0.256, 0.200], {"fuge": 0.0, "korn": 0.35, "ton": 0.0, "wolken": 0.5, "fahnen": 0.08}],
	"Giebelputz": [[0.660, 0.505, 0.345], [0.560, 0.425, 0.290], [0.310, 0.240, 0.170], {"fuge": 0.0, "korn": 0.4, "ton": 0.0, "wolken": 0.5, "fahnen": 0.1}],
	"Hofbeton": [[0.345, 0.178, 0.098], [0.262, 0.132, 0.072], [0.130, 0.076, 0.048], {"fuge": 0.0, "korn": 0.6, "ton": 0.0}],
	"Hofziegel": [[0.480, 0.262, 0.170], [0.380, 0.196, 0.124], [0.190, 0.105, 0.072], {"fuge": 0.008, "bosse": 0.004, "quader": Vector2(0.25, 0.077), "ton": 0.34, "rau": 0.9, "neu": 0.0}],
	"Slipbeton": [[0.255, 0.230, 0.168], [0.190, 0.170, 0.120], [0.090, 0.081, 0.058], {"fuge": 0.0, "korn": 0.7, "neu": 0.0, "wolken": 0.35, "fahnen": 0.0}],
	"Beton": [[0.300, 0.272, 0.232], [0.205, 0.184, 0.155], [0.085, 0.076, 0.066], {"fuge": 0.0, "korn": 0.6}],
	"Blech": [[0.150, 0.172, 0.158], [0.105, 0.124, 0.112], [0.055, 0.064, 0.060], {"fuge": 0.0, "falz": 0.55, "korn": 0.15, "rau": 0.55, "metall": 0.2, "neu": 0.0}],
	"Kuppelblech": [[0.150, 0.150, 0.146], [0.100, 0.101, 0.100], [0.050, 0.051, 0.051], {"fuge": 0.0, "korn": 0.15, "rau": 0.5, "metall": 0.25, "neu": 0.0}],
	"Ziegeldach": [[0.330, 0.095, 0.052], [0.245, 0.070, 0.040], [0.120, 0.045, 0.030], {"fuge": 0.006, "bosse": 0.010, "quader": Vector2(0.18, 0.155), "ton": 0.28, "rau": 0.87, "neu": 0.0}],
	"Klinker": [[0.520, 0.185, 0.092], [0.430, 0.145, 0.074], [0.200, 0.080, 0.050], {"fuge": 0.006, "bosse": 0.003, "quader": Vector2(0.25, 0.077), "ton": 0.22, "rau": 0.86, "neu": 0.0}],
	"Klinkergelb": [[0.420, 0.215, 0.085], [0.320, 0.162, 0.064], [0.055, 0.038, 0.027], {"jung": 0.0, "fuge": 0.006, "bosse": 0.003, "quader": Vector2(0.25, 0.077), "ton": 0.18, "rau": 0.86, "neu": 0.0}],
	"Putzgelb": [[0.640, 0.500, 0.235], [0.540, 0.415, 0.190], [0.280, 0.215, 0.110], {"fuge": 0.0, "korn": 0.4, "ton": 0.0, "neu": 0.0}],
	"Turmblech": [[0.190, 0.215, 0.225], [0.135, 0.153, 0.162], [0.070, 0.080, 0.085], {"fuge": 0.0, "korn": 0.15, "rau": 0.5, "metall": 0.25, "neu": 0.0}],
	"Klinkerlachs": [[0.460, 0.230, 0.125], [0.392, 0.190, 0.102], [0.215, 0.108, 0.066], {"fuge": 0.005, "bosse": 0.003, "quader": Vector2(0.25, 0.077), "ton": 0.11, "rau": 0.88, "neu": 0.0}],
	"Klinkerocker": [[0.392, 0.208, 0.098], [0.316, 0.161, 0.074], [0.160, 0.090, 0.050], {"fuge": 0.006, "bosse": 0.003, "quader": Vector2(0.25, 0.077), "ton": 0.13, "rau": 0.92, "neu": 0.0}],
	"Sandsteingrau": [[0.455, 0.385, 0.272], [0.350, 0.294, 0.206], [0.150, 0.130, 0.100], {"fuge": 0.0, "korn": 0.5, "ton": 0.0, "neu": 0.0}],
	"Sockelstein": [[0.400, 0.345, 0.250], [0.300, 0.258, 0.188], [0.130, 0.115, 0.092], {"fuge": 0.010, "bosse": 0.0, "quader": Vector2(1.45, 0.66), "ton": 0.14, "neu": 0.0, "schar": 0.0}],
	"Schieferschuppen": [[0.074, 0.070, 0.072], [0.049, 0.046, 0.048], [0.024, 0.023, 0.025], {"fuge": 0.005, "bosse": 0.010, "quader": Vector2(0.20, 0.15), "ton": 0.34, "rau": 0.70, "schar": 0.0, "neu": 0.0}],
	"Schiefergrat": [[0.085, 0.084, 0.088], [0.058, 0.057, 0.061], [0.030, 0.030, 0.033], {"fuge": 0.0, "korn": 0.15, "rau": 0.55, "metall": 0.2, "neu": 0.0}],
	"Ziegelbraun": [[0.170, 0.095, 0.062], [0.133, 0.075, 0.049], [0.062, 0.037, 0.027], {"fuge": 0.006, "bosse": 0.010, "quader": Vector2(0.18, 0.155), "ton": 0.34, "rau": 0.9, "neu": 0.0, "fahnen": 0.1}],
	"Biberschwanz": [[0.142, 0.062, 0.042], [0.106, 0.046, 0.031], [0.050, 0.025, 0.018], {"fuge": 0.006, "bosse": 0.012, "quader": Vector2(0.18, 0.155), "ton": 0.42, "rau": 0.90, "neu": 0.0}],
	"Siloblech": [[0.620, 0.455, 0.215], [0.530, 0.380, 0.172], [0.275, 0.200, 0.105], {"fuge": 0.0, "korn": 0.18, "ton": 0.0, "rau": 0.55, "neu": 0.0, "wolken": 0.4, "fahnen": 0.1}],
	"Klinkerrot": [[0.200, 0.070, 0.048], [0.158, 0.052, 0.038], [0.090, 0.034, 0.027], {"fuge": 0.006, "bosse": 0.003, "quader": Vector2(0.25, 0.077), "ton": 0.14, "rau": 0.88, "neu": 0.0}],
	"Klinkerbogen": [[0.540, 0.230, 0.125], [0.450, 0.185, 0.100], [0.220, 0.100, 0.062], {"fuge": 0.0, "korn": 0.4, "ton": 0.1, "neu": 0.0}],
	"Sandstein": [[0.460, 0.392, 0.280], [0.365, 0.310, 0.222], [0.155, 0.134, 0.102], {"fuge": 0.0, "korn": 0.45, "ton": 0.0, "neu": 0.0, "fahnen": 0.18}],
	"Quaderstein": [[0.445, 0.380, 0.272], [0.350, 0.298, 0.213], [0.150, 0.130, 0.100], {"fuge": 0.012, "bosse": 0.030, "quader": Vector2(1.25, 0.42), "ton": 0.12, "neu": 0.0, "fahnen": 0.18}],
	"Schiefer": [[0.075, 0.082, 0.094], [0.050, 0.055, 0.064], [0.026, 0.029, 0.034], {"fuge": 0.004, "bosse": 0.0039, "quader": Vector2(0.24, 0.17), "ton": 0.30, "rau": 0.74, "schar": 0.0, "neu": 0.0}],      # bosse unter 4 mm: ebene Platten. Ab 6 mm rechnet landmark_stone grob behauenen Stein, das Dach funkelt dann im Gegenlicht
	"Putz": [[0.560, 0.520, 0.440], [0.450, 0.415, 0.350], [0.230, 0.212, 0.180], {"fuge": 0.0, "korn": 0.4, "ton": 0.0, "neu": 0.0, "wolken": 0.5, "fahnen": 0.08}],
	"Putzweiss": [[0.740, 0.695, 0.615], [0.655, 0.610, 0.535], [0.400, 0.370, 0.320], {"fuge": 0.0, "korn": 0.5, "ton": 0.0, "neu": 0.0, "wolken": 0.4, "fahnen": 0.06}],
	"Trapezblech": [[0.520, 0.440, 0.320], [0.430, 0.360, 0.262], [0.220, 0.185, 0.138], {"fuge": 0.0, "falz": 0.3, "korn": 0.12, "rau": 0.6, "metall": 0.1, "neu": 0.0}],
	"Stufe": [[0.400, 0.385, 0.360], [0.300, 0.287, 0.265], [0.150, 0.144, 0.135], {"fuge": 0.0, "ton": 0.1, "schar": 0.0}],
}
# glatte Werkstoffe: [Farbe linear, Rauheit, Metall]
const GLATT := {
	"Fensterweiss": [Color(0.66, 0.65, 0.61), 0.5, 0.0], "Eisengrau": [Color(0.105, 0.112, 0.120), 0.5, 0.3], "Holztuer": [Color(0.050, 0.030, 0.020), 0.55, 0.0],
	"Reklamerot": [Color(0.420, 0.055, 0.045), 0.7, 0.0], "Reklamebraun": [Color(0.345, 0.135, 0.092), 0.85, 0.0], "Reklamehell": [Color(0.640, 0.530, 0.430), 0.85, 0.0], "Reklameweiss": [Color(0.78, 0.76, 0.73), 0.6, 0.0],
	"Fensterrot": [Color(0.070, 0.010, 0.012), 0.45, 0.0], "Holzrot": [Color(0.095, 0.022, 0.016), 0.75, 0.0], "Schildschwarz": [Color(0.012, 0.012, 0.013), 0.5, 0.0],
	"Rinne": [Color(0.060, 0.058, 0.055), 0.5, 0.4], "Gusseisen": [Color(0.030, 0.034, 0.040), 0.5, 0.3], "Werftgruen": [Color(0.022, 0.085, 0.055), 0.6, 0.0], "Rosteisen": [Color(0.085, 0.045, 0.028), 0.85, 0.0], "Holzdunkel": [Color(0.035, 0.024, 0.017), 0.7, 0.0], "Markise": [Color(0.600, 0.530, 0.410), 0.9, 0.0],
	"Gold": [Color(0.720, 0.440, 0.100), 0.32, 0.75], "Schildcreme": [Color(0.660, 0.590, 0.400), 0.6, 0.0], "Silogelb": [Color(0.600, 0.430, 0.130), 0.45, 0.0], "Lichtplatte": [Color(0.330, 0.400, 0.440), 0.35, 0.0],
}
# Laternenglas: milchig, nachts warm leuchtend
const LATERNE_CODE := """shader_type spatial;
global uniform float night;
global uniform float lit_frac;
void fragment() {
	ALBEDO = vec3(0.42, 0.40, 0.34);
	ROUGHNESS = 0.25;
	EMISSION = vec3(1.0, 0.72, 0.40) * 1.6 * night * smoothstep(0.02, 0.10, lit_frac);
}
"""

static var _mats := {}
static var _schloss := Mutex.new()


static func einbauen(tile: Tile, noise: Texture2D) -> void:
	var hier := Vector2i(tile.e_km, tile.n_km)
	for e: Dictionary in LISTE:
		if World.quitting or e["kachel"] != hier or not e["an"]:
			continue
		var modul := bauen(e, noise)
		if modul == null:
			continue
		var weg: Array = e["weg"]
		tile.city["buildings"] = (tile.city["buildings"] as Array).filter(func(b: Dictionary) -> bool: return not String(b.get("gid", "")) in weg)
		tile._mods.append(modul)
	werkstoffe(noise)
	Veranda.einbauen(tile)


static func bauen(e: Dictionary, noise: Texture2D) -> StadtteilBauten:
	## Null, wenn das Modell fehlt oder nicht importiert ist: Dann bleiben die Häuser der Karte stehen
	var pfad: String = DIR + e["datei"] + ".glb"
	var szene := (load(pfad) as PackedScene) if ResourceLoader.exists(pfad) else null
	if szene == null:
		push_warning("StadtteilBauten: %s fehlt, die Häuser der Karte bleiben stehen" % e["datei"])
		return null
	werkstoffe(noise)
	var modul := StadtteilBauten.new()
	modul.name = String(e["datei"]).to_pascal_case()
	var root := szene.instantiate()
	modul.setzen(root, e["ort"])
	root.free()
	return modul


func setzen(root: Node, ort: Vector3) -> void:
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
		for s: Array in [["nah", 0.0, NAH], ["mittel", NAH, MITTEL], ["fern", MITTEL, WEIT]]:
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
					push_warning("StadtteilBauten: Werkstoff fehlt: %s" % nm)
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
		var fn: StandardMaterial3D = _mats["Reklamehell"].duplicate()
		if not FIRMENNAMEN:
			fn.albedo_color.a = 0.0
			fn.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
		_mats["Firmenname"] = fn
		var g := ShaderMaterial.new()                # Scheiben mit Raum dahinter
		g.shader = load("res://shaders/haus_glas.gdshader")
		_mats["GlasHaus"] = g
		var lg: Shader = WERKSTOFF_VORRAT.eigener(LATERNE_CODE)
		var lm := ShaderMaterial.new()
		lm.shader = lg
		_mats["Laternenglas"] = lm
		var gg := StandardMaterial3D.new()          # Glasgeländer der Straßenseiten
		gg.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		gg.albedo_color = Color(0.62, 0.72, 0.68, 0.26)
		gg.roughness = 0.12
		_mats["Gelaenderglas"] = gg
	_schloss.unlock()
