class_name Presse
extends Node3D
## Haus der Presse an der Ostra-Allee mit Flachbau, Flügeln und Halle, dazu die Bahnbögengalerie an der Könneritzstraße (bahnboegen.gd).
##
## Aufruf in tile.gd vor den Gebäuden. Die Karte kennt das Hochhaus nur als dicken Block mit Schrägdach, deshalb entfallen ihre Häuser hier ganz.
## Modelle: tools/blender/presse, Knoten <teil>_nah, _fern und _kollision. Werkstoffe werden am Namen erkannt.

const WERKSTOFF_VORRAT := preload("res://scripts/werkstoff_vorrat.gd")
const DIR := "res://assets/models/presse/"
const KACHEL := Vector2i(410, 5656)
const ORT := Vector3(-97.5, 0.0, -722.85)
const WEG: Array[String] = ["DESNATPU1000CpPg", "DESNATPU1000HOxH", "DESNATPU1000Gvao"]
const U := Vector2(-0.4701, -0.8826)                    # Bauachsen: entlang der Ostra-Allee nach Nordnordwest, von der Straße weg nach Ostnordost
const V := Vector2(0.8826, -0.4701)
const NAH := 150.0
const WEIT := 4500.0
const SCHATTEN := 700.0

# Verwitternde Oberflächen (shaders/landmark_stone.gdshader): Farben linear als [hell, mittel, dunkel], dazu abweichende Parameter
const STEIN := {
	"PresseBeton": [[0.330, 0.315, 0.285], [0.235, 0.223, 0.200], [0.100, 0.094, 0.084], {"fuge": 0.0, "korn": 0.6, "ton": 0.0, "wolken": 0.7}],
	"PresseRelief": [[0.400, 0.370, 0.300], [0.285, 0.262, 0.210], [0.110, 0.100, 0.082], {"fuge": 0.0, "korn": 0.7, "ton": 0.0, "wolken": 0.8}],
	"PresseWaschbeton": [[0.225, 0.208, 0.176], [0.162, 0.149, 0.126], [0.080, 0.074, 0.064], {"fuge": 0.010, "quader": Vector2(2.63, 1.30), "ton": 0.10, "korn": 1.0, "schar": 0.0, "neu": 0.0, "fahnen": 0.25}],
	"PresseZiegel": [[0.270, 0.105, 0.062], [0.205, 0.078, 0.047], [0.095, 0.042, 0.030], {"fuge": 0.006, "bosse": 0.003, "quader": Vector2(0.25, 0.077), "ton": 0.34, "rau": 0.88, "neu": 0.0, "schar": 0.0}],
	"PresseKupfer": [[0.105, 0.265, 0.222], [0.072, 0.200, 0.168], [0.038, 0.105, 0.090], {"fuge": 0.0, "falz": 0.55, "korn": 0.15, "rau": 0.55, "metall": 0.1, "neu": 0.0, "wolken": 0.6}],
	"PresseKies": [[0.300, 0.285, 0.255], [0.215, 0.203, 0.180], [0.110, 0.104, 0.092], {"fuge": 0.0, "korn": 1.0, "ton": 0.0, "wolken": 1.0}],
	"PresseGruendach": [[0.150, 0.150, 0.055], [0.085, 0.100, 0.032], [0.050, 0.045, 0.022], {"fuge": 0.0, "korn": 1.0, "ton": 0.0, "wolken": 1.6, "rau": 0.98}],
	"PressePlatten": [[0.340, 0.325, 0.295], [0.255, 0.243, 0.218], [0.130, 0.123, 0.110], {"fuge": 0.006, "quader": Vector2(0.60, 0.40), "ton": 0.14, "schar": 0.0, "neu": 0.0}],
	"PressePutzgrau": [[0.165, 0.165, 0.170], [0.125, 0.125, 0.130], [0.070, 0.070, 0.074], {"fuge": 0.0, "korn": 0.4, "ton": 0.0}],
}
# glatte Werkstoffe: [Rauheit, Metall, Grundfarbe linear], die Eckpunktfarbe multipliziert (Verdeckung oder Lackton)
const GLATT := {
	"PresseAlu": [0.42, 0.55, Color(0.42, 0.43, 0.43)],
	"PresseWeiss": [0.55, 0.0, Color(0.66, 0.66, 0.64)],
	"PresseDunkel": [0.6, 0.0, Color(0.022, 0.025, 0.026)],
	"PresseLack": [0.38, 0.0, Color(1.0, 1.0, 1.0)],
}
# Leuchtbuchstaben in den Glaskästen: am Tag gelbliche Röhren, nachts matt leuchtend
const NEON_CODE := """shader_type spatial;
global uniform float night;
void fragment() {
	ALBEDO = vec3(0.46, 0.42, 0.24);
	ROUGHNESS = 0.3;
	EMISSION = vec3(0.75, 0.88, 1.0) * 1.3 * night;
}
"""

static var _mats := {}
static var _schloss := Mutex.new()


static func einbauen(tile: Tile, noise: Texture2D) -> void:
	if World.quitting or Vector2i(tile.e_km, tile.n_km) != KACHEL:
		return
	Bahnboegen.anlegen(tile, noise)
	var pfad := DIR + "haus_der_presse.glb"
	var szene := (load(pfad) as PackedScene) if ResourceLoader.exists(pfad) else null
	if szene == null:
		push_warning("Presse: Modell fehlt, die Häuser der Karte bleiben stehen")
		return
	werkstoffe(noise)
	var modul := Presse.new()
	modul.name = "HausDerPresse"
	var root := szene.instantiate()
	modul.setzen(root, ORT, NAH)
	root.free()
	modul._beete(tile.terrain)
	tile.city["buildings"] = (tile.city["buildings"] as Array).filter(func(b: Dictionary) -> bool: return not String(b.get("gid", "")) in WEG)
	# Ladenschilder der ersetzten Häuser säßen auf den Maßen der Karte in der Luft
	for s: Array in (tile.city.get("life", {}) as Dictionary).get("shops", []):
		if str(s[0]) in WEG:
			s[8] = ""
			s[9] = "other"
			s[10] = 0
	tile._mods.append(modul)


func _beete(t: Terrain) -> void:
	## Dichte Sträucher zwischen Gehweg und Flachbau, frei bleiben die Rampe zum Eingang und der Weg vor den Schaufenstern
	var rng := RandomNumberGenerator.new()
	rng.seed = 2003
	var arten := {"strauch_a": [], "strauch_b": [], "strauch_c": []}
	for i in 150:
		var u := rng.randf_range(-24.0, 44.0)
		var v := rng.randf_range(-13.2, -4.6)
		if u > 4.4 and u < 13.0:
			continue
		var p := ORT + Vector3(U.x, 0.0, U.y) * u + Vector3(V.x, 0.0, V.y) * v
		var k := rng.randf_range(0.75, 1.35)
		(arten[["strauch_a", "strauch_b", "strauch_b", "strauch_c"][i % 4]] as Array).append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(k, k * rng.randf_range(0.85, 1.15), k)),
			Vector3(p.x, t.height_at(p.x, p.z) - 0.05, p.z)))
	for a: String in arten:
		GroundCover.add_shrubs(self, a, arten[a], 40.0, 380.0)


func setzen(root: Node, ort: Vector3, nah: float, weit := WEIT) -> void:
	## Hängt alle Teile eines Modells ein. Beide Stufen eines Teils messen ab derselben Hülle, so wechseln sie ohne Lücke
	var teile := {}
	for n in root.find_children("*", "MeshInstance3D", true, false):
		var k := String(n.name).rsplit("_", true, 1)
		if not teile.has(k[0]):
			teile[k[0]] = {}
		teile[k[0]][k[1]] = (n as MeshInstance3D).mesh
	for t: String in teile:
		var netze: Dictionary = teile[t]
		if netze.has("nah"):
			var huelle: AABB = (netze["nah"] as Mesh).get_aabb().merge((netze["fern"] as Mesh).get_aabb())
			for s: Array in [["nah", 0.0, nah], ["fern", nah, weit]]:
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
						push_warning("Presse: Werkstoff fehlt: %s" % nm)
				if netze.has("schatten"):
					mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				add_child(mi)
		if netze.has("schatten"):                      # eigene Schattenwerfer, sonst beschattet sich die Mauer im Streiflicht der Laternen selbst
			var wurf := MeshInstance3D.new()
			wurf.name = t + "_schatten"
			wurf.mesh = netze["schatten"]
			wurf.position = ort
			wurf.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			wurf.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			wurf.visibility_range_end = SCHATTEN
			wurf.material_override = _mats["PresseDunkel"]
			add_child(wurf)
		if netze.has("kollision"):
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


static func stein(noise: Texture2D, w: Array) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/landmark_stone.gdshader")
	m.set_shader_parameter("noise_tex", noise)
	m.set_shader_parameter("fleck_tex", TexLib.texture("concrete", "albedo"))
	m.set_shader_parameter("korn_tex", TexLib.texture("plaster_a", "normal"))
	for i in 3:
		m.set_shader_parameter(["c_hell", "c_mittel", "c_dunkel"][i], Vector3(w[i][0], w[i][1], w[i][2]))
	for k: String in w[3]:
		m.set_shader_parameter(k, w[3][k])
	return m


static func werkstoffe(noise: Texture2D) -> void:
	_schloss.lock()
	if _mats.is_empty():
		for nm: String in STEIN:
			_mats[nm] = stein(noise, STEIN[nm])
		for nm: String in GLATT:
			var s := StandardMaterial3D.new()
			s.vertex_color_use_as_albedo = true
			s.albedo_color = (GLATT[nm][2] as Color).linear_to_srgb()
			s.roughness = GLATT[nm][0]
			s.metallic = GLATT[nm][1]
			_mats[nm] = s
		var zeichen := load(DIR + "presse_typo.png") as Texture2D
		var gruen := ShaderMaterial.new()
		gruen.shader = load("res://shaders/presse_typo.gdshader")
		gruen.set_shader_parameter("zeichen", zeichen)
		_mats["PresseTypo"] = gruen
		var grau := gruen.duplicate() as ShaderMaterial        # Nordflügel: graugrünes Glas, engere Geschosse
		grau.set_shader_parameter("glas", Vector3(0.108, 0.158, 0.152))
		grau.set_shader_parameter("schrift", Vector3(0.040, 0.060, 0.060))
		grau.set_shader_parameter("tafel", Vector2(1.3167, 1.06))
		_mats["PresseTypoGrau"] = grau
		var fenster := ShaderMaterial.new()
		fenster.shader = load("res://shaders/presse_fenster.gdshader")
		_mats["PresseFenster"] = fenster
		var braun := fenster.duplicate() as ShaderMaterial     # Ostflügel: braune Rahmen, seltener Raffstores
		braun.set_shader_parameter("rahmen", Vector3(0.120, 0.035, 0.026))
		braun.set_shader_parameter("zu", 0.32)
		_mats["PresseFensterBraun"] = braun
		var laden := fenster.duplicate() as ShaderMaterial     # Flachbau: große Scheiben ohne Raffstores
		laden.set_shader_parameter("rahmen", Vector3(0.060, 0.064, 0.064))
		laden.set_shader_parameter("achse", 2.4)
		laden.set_shader_parameter("zu", 0.0)
		_mats["PresseLaden"] = laden
		var neon := ShaderMaterial.new()
		neon.shader = WERKSTOFF_VORRAT.eigener(NEON_CODE)
		_mats["PresseNeon"] = neon
	_schloss.unlock()
