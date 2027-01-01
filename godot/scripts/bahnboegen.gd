class_name Bahnboegen
extends Presse
## Bahnbögengalerie: Stützmauer der Eisenbahn von der Ammonstraße bis hinter die Magdeburger Straße, mit Bahnhof Dresden Mitte.
##
## Die Wandbilder sind entzerrte Fotos der echten Wand (CC BY-SA 4.0, Urheber in THIRD_PARTY.md und assets/models/presse/LICENSES.md).
## Die Karte kennt hier nur einen Erddamm, dessen steile Kante im Meterraster wellig über den Gehweg läuft. Deshalb wird der Boden vor der
## Mauer auf Straßenhöhe gelegt und dahinter auf Gleishöhe. Der Sprung liegt unter dem Randweg des Modells (tools/blender/presse/bahnboegen.py).

const MODELL := DIR + "bahnboegen.glb"
const MASSE := DIR + "bahnboegen.json"
const HALLE := "DESNATP19o0005Zz"                      # Bahnhof Mitte in der Karte: fensterloser Block ohne Bahnsteige
const GLEISFELD := Rect2(-450.0, -670.0, 70.0, 100.0)   # Damm am Bahnhof Mitte, auf Fotos steht dort kein Baum
const NAH_MAUER := 130.0
const FERN_MAUER := 2600.0
const BAHNSTEIN := {
	"BahnStein": [[0.405, 0.325, 0.222], [0.262, 0.211, 0.148], [0.120, 0.101, 0.079], {"fuge": 0.008, "bosse": 0.014, "quader": Vector2(0.86, 0.31), "ton": 0.27, "streu": 0.30, "schwarz": 0.08, "neu": 0.05, "wolken": 1.1, "kipp": 0.12, "schar": 0.4, "fahnen": 0.22}],
	"BahnRuss": [[0.170, 0.142, 0.106], [0.095, 0.080, 0.062], [0.042, 0.037, 0.031], {"fuge": 0.008, "bosse": 0.014, "quader": Vector2(0.86, 0.31), "ton": 0.25, "streu": 0.3, "schwarz": 0.15, "neu": 0.0, "wolken": 1.1}],
	"BahnQuader": [[0.470, 0.400, 0.280], [0.365, 0.308, 0.214], [0.175, 0.149, 0.112], {"fuge": 0.006, "bosse": 0.003, "quader": Vector2(1.05, 0.42), "ton": 0.13, "streu": 0.16, "schwarz": 0.01, "neu": 0.05, "wolken": 0.8, "fahnen": 0.28}],
	"BahnBosse": [[0.300, 0.240, 0.165], [0.180, 0.145, 0.104], [0.085, 0.072, 0.058], {"fuge": 0.0, "bosse": 0.03, "quader": Vector2(1.55, 0.56), "korn": 1.0, "ton": 0.2, "schwarz": 0.12, "neu": 0.0, "wolken": 1.2, "fahnen": 0.3}],
	"BahnBeton": [[0.360, 0.345, 0.310], [0.265, 0.252, 0.225], [0.120, 0.113, 0.100], {"fuge": 0.004, "quader": Vector2(3.0, 9.0), "korn": 0.6, "ton": 0.05, "wolken": 0.9, "fahnen": 0.6}],
	"BahnBruch": [[0.330, 0.270, 0.188], [0.222, 0.182, 0.130], [0.100, 0.084, 0.066], {"fuge": 0.012, "bosse": 0.018, "quader": Vector2(0.52, 0.27), "unruhe": 0.05, "ton": 0.28, "streu": 0.32, "schwarz": 0.10, "neu": 0.03, "wolken": 1.1, "fahnen": 0.25}],
	"BahnPutz": [[0.560, 0.540, 0.480], [0.455, 0.436, 0.382], [0.230, 0.216, 0.185], {"fuge": 0.0, "korn": 0.5, "ton": 0.0, "wolken": 0.9, "fahnen": 0.5}],
	"BahnPflaster": [[0.235, 0.225, 0.210], [0.165, 0.158, 0.146], [0.085, 0.081, 0.074], {"fuge": 0.010, "bosse": 0.012, "quader": Vector2(0.16, 0.16), "ton": 0.30, "streu": 0.25, "schar": 0.0, "neu": 0.0}],
}

# Bahnsteigbelag und Dachuntersicht: COLOR.r Helligkeit, COLOR.g Plattenfugen an/aus, COLOR.b Leuchte, COLOR.a überdacht. Die Leuchtenbänder unter den Dächern sind
# keine Lichter, ihr Schein steht nachts als Eigenleuchten auf Belag und Untersicht
const STEIG_CODE := """shader_type spatial;
global uniform float night;
global uniform float wetness;
void fragment() {
	float reihe = floor(UV.y / 0.4);
	vec2 p = vec2(UV.x / 0.6 + mod(reihe, 2.0) * 0.5, UV.y / 0.4);
	vec2 rand = min(fract(p), 1.0 - fract(p)) * vec2(0.6, 0.4);
	float px = max(max(fwidth(UV.x), fwidth(UV.y)), 0.0005);
	float fuge = (1.0 - smoothstep(0.004, 0.004 + px, min(rand.x, rand.y))) * clamp(0.010 / px, 0.0, 1.0);
	float ton = fract(sin(dot(mod(vec2(floor(p.x), reihe), 97.0), vec2(12.99, 78.23))) * 4375.5);
	float nass = wetness * (1.0 - COLOR.a) * COLOR.g;
	vec3 farbe = COLOR.r * vec3(1.0, 0.96, 0.88) * mix(1.0, (0.88 + 0.24 * ton) * (1.0 - 0.45 * fuge), COLOR.g) * (1.0 - 0.35 * nass);
	ALBEDO = farbe;
	ROUGHNESS = mix(0.86, 0.30, nass);
	// Unter jeder Leuchte etwas heller, dazwischen dunkler, sonst wirkt die Fläche nachts wie ausgeschnitten
	float schein = 0.075 + 0.045 * cos(UV.x * 6.2832 / 6.5);
	EMISSION = farbe * vec3(1.0, 0.95, 0.84) * ((schein * COLOR.a + 1.6 * COLOR.b) * night);
}
"""

# Blick in den Personentunnel hinter Bogen 31: dort brennt auch am Tag Licht
const TUNNEL_CODE := """shader_type spatial;
global uniform float night;
uniform sampler2D bild : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
void fragment() {
	vec3 farbe = texture(bild, UV).rgb;
	ALBEDO = farbe * 0.5;
	ROUGHNESS = 0.7;
	EMISSION = farbe * mix(0.30, 0.42, night);
}
"""
const GALERIE := {"GalerieSued": "galerie_sued.webp", "GalerieNord": "galerie_nord.webp"}

static var _masse := {}
static var _bereiche: Array = []                       # je Mauerabschnitt der umschließende Bereich

var _terrain: Terrain
var _geformt := false


static func anlegen(tile: Tile, noise: Texture2D) -> void:
	## Vor den Straßen und Gebäuden der Kachel: Boden, Karte und Netze
	if World.quitting or Vector2i(tile.e_km, tile.n_km) != KACHEL or not ResourceLoader.exists(MODELL):
		return
	var js: Variant = JSON.parse_string(FileAccess.get_file_as_string(MASSE))
	var szene := load(MODELL) as PackedScene
	if szene == null or not js is Dictionary:
		push_warning("Bahnbögen: Modell oder Maße fehlen, der Damm der Karte bleibt")
		return
	_vorbereiten(js)
	werkstoffe(noise)
	_werkstoffe_mauer(noise)
	var modul := Bahnboegen.new()
	modul.name = "Bahnboegen"
	modul._terrain = tile.terrain
	var t := tile.terrain
	var ecke := t.center - Vector2.ONE * (t.world_size * 0.5 - 0.5)
	var h := t.heights
	t.heights = PackedFloat32Array()                   # einzige Referenz, sonst kopiert jeder Schreibzugriff das ganze Raster
	t.heights = _ebnen(h, t.grid_w, t.grid_w, ecke.x, ecke.y)
	var root := szene.instantiate()
	modul.setzen(root, Vector3.ZERO, NAH_MAUER, FERN_MAUER)
	root.free()
	modul._gruen(js["gruen"])
	for k: Array in js["trocken"]:                     # unter den Gleisen und den Bahnsteigdächern fällt kein Regen
		var kasten := Node3D.new()
		kasten.add_to_group("trocken")
		kasten.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(float(k[3]))) * Basis.from_scale(Vector3(k[4], k[5], k[6])), Vector3(k[0], k[1], k[2]))
		modul.add_child(kasten)
	_gleise(tile.city.get("rails", []), t.heights, t.grid_w, ecke)
	tile.city["buildings"] = (tile.city["buildings"] as Array).filter(func(b: Dictionary) -> bool: return String(b.get("gid", "")) != HALLE)
	tile.city["barriers"] = (tile.city["barriers"] as Array).filter(func(b: Dictionary) -> bool: return not _ersetzt(b))
	# Bäume auf der Mauer und zwischen den Gleisen am Bahnhof Mitte entfallen, Laternen und Fahrdrahtmasten rücken so weit vor, dass sie frei neben dem Kranz stehen
	tile.city["trees"] = (tile.city["trees"] as Array).filter(func(b: Array) -> bool:
		var ort := Vector2(b[0], b[1])
		return _abstand(ort)[0] > 3.4 and not (float(b[2]) > 4.0 and GLEISFELD.has_point(ort)))
	for liste: String in ["lamps", "tram_poles"]:
		for e: Array in tile.city.get(liste, []):
			var p := Vector2(e[0], e[1])
			var q := _abstand(p)
			if q[0] < 3.4:
				var kanzel := (_masse["kanzeln"] as Array).any(func(m: Array) -> bool: return p.distance_to(Vector2(m[0], m[1])) < 3.6)
				p -= (q[2] as Vector2) * (float(q[1]) + (2.8 if kanzel else 1.75))
				e[0] = p.x
				e[1] = p.y
			if q[0] < 10.0:                            # Fußhöhe der Karte: auf dem früheren Hang
				e[2] = minf(e[2], float(q[3]) + 0.02)
	tile._mods.append(modul)


func _gruen(l: Array) -> void:
	## Bewuchs am Fuß von Bogen 1, neben Bogen 14, an der Westmauer und auf der Krone nördlich der Magdeburger Straße
	var rng := RandomNumberGenerator.new()
	rng.seed = 41
	var gruppen := {}
	for g: Array in l:
		var k := float(g[3])
		var schluessel := [["strauch_a", "strauch_b", "strauch_c"][rng.randi() % 3], floori(float(g[2]) / 60.0)]
		if not gruppen.has(schluessel):
			gruppen[schluessel] = []
		(gruppen[schluessel] as Array).append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(k, k * rng.randf_range(0.85, 1.15), k)), Vector3(g[0], g[1], g[2])))
	for s: Array in gruppen:
		GroundCover.add_shrubs(self, s[0], gruppen[s], RenderUtil.half_extent(gruppen[s]) + 4.0, 260.0)


static func _gleise(gleise: Array, h: PackedFloat32Array, w: int, ecke: Vector2) -> void:
	## Über dem Durchgang und den tiefen Bögen liegt das Gelände 6 m tiefer. Ein Gleisstück, das genau am Rand der Mulde liegt, folgte ihm nach unten und
	## fehlte oben. Stützpunkte am Rand und am Fuß des Hangs trennen die Stücke so, dass jedes auf seiner Seite die richtige Höhe findet (roads.gd _rail)
	var mulden: Array[Rect2] = []
	for m: Dictionary in _masse["mulden"]:
		var r := Rect2(Vector2(m["p"][0][0], m["p"][0][1]), Vector2.ZERO)
		for q: Array in m["p"]:
			r = r.expand(Vector2(q[0], q[1]))
		mulden.append(r.grow(2.5))
	for g: Dictionary in gleise:
		if bool(g["bridge"]):
			continue
		var punkte: Array = g["pts"]
		var neu: Array = []
		for i in punkte.size():
			neu.append(punkte[i])
			if i == punkte.size() - 1:
				break
			var a := Vector3(punkte[i][0], punkte[i][2], punkte[i][1])
			var b := Vector3(punkte[i + 1][0], punkte[i + 1][2], punkte[i + 1][1])
			var r := Rect2(a.x, a.z, 0.0, 0.0).expand(Vector2(b.x, b.z)).grow(0.1)
			if not mulden.any(func(m: Rect2) -> bool: return m.intersects(r)):
				continue
			var zahl := maxi(1, ceili(a.distance_to(b) / 0.1))
			var letzte := 0                            # letzte Stelle, deren Lage feststeht: 1 oben auf dem Damm, 2 unten in der Mulde
			var lage := 0
			for k in zahl + 1:
				var q := a.lerp(b, float(k) / zahl)
				var tief := q.y - _hoehe(h, w, q.x - ecke.x, q.z - ecke.y)
				var hier := 1 if tief < 0.04 else (2 if tief > 4.5 else 0)
				if hier == 0:
					continue
				if lage != 0 and hier != lage:
					for e: int in [letzte, k]:
						var z := a.lerp(b, float(e) / zahl)
						neu.append([z.x, z.z, z.y])
				lage = hier
				letzte = k
		g["pts"] = neu


static func _hoehe(h: PackedFloat32Array, w: int, x: float, z: float) -> float:
	var c := clampf(x, 0.0, w - 1.001)
	var r := clampf(z, 0.0, w - 1.001)
	var i := int(r) * w + int(c)
	return lerpf(lerpf(h[i], h[i + 1], c - int(c)), lerpf(h[i + w], h[i + w + 1], c - int(c)), r - int(r))


static func _abstand(p: Vector2) -> Array:
	## [Maß für die Nähe, Abstand hinter der Flucht, Richtung zu den Gleisen, Bodenhöhe]. Das Maß bleibt unter 3,4 von 1,6 m vor bis 3,3 m hinter der
	## Mauer und unter 10 auf dem Streifen davor, der auf Straßenhöhe gelegt wird
	for i in _bereiche.size():
		if not (_bereiche[i] as Rect2).has_point(p):
			continue
		var l: Array = _masse["mauer"][i]["punkte"]
		for j in l.size() - 1:
			var a := Vector2(l[j][0], l[j][1])
			var b := Vector2(l[j + 1][0], l[j + 1][1])
			var u := (b - a).normalized()
			var n := Vector2(u.y, -u.x)
			var s := (p - a).dot(u)
			var t := (p - a).dot(n)
			var lang := a.distance_to(b)
			if s >= 0.0 and s <= lang and t > -float(_masse["mauer"][i]["vor"]) and t < 3.3:
				return [absf(t) if t > -1.6 else 9.0, t, n, lerpf(l[j][2], l[j + 1][2], s / lang)]
	return [INF, 0.0, Vector2.ZERO, 0.0]


static func _vorbereiten(js: Dictionary) -> void:
	_schloss.lock()
	if _masse.is_empty():
		for m: Dictionary in js["mauer"]:
			var r := Rect2(Vector2(m["punkte"][0][0], m["punkte"][0][1]), Vector2.ZERO)
			for p: Array in m["punkte"]:
				r = r.expand(Vector2(p[0], p[1]))
			_bereiche.append(r.grow(8.0))
		_masse = js
	_schloss.unlock()


static func _werkstoffe_mauer(noise: Texture2D) -> void:
	_schloss.lock()
	if not _mats.has("BahnSteig"):
		for nm: String in BAHNSTEIN:
			_mats[nm] = stein(noise, BAHNSTEIN[nm])
		for nm: String in GALERIE:
			var bild := ShaderMaterial.new()
			bild.shader = load("res://shaders/presse_bild.gdshader")
			bild.set_shader_parameter("bilder", load(DIR + String(GALERIE[nm])))
			bild.set_shader_parameter("korn_tex", TexLib.texture("plaster_a", "normal"))
			_mats[nm] = bild
		var tunnel := ShaderMaterial.new()
		tunnel.shader = WERKSTOFF_VORRAT.eigener(TUNNEL_CODE)
		tunnel.set_shader_parameter("bild", load(DIR + "tunnel.webp"))
		_mats["BahnTunnel"] = tunnel
		# Schotter wie auf den Bahnbrücken, im Ton des Gleisbetts daneben
		var schotter := TexLib.tri_material("gravel", 0.7).duplicate() as StandardMaterial3D
		schotter.albedo_color = Color(0.80, 0.73, 0.66)
		_mats["BahnSchotter"] = schotter
		var belag := ShaderMaterial.new()
		belag.shader = WERKSTOFF_VORRAT.eigener(STEIG_CODE)
		_mats["BahnSteig"] = belag
	_schloss.unlock()


static func _ersetzt(b: Dictionary) -> bool:
	## Stützmauern der Karte, die mindestens zur Hälfte auf der Flucht des Modells stehen, und die glatte Hofwand südlich der Jahnstraße
	if (_masse["hof"] as Array).any(func(q: Array) -> bool: return Vector2(q[0], q[1]).distance_to(Vector2(b["pts"][0][0], b["pts"][0][1])) < 0.3):
		return true
	if String(b.get("kind", "")) != "retaining_wall":
		return false
	var nah := 0
	for q: Array in b["pts"]:
		var p := Vector2(q[0], q[1])
		for i in _bereiche.size():
			if not (_bereiche[i] as Rect2).has_point(p):
				continue
			var l: Array = _masse["mauer"][i]["punkte"]
			if range(l.size() - 1).any(func(j: int) -> bool: return Geometry2D.get_closest_point_to_segment(p, Vector2(l[j][0], l[j][1]), Vector2(l[j + 1][0], l[j + 1][1])).distance_to(p) < 5.0):
				nah += 1
				break
	return nah * 2 >= (b["pts"] as Array).size()


static func _ebnen(h: PackedFloat32Array, w: int, d: int, ox: float, oz: float) -> PackedFloat32Array:
	## ox, oz: Weltlage des ersten Rasterpunkts. Gilt für das sichtbare Raster und für die Kollision
	var feld := Rect2(ox, oz, w - 1, d - 1)
	for i in _bereiche.size():
		if not feld.intersects(_bereiche[i]):
			continue
		var m: Dictionary = _masse["mauer"][i]
		var l: Array = m["punkte"]
		var grenze := float(m["grenze"])
		var vor := float(m["vor"])
		for j in l.size() - 1:
			var a := Vector2(l[j][0], l[j][1])
			var b := Vector2(l[j + 1][0], l[j + 1][1])
			var lang := a.distance_to(b)
			var u := (b - a) / lang
			var n := Vector2(u.y, -u.x)                # hinter die Mauer, zu den Gleisen
			# offenes Ende an einer Brücke: daneben liegt der Boden auch hinter der Flucht unten, bis unter den Randweg des Modells
			var auf0 := float(m["auf"][0]) if j == 0 else 0.0
			var auf1 := float(m["auf"][1]) if j == l.size() - 2 else 0.0
			var a0 := a - u * auf0
			var b0 := b + u * auf1
			var r := Rect2(a0 - n * vor, Vector2.ZERO).expand(b0 - n * vor).expand(a0 + n * 6.6).expand(b0 + n * 6.6)
			for z in range(maxi(0, ceili(r.position.y - oz)), mini(d - 1, floori(r.end.y - oz)) + 1):
				for x in range(maxi(0, ceili(r.position.x - ox)), mini(w - 1, floori(r.end.x - ox)) + 1):
					var q := Vector2(ox + x, oz + z) - a
					var s := q.dot(u)
					var t := q.dot(n)
					var offen := (auf0 > 0.0 and s < 1.45) or (auf1 > 0.0 and s > lang - 1.45)
					if s < -maxf(auf0, 0.3) or s > lang + maxf(auf1, 0.3) or t < -vor or t > (6.6 if offen else 5.6):
						continue
					var k := z * w + x
					var f := clampf(s / lang, 0.0, 1.0)
					if t <= grenze or offen:
						h[k] = minf(h[k], lerpf(l[j][2], l[j + 1][2], f))
					else:
						h[k] = lerpf(l[j][3], l[j + 1][3], f)
	for m: Dictionary in _masse["mulden"]:             # Durchgang und tiefe Bögen, oben vom Randweg des Modells gedeckt
		h = _flaeche(h, w, d, ox, oz, m["p"], m["y"])
	for st: Array in _masse["steige"]:
		h = _flaeche(h, w, d, ox, oz, st, 5.0)
	return h


static func _flaeche(h: PackedFloat32Array, w: int, d: int, ox: float, oz: float, umriss: Array, y: float) -> PackedFloat32Array:
	## Boden im Umriss höchstens auf y
	var p := PackedVector2Array()
	for q: Array in umriss:
		p.append(Vector2(q[0], q[1]))
	var r := Rect2(p[0], Vector2.ZERO)
	for q in p:
		r = r.expand(q)
	for z in range(maxi(0, ceili(r.position.y - oz)), mini(d - 1, floori(r.end.y - oz)) + 1):
		for x in range(maxi(0, ceili(r.position.x - ox)), mini(w - 1, floori(r.end.x - ox)) + 1):
			if h[z * w + x] > y and Geometry2D.is_point_in_polygon(Vector2(ox + x, oz + z), p):
				h[z * w + x] = y
	return h


func _enter_tree() -> void:
	boden_formen()


func boden_formen() -> void:
	## Kollisionsraster, am Ende des Baus im Kachelfaden (tile.gd), sonst beim Einhängen
	if _terrain == null or _geformt:
		return
	_geformt = true
	for n in _terrain.get_children():
		var bd := n as StaticBody3D
		if bd == null or not String(bd.name).begins_with("TerrainBody_"):
			continue
		var sh := (bd.get_child(0) as CollisionShape3D).shape as HeightMapShape3D
		var ecke := Vector2(bd.position.x, bd.position.z) - Vector2.ONE * float(sh.map_width - 1) * 0.5
		var feld := Rect2(ecke, Vector2.ONE * float(sh.map_width - 1))
		if _bereiche.any(func(r: Rect2) -> bool: return feld.intersects(r)):
			sh.map_data = _ebnen(sh.map_data, sh.map_width, sh.map_depth, ecke.x, ecke.y)
