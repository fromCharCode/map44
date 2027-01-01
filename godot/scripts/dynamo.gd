class_name Dynamo
extends Node3D
## Rudolf-Harbig-Stadion an der Lennéstraße, Modell aus tools/blender/dynamo.
##
## Aufruf in tile.gd vor den Gebäuden. Der Eintrag des Stadions in den Sportanlagen der Karte entfällt hier, damit sports.gd nicht zusätzlich seine
## einfache Schüssel baut; der Kunstrasenplatz daneben bleibt. Kartengebäude stehen in der Grundfläche keine.
## Achsen im Modell: x längs des Spielfelds nach Südsüdwest, z nach Westnordwest, Nullpunkt Feldmitte, Höhen über Spielnull.

const KACHEL := Vector2i(412, 5654)
const DIR := "res://assets/models/dynamo/"
const MITTE := Vector2(1228.44, 1088.08)
const WINKEL := 2.1555                       # Richtung der Längsachse wie in der Karte, Bogenmaß
## Sichtweite je Stufe ab dem Rand des Bauteils. "fern" sind die Sitzreihen als Streifen, sie lösen die Einzelsitze ab
const WEITE := {"immer": 5000.0, "weit": 1800.0, "mittel": 650.0, "fein": 120.0, "fern": 1600.0}
const SITZ_NAH := 22.0
const SITZFARBE := {"g": Color(0.66, 0.35, 0.012), "s": Color(0.018, 0.018, 0.020), "r": Color(0.30, 0.018, 0.020), "w": Color(0.62, 0.62, 0.60)}
const FLUT := 0.62                           # Helligkeit des Flutlichts in den Werkstoffen, die Lampe über dem Feld ist darauf abgestimmt
const FLUT_LAMPE := 4.2
## Umrisse der Freitreppen wie TREPPEN in huelle.py: unten links, unten rechts, oben links, oben rechts, Höhe unten und oben
const TREPPEN := [
	[Vector2(-115.0, -76.5), Vector2(-85.8, -76.5), Vector2(-107.0, -58.0), Vector2(-89.6, -58.0), 0.92, 4.35],
	[Vector2(87.6, -76.5), Vector2(113.0, -76.5), Vector2(91.6, -58.0), Vector2(106.0, -58.0), 1.78, 4.32],
]

## Asphaltierte Höfe um den Umgang, Umriss im Luftbild abgelesen; die Fläche des Stadions selbst bleibt ausgespart
const HOF: Array[Vector2] = [Vector2(-119.9, 81.8), Vector2(-103.0, 81.8), Vector2(-103.0, 129.8), Vector2(-86.6, 129.8), Vector2(-86.6, 81.6), Vector2(18.0, 81.6),
	Vector2(18.0, 116.0), Vector2(60.0, 116.0), Vector2(70.0, 81.6), Vector2(99.0, 81.6), Vector2(99.0, 64.0), Vector2(98.3, 44.0), Vector2(101.0, 42.0), Vector2(101.0, -40.0),
	Vector2(92.0, -50.6), Vector2(60.0, -38.0), Vector2(-60.0, -38.0), Vector2(-92.0, -50.6), Vector2(-104.5, -50.6), Vector2(-117.0, -77.0), Vector2(-124.5, -77.0), Vector2(-119.9, -37.0)]
## Ausstattung der Höfe, die vorhandene Systeme zeichnen (Modellachsen, aus dem Luftbild): Leuchten am Zaun, parkende Wagen mit Fahrtrichtung
const LEUCHTEN: Array[Vector2] = [Vector2(-105.2, 68.0), Vector2(-105.2, 44.1), Vector2(-105.2, 19.9), Vector2(-105.2, -4.4), Vector2(-105.2, -23.7)]
const WAGEN := [[Vector2(-115.0, 39.2), Vector2(0.42, 0.9), 24], [Vector2(-90.0, 79.4), Vector2(1.0, 0.12), 753]]      # silberner Kombi, heller Transporter (parked_cars.gd)
## Stellen auf dem Umgang und im Hof, an denen Leute stehen bleiben dürfen. Sie zählen in die feste Höchstzahl der Fußgänger
const TREFFS: Array[Vector2] = [Vector2(-38.0, 68.5), Vector2(-17.0, 71.5), Vector2(3.0, 67.0), Vector2(24.0, 70.5), Vector2(44.0, 68.0), Vector2(-88.5, 12.0), Vector2(-91.5, -14.0),
	Vector2(-76.0, 53.0), Vector2(78.0, 52.0), Vector2(90.5, 8.0), Vector2(-95.0, 74.0), Vector2(93.0, 76.0)]
## Zufahrten im Hof, in der Karte zwei Wege quer durch Zaun und Stellplätze. Der Hof ist abgeschlossen: kein Verkehr, auch nicht auf der Zufahrt davor
const HOFWEGE: Array[int] = [150938264, 150938265]
const ZUFAHRT := 114716549
const NEBENPLATZ := Vector2(1151.31, 996.04)

static var enabled := not OS.has_environment("MAP44_OHNE_DYNAMO")      # aus nur für Vergleichsbilder
static var _mats := {}
static var _schloss := Mutex.new()

var _terrain: Terrain
var _city: Dictionary
var _geformt := false
var _stand := -1.0
var _lampe: SpotLight3D


static func einbauen(tile: Tile, noise: Texture2D) -> void:
	if not enabled or Vector2i(tile.e_km, tile.n_km) != KACHEL:
		return
	var pfad := DIR + "stadion.glb"
	var szene := (load(pfad) as PackedScene) if ResourceLoader.exists(pfad) else null
	if szene == null:
		push_warning("Dynamo: stadion.glb fehlt, es bleibt bei der einfachen Schüssel")
		return
	_werkstoffe(noise, tile.terrain)
	var modul := Dynamo.new()
	modul.name = "Dynamo"
	modul.position = Vector3(MITTE.x, 0.0, MITTE.y)
	modul.rotation.y = -WINKEL
	var root := szene.instantiate()
	modul._setzen(root)
	root.free()
	_karte_raeumen(tile.city)
	modul._city = tile.city
	modul._ebnen(tile.terrain)
	_hof_karte(tile.terrain, tile.city)
	modul._hof(tile.terrain, tile.city)
	tile._mods.append(modul)


# --- Lage -------------------------------------------------------------------------------------------------------------------------------------
static func im_modell(x: float, z: float) -> Vector2:
	var d := Vector2(x - MITTE.x, z - MITTE.y)
	return Vector2(d.x * cos(WINKEL) + d.y * sin(WINKEL), -d.x * sin(WINKEL) + d.y * cos(WINKEL))


static func abstand(p: Vector2) -> float:
	## Meter hinter der Vorderwand der Ränge, auf dem Spielfeld negativ (ring.py)
	var q := p.abs() - Vector2(51.0, 31.6)
	return (q.length() if q.x > 0.0 and q.y > 0.0 else maxf(q.x, q.y)) - 9.2


static func _grundflaeche(x: float, z: float) -> bool:
	var p := im_modell(x, z)
	if absf(p.x) > 120.0 or absf(p.y) > 92.0:
		return false
	# Stadion samt Umgang, davor die Freitreppen mit dem Podest
	if abstand(p) < 40.6 and p.y > -76.0:
		return true
	return p.y > -77.5 and p.y < -52.0 and absf(p.x) > 62.0 and absf(p.x) < 118.0


static func _karte_raeumen(city: Dictionary) -> void:
	var ab := func(i: int) -> Callable:
		return func(p: Variant) -> bool: return not (p is Array and (p as Array).size() > i + 1 and _grundflaeche(float(p[i]), float(p[i + 1])))
	for k: String in ["trees", "parked", "props", "lamps"]:
		if city.get(k) is Array:
			city[k] = (city[k] as Array).filter(ab.call(0))
	var leben: Dictionary = city.get("life", {})
	for k: String in ["furniture", "litter"]:
		if leben.get(k) is Array:
			leben[k] = (leben[k] as Array).filter(ab.call(1))
	var sport: Dictionary = city.get("sports", {})
	if sport.get("stadiums") is Array:
		sport["stadiums"] = (sport["stadiums"] as Array).filter(func(d: Dictionary) -> bool: return not _grundflaeche(float(d["x"]), float(d["z"])))
	for k: String in ["pitches", "tracks"]:
		if sport.get(k) is Array:
			sport[k] = (sport[k] as Array).filter(ab.call(1))


static func _welt(p: Vector2) -> Vector2:
	return MITTE + p.rotated(WINKEL)


static func _hof_karte(t: Terrain, city: Dictionary) -> void:
	## Leuchten, Wagen und Wege der Höfe in den Kartendaten, dazu die Maße des Nebenplatzes aus dem Orthofoto
	for p in LEUCHTEN:
		var w := _welt(p)
		if city.get("lamps") is Array:
			(city["lamps"] as Array).append([w.x, w.y, t.height_at(w.x, w.y), 0])
	for i in WAGEN.size():
		var w := _welt(WAGEN[i][0] as Vector2)
		var r := (WAGEN[i][1] as Vector2).rotated(WINKEL)
		if city.get("parked") is Array:
			(city["parked"] as Array).append([w.x, w.y, atan2(-r.x, -r.y), int(WAGEN[i][2])])
	city["roads"] = (city.get("roads", []) as Array).filter(func(r: Dictionary) -> bool: return not int(r["id"]) in HOFWEGE)
	# Kanten bleiben im Fahrgraphen stehen, weil Ampeln und Zufahrten mit ihrer Nummer darauf verweisen. Als Feldweg befährt sie niemand
	for e: Dictionary in (city.get("graph", {}) as Dictionary).get("edges", []):
		if int(e.get("wid", 0)) in HOFWEGE or int(e.get("wid", 0)) == ZUFAHRT:
			e["cls"] = "track"
	# Kunstrasen neben dem Stadion: Die Karte führt die ganze Fläche bis an die Stützwand. Linien 93,4 x 59,9 m, Spielerbänke auf der Seite
	# gegenüber dem Stadion (sport_feld.gd setzt sie nach +z, deshalb um 180 Grad gedreht)
	for p: Array in (city.get("sports", {}) as Dictionary).get("pitches", []):
		if p.size() > 5 and Vector2(p[1], p[2]).distance_to(NEBENPLATZ) < 2.0:
			var w := _welt(Vector2(-34.2, 115.6))
			p[1] = w.x
			p[2] = w.y
			p[3] = WINKEL
			p[4] = 94.6
			p[5] = 61.1


# --- Modell ------------------------------------------------------------------------------------------------------------------------------------
func _setzen(root: Node) -> void:
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DIR + "sitze.json"))
	var gruppen := {}                          # Name -> Liste der Sitzreihen
	for r: Array in plan["reihen"]:
		if not gruppen.has(r[0]):
			gruppen[r[0]] = []
		(gruppen[r[0]] as Array).append(r)
	var sitz: Mesh = null
	for n in root.find_children("*", "MeshInstance3D", true, false):
		if String(n.name) == "sitzform_form":
			sitz = (n as MeshInstance3D).mesh
	for n in root.find_children("*", "MeshInstance3D", true, false):
		var teil := String(n.name)
		var k := teil.rsplit("_", true, 1)
		var netz := (n as MeshInstance3D).mesh
		if k[1] == "form":
			continue
		if k[1] == "kollision":
			_koerper(teil, netz)
			continue
		var mi := MeshInstance3D.new()
		mi.name = teil
		mi.mesh = netz
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		if k[1] in ["fein", "fern", "mittel", "weit"] and not (k[1] == "mittel" and teil.begins_with("hof")):
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for i in netz.get_surface_count():
			var m := netz.surface_get_material(i)
			var nm := String(m.resource_name) if m != null else ""
			if _mats.has(nm):
				mi.set_surface_override_material(i, _mats[nm] as Material)
			else:
				push_warning("Dynamo: Werkstoff fehlt: %s" % nm)
		var huelle := netz.get_aabb()
		var halb := Vector2(huelle.size.x, huelle.size.z).length() * 0.5
		mi.visibility_range_end = float(WEITE[k[1]]) + halb
		if k[1] == "fern" and sitz != null:
			var gruppe := String(k[0]).trim_prefix("sitz_")
			mi.visibility_range_begin = SITZ_NAH + halb
			add_child(_sitze(gruppe, gruppen[gruppe] as Array, sitz, huelle, SITZ_NAH + halb))
		add_child(mi)
	# Unter dem Dach fällt kein Regen (env_manager.gd liest die Gruppe „trocken“): je Seite und je Ecke ein Kasten von der Innenkante bis kurz vor die
	# Traufe. Die letzten zweieinhalb Meter treibt der Wind nass, die Freitreppen liegen schon davor
	for k: Array in [[Vector3(138.4, 27.0, 36.8), Vector3(0.0, 13.5, 58.0), 0.0], [Vector3(97.3, 27.0, 36.6), Vector3(78.1, 13.5, 0.0), PI / 2.0],
		[Vector3(35.8, 27.0, 32.8), Vector3(70.75, 13.5, 50.25), -PI / 4.0], [Vector3(35.8, 27.0, 32.8), Vector3(70.75, 13.5, -50.25), PI / 4.0]]:
		for s: float in [1.0, -1.0]:
			var trocken := Node3D.new()
			trocken.add_to_group("trocken")
			var o: Vector3 = k[1]
			trocken.transform = Transform3D(Basis(Vector3.UP, float(k[2])) * Basis.from_scale(k[0] as Vector3), Vector3(o.x * s, o.y, o.z * s))
			add_child(trocken)
	# Eine Lampe ohne Schatten über der Dachöffnung: Ihr Kegel trifft nur Spielfeld und untere Reihen, die Ränge hellen die Werkstoffe selbst auf
	_lampe = SpotLight3D.new()
	_lampe.name = "Flutlicht"
	_lampe.position = Vector3(0.0, 46.0, 0.0)
	_lampe.rotation.x = -PI * 0.5
	_lampe.spot_angle = 57.0
	_lampe.spot_angle_attenuation = 0.35
	_lampe.spot_range = 95.0
	_lampe.spot_attenuation = 0.15
	_lampe.light_color = Color(0.94, 0.98, 1.0)
	_lampe.light_specular = 0.25
	_lampe.shadow_enabled = false
	_lampe.distance_fade_enabled = true
	_lampe.distance_fade_begin = 700.0
	_lampe.distance_fade_length = 100.0
	_lampe.visible = false
	add_child(_lampe)


func _koerper(teil: String, netz: Mesh) -> void:
	var body := StaticBody3D.new()
	body.name = teil
	body.collision_layer = 1
	body.set_meta("kind", "landmark")
	var cs := CollisionShape3D.new()
	var sh := ConcavePolygonShape3D.new()
	sh.backface_collision = true
	sh.set_faces(Ladetakt.flaechen(netz))
	cs.shape = sh
	body.add_child(cs)
	add_child(body)


func _sitze(gruppe: String, reihen: Array, sitz: Mesh, huelle: AABB, bis: float) -> MultiMeshInstance3D:
	## Einzelsitze eines Abschnitts. Jede Reihe ist ein Linienzug mit Weglängen; der Puffer entsteht am Stück, das ist um ein Vielfaches
	## schneller als set_instance_transform je Sitz
	var zahl := 0
	for r: Array in reihen:
		zahl += String(r[5]).length()
	var puffer := PackedFloat32Array()
	puffer.resize(zahl * 16)
	var o := 0
	for r: Array in reihen:
		var y := float(r[1])
		var punkte: Array = r[2]
		var laengen: Array = r[3]
		var farben := String(r[5])
		var s := float(r[4]) + 0.25
		var k := 0
		for c in farben:
			while k < laengen.size() - 2 and s > float(laengen[k + 1]):
				k += 1
			var a := Vector2(float(punkte[k][0]), float(punkte[k][1]))
			var b := Vector2(float(punkte[k + 1][0]), float(punkte[k + 1][1]))
			var t := (b - a).normalized()
			var p := a.lerp(b, (s - float(laengen[k])) / maxf(float(laengen[k + 1]) - float(laengen[k]), 0.001))
			var f: Color = SITZFARBE.get(c, SITZFARBE["g"])
			# Zeilen der Matrix: x längs der Reihe, y hoch, z nach hinten
			puffer[o] = t.x
			puffer[o + 2] = -t.y
			puffer[o + 3] = p.x
			puffer[o + 5] = 1.0
			puffer[o + 7] = y
			puffer[o + 8] = t.y
			puffer[o + 10] = t.x
			puffer[o + 11] = p.y
			puffer[o + 12] = f.r
			puffer[o + 13] = f.g
			puffer[o + 14] = f.b
			puffer[o + 15] = fposmod(sin(p.x * 12.9898 + p.y * 78.233) * 437.585, 1.0)
			o += 16
			s += 0.5
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = sitz
	mm.instance_count = zahl
	mm.buffer = puffer
	mm.custom_aabb = huelle
	Ladetakt.viele(mm)
	var mi := MultiMeshInstance3D.new()
	mi.name = "sitze_" + gruppe
	mi.multimesh = mm
	mi.material_override = _mats["DynamoSitz"] as Material
	mi.custom_aabb = huelle                    # gleiche Mitte wie der Streifen, damit beide bei derselben Entfernung wechseln
	mi.visibility_range_end = bis
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	return mi


# --- Werkstoffe --------------------------------------------------------------------------------------------------------------------------------
static func _mit(shader: String, werte: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/%s.gdshader" % shader)
	for k: String in werte:
		m.set_shader_parameter(k, werte[k])
	return m


static func _werkstoffe(noise: Texture2D, t: Terrain) -> void:
	_schloss.lock()
	if _mats.is_empty():
		_mats["DynamoBau"] = _mit("dynamo_bau", {"noise_tex": noise, "beton_tex": TexLib.texture("concrete", "albedo"), "asphalt_tex": TexLib.texture("asphalt_worn", "albedo"), "flutlicht": FLUT})
		_mats["DynamoSitz"] = _mit("dynamo_sitz", {"flutlicht": FLUT})
		var plan: Array = (JSON.parse_string(FileAccess.get_file_as_string(DIR + "sitze.json")) as Dictionary)["plan"]
		var breit := String(plan[0]).length()
		var bild := Image.create_empty(breit, plan.size(), false, Image.FORMAT_RGB8)
		for y in plan.size():
			var zeile := String(plan[y])
			for x in breit:
				bild.set_pixel(x, y, (SITZFARBE.get(zeile[x], SITZFARBE["g"]) as Color).linear_to_srgb())
		bild.generate_mipmaps()
		_mats["DynamoSitzreihe"] = _mit("dynamo_sitzreihe", {"plan_tex": ImageTexture.create_from_image(bild), "plan_gr": Vector2(breit, plan.size()), "flutlicht": FLUT})
		_mats["DynamoLicht"] = _mit("dynamo_licht", {"noise_tex": noise})
		_mats["DynamoSchrift"] = _mit("dynamo_schrift", {"zeichen_tex": load(DIR + "zeichen.png")})
		# Stabgeländer, Trennwände und Netze: gerechnete Drähte aus dem Geländer des Blauen Wunders, flimmern auch von weitem nicht
		_mats["DynamoStab"] = _mit("eb_mesh", {"paint": Color(0.40, 0.41, 0.41).linear_to_srgb(), "pitch": Vector2(0.115, 4.0), "wire": 0.018})
		_mats["DynamoMasche"] = _mit("eb_mesh", {"paint": Color(0.34, 0.36, 0.36).linear_to_srgb(), "pitch": Vector2(0.05, 0.05), "wire": 0.004})
		_mats["DynamoZaun"] = _mit("eb_mesh", {"paint": Color(0.022, 0.060, 0.038).linear_to_srgb(), "pitch": Vector2(0.05, 0.20), "wire": 0.006})
		_mats["DynamoMatte"] = _mit("eb_mesh", {"paint": Color(0.24, 0.25, 0.25).linear_to_srgb(), "pitch": Vector2(0.05, 0.20), "wire": 0.007})
		_mats["DynamoNetz"] = _mit("eb_mesh", {"paint": Color(0.55, 0.55, 0.54).linear_to_srgb(), "pitch": Vector2(0.12, 0.12), "wire": 0.0035})
		# Fassade: Straßenseite Ost, gegenüber stehen die Bäume des Großen Gartens. 15 Felder zu zwei Scheiben, zehn Reihen
		var glas := {"teilung": 4.1667, "pfosten": 0.07, "sprosse": 1.373, "sprosse_b": 0.055, "rahmen": Color(0.16, 0.17, 0.18), "stock": 4.45, "stock_ab": 4.3, "decke_d": 0.45, "tiefe": 9.0,
			"toenung": 0.34, "durch": Vector3(0.72, 0.92, 0.84), "wand": Vector3(0.30, 0.29, 0.27), "tageskraft": 0.10, "gegen_weg": Vector4(60.0, 60.0, 60.0, 32.0), "gegen_hoch": Vector4(14.0, 14.0, 14.0, 15.0),
			"gegen_park": Vector4(1.0, 1.0, 1.0, 1.0), "gegen_boden": 0.7}
		_mats["DynamoGlas"] = _mit("moderne_glas_fern", glas)
		glas.merge({"teilung": 1.39, "pfosten": 0.06, "sprosse": 0.0, "stock": 0.0, "geschoss": Vector4(0.0, 3.2, 0.0, 0.0), "tiefe": 7.0}, true)
		_mats["DynamoGlasUnten"] = _mit("moderne_glas_fern", glas)
		for k: String in ["DynamoGlas", "DynamoGlasUnten"]:
			Moderne._himmel(_mats[k] as ShaderMaterial)
	if t != null and t.material != null and not _mats.has("DynamoRasen"):
		var rasen := _mit("dynamo_rasen", {})
		for p: String in ["albedo_arr", "rh_arr", "noise_tex"]:
			rasen.set_shader_parameter(p, t.material.get_shader_parameter(p))
		_mats["DynamoRasen"] = rasen
	_schloss.unlock()


func _process(_d: float) -> void:
	# Flutlicht und Räume folgen der Fassadenbeleuchtung der Wahrzeichen, zwischen 1 und 5 Uhr sind sie aus; gerechnet wird nur, wenn sie sich ändert
	var flut := maxf(Landmarks._night_last, 0.0)
	if absf(flut - _stand) < 0.004:
		return
	_stand = flut
	_lampe.visible = flut > 0.02
	_lampe.light_energy = FLUT_LAMPE * flut
	# Die Dämmerung rechnet der Shaderwert night mit, hier zählt nur an oder aus
	for k: String in ["DynamoBau", "DynamoSitz", "DynamoSitzreihe"]:
		(_mats[k] as ShaderMaterial).set_shader_parameter("flutlicht", FLUT if flut > 0.01 else 0.0)
	for k: String in ["DynamoGlas", "DynamoGlasUnten"]:
		(_mats[k] as ShaderMaterial).set_shader_parameter("raum_licht", lerpf(0.10, 0.55, flut))


# --- Gelände ------------------------------------------------------------------------------------------------------------------------------------
# Das Geländemodell kennt unter dem Dach nur eine geglättete Böschung. Spielfeld, Durchfahrt, Umgang und Freitreppen liegen als Modell darüber, das
# Gelände geht eine Handbreit darunter durch.
static func _soll(p: Vector2, h: float) -> float:
	var r := abstand(p)
	var ax := absf(p.x)
	if r < 1.2:
		return -0.20
	if ax > 53.4 and ax < 58.8 and r < 10.5:
		return minf(h, -0.20)                                                  # Portale auf Feldhöhe
	if p.x > -63.8 and p.x < -52.9 and p.y > -75.5 and p.y < -38.0:
		return minf(h, remap(clampf(-p.y, 42.0, 76.0), 42.0, 76.0, 0.05, 0.72) - 0.22)
	if r < 8.0:
		return minf(h, 0.45 + 0.4 * r)
	var t: Array = TREPPEN[0 if p.x < 0.0 else 1]
	if p.y < -52.0 and ax > 62.5:
		var w := clampf((p.y + 76.5) / 18.5, 0.0, 1.0)
		var li := lerpf((t[0] as Vector2).x, (t[2] as Vector2).x, w)
		var re := lerpf((t[1] as Vector2).x, (t[3] as Vector2).x, w)
		# Kassenplatz zwischen Fassade und Treppe: eben auf Gehweghöhe. Ein Meter unter der Treppe gehört dazu, sonst ragt die Böschung durch ihre Wange
		var innen := p.x > re - 1.1 if p.x < 0.0 else p.x < li + 1.1
		if innen and not (r < 40.3 and p.y > -58.5 and ax > 88.0):
			return minf(h, 0.80 if p.x < 0.0 else 0.95 + 0.035 * (ax - 62.5))
		if p.x > li and p.x < re and p.y > -76.6:
			# am Fuß schließt der Gehweg fast bündig an, sonst ist die erste Stufe zu Fuß nicht zu nehmen
			return minf(h, lerpf(float(t[4]), float(t[5]), w) - clampf((p.y + 76.5) * 0.4, 0.04, 0.55))
	if p.y < -40.0 and p.y > -52.5 and ax > 90.0:
		h = maxf(h, 4.25 - 0.3 * maxf(ax - 102.0, 0.0))                        # hinter dem Podest der Freitreppen fällt das Gelände zu früh ab
	if p.y < -49.5 and p.y > -58.5 and ax > 88.0 and ax < 109.0:
		return minf(h, 4.20)                                                   # Podest oben an der Treppe
	if p.y < -45.0 and ax > 62.5 and r < 34.6 and r > 20.0:
		return minf(h, 0.80 if p.x < 0.0 else 1.10)
	if p.y < -49.5:
		return minf(h, 4.30) if r < 41.0 else h
	# Umgang und Streifen davor: 5 cm unter den Platten, damit Fußgänger der Stadt darauf stehen und der Asphalt des Hofs bündig anschließt.
	# Im Westen endet das an der Stützwand, der Nebenplatz liegt 80 cm tiefer
	if p.y > 81.3:
		return minf(h, 3.62) if p.y > 81.85 and p.x > -85.8 and p.x < 17.2 else h
	if r > 24.0 and r < 41.0:
		return lerpf(4.45, h, 0.0 if p.y > 76.0 and absf(p.x + 10.0) < 75.0 else smoothstep(37.0, 41.0, r))
	return minf(h, 4.30) if r < 41.0 else h


func _hof(t: Terrain, city: Dictionary) -> void:
	## Asphalt der Höfe rund um den Umgang nach dem Luftbild, in der Karte ist die Fläche Splitt. Eine dünne Decke über dem Gelände: An der
	## Bodenmaske der Karte arbeiten terrain.gd und der Zwischenspeicher, von hier aus wäre sie nur mit Eingriffen dort zu ändern
	var rand := PackedVector2Array(HOF)
	var ring: Array = []
	for p in rand:
		var w := MITTE + p.rotated(WINKEL)
		ring.append([w.x, w.y])
	city["boden_frei"] = (city.get("boden_frei", []) as Array) + [[ring]]      # kein Bewuchs (dressing.gd)
	var hoehe := func(p: Vector2) -> float:
		var y := -INF
		for d: Vector2 in [Vector2.ZERO, Vector2(0.8, 0.0), Vector2(-0.8, 0.0), Vector2(0.0, 0.8), Vector2(0.0, -0.8)]:
			var w := MITTE + (p + d).rotated(WINKEL)
			y = maxf(y, t.height_at(w.x, w.y))
		return y + 0.03
	var ecken := PackedVector3Array()
	var uv := PackedVector2Array()
	var hoehen := {}
	for iz in range(-39, 66):
		for ix in range(-63, 52):
			var o := Vector2(ix, iz) * 2.0
			if abstand(o + Vector2.ONE) < 34.6:
				continue
			var feld := PackedVector2Array([o, o + Vector2(2.0, 0.0), o + Vector2(2.0, 2.0), o + Vector2(0.0, 2.0)])
			for teil in Geometry2D.intersect_polygons(feld, rand):
				var folge := Geometry2D.triangulate_polygon(teil)
				for i in range(0, folge.size(), 3):
					var d: Array[Vector2] = [teil[folge[i]], teil[folge[i + 1]], teil[folge[i + 2]]]
					if (d[1] - d[0]).cross(d[2] - d[0]) < 0.0:             # von oben gesehen im Uhrzeigersinn ist vorn
						d = [d[0], d[2], d[1]]
					for p in d:
						if not hoehen.has(p):
							hoehen[p] = hoehe.call(p)
						ecken.append(Vector3(p.x, float(hoehen[p]), p.y))
						uv.append(p)
	if ecken.is_empty():
		return
	var oben := PackedVector3Array()
	oben.resize(ecken.size())
	oben.fill(Vector3.UP)
	var farbe := PackedColorArray()
	farbe.resize(ecken.size())
	farbe.fill(Color(pow(0.088, 1.0 / 2.2), pow(0.087, 1.0 / 2.2), pow(0.085, 1.0 / 2.2), 144.0 / 255.0))      # Bauart 9 Asphalt, kein Flutlicht
	var felder := []
	felder.resize(Mesh.ARRAY_MAX)
	felder[Mesh.ARRAY_VERTEX] = ecken
	felder[Mesh.ARRAY_NORMAL] = oben
	felder[Mesh.ARRAY_TEX_UV] = uv
	felder[Mesh.ARRAY_COLOR] = farbe
	var netz := ArrayMesh.new()
	netz.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, felder)
	netz.surface_set_material(0, _mats["DynamoBau"] as Material)
	var mi := MeshInstance3D.new()
	mi.name = "Hof"
	mi.mesh = netz
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	mi.visibility_range_end = 620.0
	add_child(mi)


static func _formen(h: PackedFloat32Array, w: int, d: int, ox: float, oz: float) -> PackedFloat32Array:
	for z in range(maxi(0, floori(MITTE.y - 130.0 - oz)), mini(d, ceili(MITTE.y + 130.0 - oz) + 1)):
		for x in range(maxi(0, floori(MITTE.x - 130.0 - ox)), mini(w, ceili(MITTE.x + 130.0 - ox) + 1)):
			var p := im_modell(ox + x, oz + z)
			if absf(p.x) < 118.0 and p.y > -78.0 and p.y < 84.0:
				h[z * w + x] = _soll(p, h[z * w + x])
	return h


func _ebnen(t: Terrain) -> void:
	## Sichtbares Raster sofort, Kollisionsraster am Ende des Baus im Kachelfaden (boden_formen, wie moderne.gd)
	_terrain = t
	var ecke := t.center - Vector2.ONE * (t.world_size * 0.5 - 0.5)
	var h := t.heights
	t.heights = PackedFloat32Array()             # einzige Referenz, sonst kopiert jeder Schreibzugriff das ganze Raster
	t.heights = _formen(h, t.grid_w, t.grid_w, ecke.x, ecke.y)


func boden_formen() -> void:
	if _terrain == null or _geformt:
		return
	_geformt = true
	# Gehwege und Treffpunkte rechnet tile.gd erst nach dem Einbau, deshalb kommen die Stellen am Umgang hier dazu
	for i in TREFFS.size():
		if _city.get("hots") is Array:
			(_city["hots"] as Array).append([_welt(TREFFS[i]), fposmod(float(i) * 2.4, TAU), 2])
	var bereich := Rect2(MITTE - Vector2.ONE * 130.0, Vector2.ONE * 260.0)
	for n in _terrain.get_children():
		var bd := n as StaticBody3D
		if bd == null or not String(bd.name).begins_with("TerrainBody_"):
			continue
		var sh := (bd.get_child(0) as CollisionShape3D).shape as HeightMapShape3D
		var w := sh.map_width
		var ecke := Vector2(bd.position.x, bd.position.z) - Vector2.ONE * float(w - 1) * 0.5
		if Rect2(ecke, Vector2.ONE * float(w - 1)).intersects(bereich):
			sh.map_data = _formen(sh.map_data, w, sh.map_depth, ecke.x, ecke.y)


func _enter_tree() -> void:
	boden_formen()
