class_name CarModel
extends RefCounted
## Lädt ein Fahrzeug-Modell und setzt die Spiel-Materialien (Lack, Anbauteile, Glas, Leuchten).
##
## Neue Pkw (tools/blender/cars_build.py) tragen nur vier Materialien: CarPaint, CarDetail (Teilnummer in UV.x), Glass
## und LampEmit (Leuchtenart in UV.x), dazu eingebackene Verdeckung in UV2.x und ein Fernmodell im Knoten „Far“.
## Ältere Modelle und Busse haben je Leuchtenart ein eigenes Material; beides funktioniert.

const DIR := "res://assets/models/cars/"
const FAR_DIST := 55.0           # ab hier zeigt der Verkehr das Fernmodell
# Innenraum des Verkehrs früher ausdünnen: Von rund 13.000 Dreiecken bleiben ab etwa 4 m die Hälfte und ab etwa 15 m ein Viertel
# (Full HD, 60 Grad). Hinter getönten Scheiben sind Nähte, Griffe und Hebel dort nicht mehr zu erkennen.
const INNER_LOD := 0.36
static var _glass: ShaderMaterial
static var shared_emit := {}     # Name -> Array[StandardMaterial3D] (nur Altbestand)
static var _szenen := {}          # Datei -> PackedScene, vorladen() füllt es im Ladebildschirm
static var _ai_paint := {}       # Farbe (html) + Art -> Material
static var _ai_light := {}       # Art -> ShaderMaterial (car_lights.gdshader), "detail" -> ShaderMaterial
static var ai_emit := {}         # "InteriorEmit"/"DestinationEmit" -> StandardMaterial3D (Bus)

const LAMP_KIND := {"LampEmit": -1, "HeadlightEmit": 0, "IndicatorEmit": 1, "TaillightEmit": 2, "BrakeLightEmit": 3,
	"DaylightEmit": 4, "ReverseEmit": 5, "TaxiSignEmit": 6, "LampWell": 7}


static func glass_material() -> ShaderMaterial:
	if _glass == null:
		_glass = ShaderMaterial.new()
		_glass.resource_name = "Glass"
		_glass.shader = load("res://shaders/car_glass.gdshader")
		CarSky.attach(_glass)
	return _glass


## Glas für Busse und Altbestand: deren UV tragen keine Glasart
static func plain_glass() -> ShaderMaterial:
	if not _ai_light.has("glass"):
		var m := CarSky.attach(glass_material().duplicate() as ShaderMaterial)
		m.set_shader_parameter("kinds", 0.0)
		m.set_shader_parameter("tint", 0.50)         # Durchlass 0,7 je Weg: Mit 0,34 sahen die großen Scheiben wie Öffnungen aus
		_ai_light["glass"] = m
	return _ai_light["glass"]


# Teile von Bussen, Bahnen und Altbestand: Materialname -> [Schmutz, Rost, Narbung]. Farbe und Rauheit kommen aus dem Modell.
const PART_LOOK := {"PlasticBlack": [1.0, 0.0, 1.0], "BlackGloss": [0.6, 0.0, 0.0], "RoofUnit": [1.3, 0.0, 0.0], "Rim": [0.8, 0.0, 0.0],
	"BrakeDisc": [1.0, 1.0, 0.0], "Rubber": [0.8, 0.0, 1.0], "Bellows": [1.0, 0.0, 1.0], "TramBlack": [0.7, 0.0, 0.0],
	"TramBand": [0.7, 0.0, 0.0], "TramBumper": [1.0, 0.0, 1.0], "TramGrey": [1.3, 0.0, 0.0], "Steel": [0.6, 1.0, 0.0], "TramBogie": [1.2, 1.0, 0.0]}


## Material mit Betriebsspuren zu einem einfarbigen Modellmaterial (null, wenn keines vorgesehen ist)
static func part_material(src: Material) -> ShaderMaterial:
	var nm := String(src.resource_name)
	var m0 := src as StandardMaterial3D
	if m0 == null or not PART_LOOK.has(nm) or m0.albedo_texture != null:
		return null
	var key := "part_%s_%s" % [nm, m0.albedo_color.to_html(false)]
	if not _ai_light.has(key):
		var look: Array = PART_LOOK[nm]
		var m := ShaderMaterial.new()
		m.resource_name = nm
		m.shader = load("res://shaders/vehicle_part.gdshader")
		m.set_shader_parameter("albedo", m0.albedo_color)
		m.set_shader_parameter("rough", m0.roughness)
		m.set_shader_parameter("metal", m0.metallic)
		m.set_shader_parameter("dirty", look[0])
		m.set_shader_parameter("rust", look[1])
		m.set_shader_parameter("grain", look[2])
		if nm == "Rim":
			m.set_shader_parameter("rim", 1.0)
			CarSky.attach(m)
		_ai_light[key] = m
	return _ai_light[key]


## Fahrgastraum: nachts vom Shader beleuchtet
static func bus_interior(src: Material) -> Material:
	var m0 := src as StandardMaterial3D
	if m0 == null:
		return src
	var key := "bus_" + String(src.resource_name)
	if not _ai_light.has(key):
		var m := ShaderMaterial.new()
		m.resource_name = src.resource_name
		m.shader = load("res://shaders/bus_interior.gdshader")
		m.set_shader_parameter("albedo", m0.albedo_color)
		if m0.albedo_texture != null:
			m.set_shader_parameter("tex", m0.albedo_texture)
		m.set_shader_parameter("rough", m0.roughness)
		m.set_shader_parameter("metal", m0.metallic)
		m.set_shader_parameter("art", float({"Interior": 1, "InteriorSeat": 2}.get(String(src.resource_name), 0)))
		_ai_light[key] = m
	return _ai_light[key]


## Autolack. baked = Modell bringt Verdeckung in UV2 mit; ohne diese Angabe würde UV2 = 0 alles schwärzen.
static func paint_material(color: Color, metallic: float = 0.55, baked: bool = false) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.resource_name = "CarPaint"
	m.shader = load("res://shaders/car_paint.gdshader")
	m.set_shader_parameter("paint", color)
	m.set_shader_parameter("flake", clampf(metallic * 1.4, 0.0, 1.0))
	m.set_shader_parameter("baked_ao", 1.0 if baked else 0.0)
	m.set_shader_parameter("road_gain", ROAD_GAIN[_gfx])
	_paints.append(weakref(m))
	return CarSky.attach(m)


## Grafikstufe gewechselt. Die Lackshader rechnen die besonnte Fahrbahn unter dem Horizont selbst dazu, solange SDFGI fehlt
## (Niedrig: Spiegelung und Streulicht, Mittel: halbe Spiegelung neben SSR). Mit SDFGI wäre sie doppelt enthalten.
const ROAD_GAIN := [Vector2(1.0, 1.0), Vector2(0.5, 1.0), Vector2.ZERO]
static var _gfx := 2
static var _paints: Array[WeakRef] = []

static func set_quality(q: int) -> void:
	_gfx = clampi(q, 0, 2)
	_paints = _paints.filter(func(w: WeakRef) -> bool: return w.get_ref() != null)
	for w in _paints:
		(w.get_ref() as ShaderMaterial).set_shader_parameter("road_gain", ROAD_GAIN[_gfx])
	for k in CarStages.cache:
		if String(k).begins_with("mat_mid") or String(k).begins_with("mat_hull"):
			(CarStages.cache[k] as ShaderMaterial).set_shader_parameter("road_gain", ROAD_GAIN[_gfx])


## Kunststoff, Gummi, Felgen, Chrom, Innenraum und Kennzeichen in einem Material
static func detail_material(baked := true) -> ShaderMaterial:
	var key := "detail" if baked else "detail_plain"
	if not _ai_light.has(key):
		var m := ShaderMaterial.new()
		m.resource_name = "CarDetail"
		m.shader = load("res://shaders/car_detail.gdshader")
		m.set_shader_parameter("plates", load("res://assets/textures/cars/plates.png"))
		m.set_shader_parameter("baked_ao", 1.0 if baked else 0.0)
		_ai_light[key] = CarSky.attach(m)
	return _ai_light[key]


static func _light_mat(kind: int) -> ShaderMaterial:
	if not _ai_light.has(kind):
		var m := ShaderMaterial.new()
		m.resource_name = "LampEmit"
		m.shader = load("res://shaders/car_lights.gdshader")
		m.set_shader_parameter("kind", kind)
		m.set_shader_parameter("plates", load("res://assets/textures/cars/plates.png"))
		_ai_light[kind] = m
	return _ai_light[kind]


## Lichtkegel des Abblendlichts. Lichtverteilung als Projektorbild: waagerechte Hell-Dunkel-Grenze, zum rechten
## Fahrbahnrand ansteigend, hellste Stelle knapp unter der Grenze (dadurch bleibt die Fahrbahn gleichmäßig hell).
## Projektorbilder brauchen in Godot eingeschaltete Schatten; ein Kegel ersetzt deshalb beide Scheinwerfer.
const BEAM_ANGLE := 34.0


static func beam_texture() -> ImageTexture:
	if not _ai_light.has("beam"):             # liegt hier, weil main.gd dieses Feld beim Beenden leert
		var n := 256
		var img := Image.create(n, n, false, Image.FORMAT_RGB8)
		var tn := tan(deg_to_rad(BEAM_ANGLE))
		for y in n:
			for x in n:
				var h := rad_to_deg(atan((float(x) + 0.5) / n * 2.0 - 1.0) * tn)
				var v := rad_to_deg(atan((1.0 - (float(y) + 0.5) / n * 2.0) * tn))
				var cut := -0.6 + clampf(h, 0.0, 8.0) * 0.26
				var i := exp(-pow((h - 1.5) / 8.0, 2.0) - pow((v + 1.6) / 2.6, 2.0))
				i += 0.36 * exp(-pow(h / 17.0, 2.0) - pow((v + 2.6) / 4.2, 2.0))
				i += 0.07 * exp(-pow(h / 24.0, 2.0) - pow((v + 10.0) / 8.0, 2.0))
				var edge := smoothstep(cut + 0.55, cut - 0.55, v)
				i = i * edge + 0.012 * exp(-pow(h / 22.0, 2.0) - pow(v / 14.0, 2.0))
				i *= smoothstep(BEAM_ANGLE, BEAM_ANGLE - 9.0, Vector2(h, v).length())
				var fringe := edge * (1.0 - edge) * 1.2          # leichter Farbsaum an der Hell-Dunkel-Grenze
				i = clampf(i / 1.4, 0.0, 1.0)
				img.set_pixel(x, y, Color(i * (1.0 - 0.25 * fringe), i, i * (1.0 + 0.35 * fringe)).clamp())
		_ai_light["beam"] = ImageTexture.create_from_image(img)
	return _ai_light["beam"]


## Einfacher Lichtfleck vor KI-Autos: ohne Schatten und Projektor, nur in der Nähe
static func ai_beam(front: float) -> SpotLight3D:
	var sl := SpotLight3D.new()
	sl.position = Vector3(0, 0.66, -front + 0.15)
	sl.rotation_degrees = Vector3(-5.5, 0, 0)
	sl.spot_range = 26.0
	sl.spot_angle = 30.0
	sl.spot_angle_attenuation = 1.6
	sl.spot_attenuation = 0.7
	sl.light_color = Color(1.0, 0.95, 0.86)
	sl.light_energy = 6.0
	sl.light_specular = 0.4
	sl.shadow_enabled = false
	sl.distance_fade_enabled = true
	sl.distance_fade_begin = 60.0
	sl.distance_fade_length = 25.0
	return sl


static func lamp_material() -> ShaderMaterial:
	return _light_mat(-1)


## Wiederverwendetes Modell (parkende Autos) umlackieren
static func repaint(root: Node, paint: Color, num: float) -> void:
	for n in root.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		mi.set_instance_shader_parameter("car_seed", num)
		for i in mi.mesh.get_surface_count():
			if String(mi.mesh.surface_get_material(i).resource_name) == "CarPaint":
				mi.set_surface_override_material(i, _shared_paint(paint, has_baked_ao(mi.mesh, i)))


static func _shared_paint(paint: Color, baked: bool) -> ShaderMaterial:
	var k := paint.to_html(false) + ("b" if baked else "")
	if not _ai_paint.has(k):
		_ai_paint[k] = paint_material(paint, 0.55, baked)
	return _ai_paint[k]


## Bewegte Fahrzeuge empfangen globale Beleuchtung (Licht und Spiegelung der Häuserzeilen), werden aber nicht in
## die SDFGI-Felder gerastert. Mit GI_MODE_DISABLED spiegelten sie nur den freien Himmel: dunkle Autos leuchteten
## in engen Straßen seitlich grau.
static func gi_receive(root: Node) -> void:
	if root == null:
		return
	var stack: Array = [root]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		if n is GeometryInstance3D:
			(n as GeometryInstance3D).gi_mode = GeometryInstance3D.GI_MODE_DYNAMIC
		stack.append_array(n.get_children())


static func has_baked_ao(mesh: Mesh, surface: int) -> bool:
	return mesh is ArrayMesh and ((mesh as ArrayMesh).surface_get_format(surface) & Mesh.ARRAY_FORMAT_TEX_UV2) != 0


## Schattenwurf des Nahmodells: Neuere Pkw bringen dafür einen eigenen Körper mit (Knoten „Shade“, tools/blender/cars_shade.py).
## Er ist geschlossen, liegt knapp unter dem Blech und hat ein Hundertstel der Dreiecke. Die Karosserie selbst verschattete sich
## in Zacken, und durch ihren einseitigen Boden fiel Sonne auf die Straße. Reifen werfen weiter selbst (Lenkeinschlag, Federung).
## on = false gibt den Schatten an die Karosserie zurück, etwa wenn sie verbeult ist und der Körper nicht mehr passt.
## Rückgabe: hat das Modell einen solchen Körper?
static func shade_only(root: Node, on := true) -> bool:
	var sh := root.find_child("Shade", true, false) as MeshInstance3D
	if sh == null:
		return false
	sh.visible = on
	sh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	sh.lod_bias = 20.0                       # vereinfacht stünde er stellenweise über das Blech hinaus
	for n in ["Body", "Glass", "Interior", "Lights"]:
		var mi := root.find_child(n, true, false) as MeshInstance3D
		if mi != null:
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if n == "Body" and not on else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# Auflieger eines Sattelzugs: eigener Körper, der auch bei verbeulter Zugmaschine passt
	var rs := root.find_child("Rear_Shade", true, false) as MeshInstance3D
	if rs != null:
		rs.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		rs.lod_bias = 20.0
		for n in ["Rear_Body", "Rear_Lights"]:
			var mi := root.find_child(n, true, false) as MeshInstance3D
			if mi != null:
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return true


## Leitungen zwischen Zugmaschine und Auflieger: {hoses, rear, plug, rest} oder leer, wenn das Modell keine hat
static func hoses(root: Node) -> Dictionary:
	var h := root.find_child("Hoses", true, false) as Node3D
	var p := root.find_child("HosePlug", true, false) as Node3D
	if h == null or p == null:
		return {}
	var rear := p.get_parent() as Node3D
	var v := rear.position + p.position - h.position
	return {"hoses": h, "rear": rear, "plug": p, "rest": Vector2(v.x, v.z).length()}


## Nach jedem Drehen des Aufliegers aufrufen: Die Wendelleitungen drehen und strecken sich zum Stecker am Auflieger.
## Bei starkem Knick liegt dessen vordere Ecke zwischen beiden Enden. Dann wandert das Ende zu dieser Ecke, damit die Leitungen
## sichtbar um sie herumführen statt durch den Aufbau.
static func stretch_hoses(d: Dictionary) -> void:
	if d.is_empty() or not (d["hoses"] as Node3D).is_visible_in_tree():
		return
	var h: Node3D = d["hoses"]
	var rear: Node3D = d["rear"]
	var end: Vector3 = (d["plug"] as Node3D).position
	var w := rear.rotation.y
	end.x = lerpf(lerpf(end.x, 1.24, smoothstep(0.24, 0.42, w)), -1.24, smoothstep(0.78, 1.0, -w))
	var v: Vector3 = rear.transform * end - h.position
	h.basis = Basis(Vector3.UP, atan2(v.x, v.z)) * Basis.from_scale(Vector3(1.0, 1.0, maxf(Vector2(v.x, v.z).length() / float(d["rest"]), 0.2)))


## Setzt die Materialien eines Netzes. Rückgabe: enthält das Netz Leuchten?
static func _dress(mi: MeshInstance3D, paint_of: Callable) -> bool:
	var has_light := false
	var bus := false                                  # „Interior“ heißt auch der einfache Innenraum älterer Pkw
	for i in mi.mesh.get_surface_count():
		var mb := mi.mesh.surface_get_material(i)
		bus = bus or (mb != null and String(mb.resource_name) in ["Handrail", "InteriorFloor", "InteriorEmit"])
	for i in mi.mesh.get_surface_count():
		var m := mi.mesh.surface_get_material(i)
		if m == null:
			continue
		var nm := String(m.resource_name)
		if bus and nm in ["Interior", "InteriorFloor", "InteriorSeat", "Handrail"]:
			mi.set_surface_override_material(i, bus_interior(m))
			continue
		match nm:
			"CarPaint", "TramPaint":
				mi.set_surface_override_material(i, paint_of.call(has_baked_ao(mi.mesh, i)))
			"CarDetail":
				mi.set_surface_override_material(i, detail_material(has_baked_ao(mi.mesh, i)))
				# Kennzeichenleuchte und Anzeigen im Innenraum
				has_light = has_light or String(mi.name).ends_with("Body") or String(mi.name) == "Interior"
			"Glass":
				mi.set_surface_override_material(i, glass_material() if has_baked_ao(mi.mesh, i) else plain_glass())
			"InteriorEmit", "DestinationEmit":
				if not ai_emit.has(nm):
					var em := (m as StandardMaterial3D).duplicate() as StandardMaterial3D if m is StandardMaterial3D else StandardMaterial3D.new()
					em.emission_enabled = true
					em.emission = Color(1.0, 0.95, 0.85) if nm == "InteriorEmit" else Color(1.0, 0.62, 0.1)
					em.emission_energy_multiplier = 0.0 if nm == "InteriorEmit" else 1.6
					ai_emit[nm] = em
				mi.set_surface_override_material(i, ai_emit[nm])
			_:
				if LAMP_KIND.has(nm):
					mi.set_surface_override_material(i, _light_mat(LAMP_KIND[nm]))
					has_light = true
				else:
					var pm := part_material(m)
					if pm != null:
						mi.set_surface_override_material(i, pm)
	return has_light


## Spielerauto. Rückgabe: {"root": Node3D, "wheels": {"FL": Node3D, …}, "lights": [MeshInstance3D], "paint": Lack}.
## Leuchten schaltet set_lights(). own_emit bleibt aus Gründen der Verträglichkeit in der Signatur.
static func make(file: String, paint: Color, _own_emit: bool, metallic: float = 0.55) -> Dictionary:
	var root := (load(DIR + file) as PackedScene).instantiate() as Node3D
	var paint_mat := paint_material(paint, metallic, false)
	var lights: Array = []
	var pick := func(baked: bool) -> Material:
		paint_mat.set_shader_parameter("baked_ao", 1.0 if baked else 0.0)
		return paint_mat
	var stack: Array = [root]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		if String(n.name) in ["Far", "Far_Rear"]:              # das Spielerauto ist immer nah
			n.get_parent().remove_child(n)
			n.free()
			continue
		stack.append_array(n.get_children())
		if n is MeshInstance3D:
			var mi := n as MeshInstance3D
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			if String(mi.name) == "Glass":
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF      # Licht fällt durch die Scheiben
			if _dress(mi, pick):
				lights.append(mi)
	shade_only(root)
	gi_receive(root)
	CarContact.attach(root, file)
	return {"root": root, "wheels": _wheels(root), "lights": lights, "emit": {}, "paint": paint_mat}


static func _wheels(root: Node) -> Dictionary:
	var wheels := {}
	for k in ["FL", "FR", "RL", "RR", "ML", "MR", "T1L", "T1R", "T2L", "T2R", "T3L", "T3R"]:      # T: Achsen des Aufliegers
		var w := root.find_child("Wheel_" + k, true, false)
		if w:
			wheels[k] = w
	return wheels


## Leuchten eines Fahrzeugs schalten (Werte 0..1, Blinker mit Vorzeichen: -1 links, 1 rechts, 2 Warnblinker)
static func set_lights(d: Dictionary, on: float, brake: float, ind: float, reverse: float, run := 1.0, broken := 0.0) -> void:
	for li in d.get("lights", []):
		var mi := li as MeshInstance3D
		mi.set_instance_shader_parameter("lights_on", on)
		mi.set_instance_shader_parameter("brake_on", brake)
		mi.set_instance_shader_parameter("ind_l", 1.0 if ind < -0.5 or ind > 1.5 else 0.0)
		mi.set_instance_shader_parameter("ind_r", 1.0 if ind > 0.5 else 0.0)
		mi.set_instance_shader_parameter("reverse_on", reverse)
		mi.set_instance_shader_parameter("run_on", run)
		mi.set_instance_shader_parameter("broken", broken)


## Nahteil an sein Fernmodell hängen: Es verschwindet genau in dem Bild, in dem das Fernmodell erscheint. Eine eigene
## Entfernung je Teil genügt nicht, denn Godot misst ab der Mitte jedes Netzes: Die Räder am fernen Ende verschwanden,
## bevor das Fernmodell da war, am Sattelzug mehrere Meter zu früh. Eine eigene kürzere Sichtweite des Teils gilt weiter.
## Einschränkung: Das Fernmodell nie einzeln über `visible` abschalten oder entfernen, sonst bleiben die Nahteile in jeder
## Entfernung stehen. Den ganzen Wagen auszublenden ist unproblematisch.
## Stand Godot 4.7.1: `visibility_range` misst ab der Mitte der transformierten AABB. Im Entwicklungszweig (master, Dezember
## 2026) ist es der nächste Punkt der AABB, dann wechselt ein Wagen um seine halbe Länge später auf das Fernmodell.
static func near_of(mi: MeshInstance3D, far: MeshInstance3D) -> void:
	mi.visibility_parent = mi.get_path_to(far)


## Vor dem Entfernen des Fernmodells: Sonst zeigt der Verweis der Nahteile ins Leere, und Godot meldet beim Einhängen je Teil
## einen Fehler. Danach sind sie in jeder Entfernung sichtbar.
static func near_alone(root: Node) -> void:
	for mi: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		mi.visibility_parent = NodePath("")


## KI-Verkehr: Lack je Farbe geteilt, Leuchten als ein Shader (Zustand je Auto über
## MeshInstance3D.set_instance_shader_parameter: lights_on, brake_on, ind_l, ind_r, run_on, reverse_on).
## Rückgabe: {"root", "wheels", "lights": [MeshInstance3D], "size": Vector3 (Kollisionsbox) }
## Nah steht das volle Modell (Godots Netz-LOD dünnt es mit der Entfernung aus), ab FAR_DIST das Fernmodell.
static func szene(file: String) -> PackedScene:
	if not _szenen.has(file):
		_szenen[file] = load(DIR + file)
	return _szenen[file]


static func vorladen(dateien: PackedStringArray) -> void:
	## Alle Modelle des Verkehrs vor Spielbeginn von der Platte holen und je eines bauen: Werkstoffe und Netze entstehen beim ersten Mal. Der
	## erste Bus hielt sonst während der Fahrt das Bild an (Laden 57 ms, Bauen 47 ms, jeder weitere 0,3 ms)
	for f in dateien:
		if not _szenen.has(f) and ResourceLoader.exists(DIR + f):
			ResourceLoader.load_threaded_request(DIR + f)
	for f in dateien:
		if not _szenen.has(f) and ResourceLoader.exists(DIR + f):
			_szenen[f] = ResourceLoader.load_threaded_get(DIR + f)
			if _szenen[f] != null:
				(make_ai(f, Color.WHITE, 0.5)["root"] as Node3D).free()


static func make_ai(file: String, paint: Color, num := -1.0) -> Dictionary:
	var root := szene(file).instantiate() as Node3D
	var pick := func(baked: bool) -> Material: return _shared_paint(paint, baked)
	if num < 0.0:
		num = randf()
	var far := root.find_child("Far", true, false) as MeshInstance3D
	var far_rear := root.find_child("Far_Rear", true, false) as MeshInstance3D      # Auflieger mit eigenem Fernmodell
	var rear: Node = far_rear.get_parent() if far_rear != null else null
	var lights: Array = []
	var aabb := AABB()
	var first := true
	var stack: Array = [[root, Transform3D.IDENTITY]]
	while not stack.is_empty():
		var it: Array = stack.pop_back()
		var n: Node = it[0]
		var xf: Transform3D = it[1]
		if n is Node3D and n != root:
			xf = xf * (n as Node3D).transform
		for c in n.get_children():
			stack.append([c, xf])
		if not (n is MeshInstance3D):
			continue
		var mi := n as MeshInstance3D
		var nm0 := String(mi.name)
		# Schatten nur von der Karosserie; Innenraum/Glas/Leuchten nicht (spart viele Schatten-Draws)
		var body_like := nm0.begins_with("Body") or nm0.begins_with("Front_Body") or nm0.begins_with("Rear_Body") or nm0 == "Car" or nm0 == "Bus" \
			or nm0.begins_with("Far") or nm0.begins_with("Tire")
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if body_like else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if far != null:
			if mi == far or mi == far_rear:
				mi.visibility_range_begin = FAR_DIST
			else:
				near_of(mi, far_rear if rear != null and rear.is_ancestor_of(mi) else far)
				if nm0 == "Interior":
					mi.visibility_range_end = 40.0
					mi.lod_bias = INNER_LOD
				elif nm0 == "Hoses":
					mi.visibility_range_end = 30.0
		elif nm0.contains("Interior"):
			mi.visibility_range_end = 45.0
		elif nm0.contains("Lights") or nm0.contains("Glass"):
			mi.visibility_range_end = 160.0
		if nm0.contains("Lights"):
			mi.lod_bias = 20.0            # kleine Leuchten fallen sonst als Erste der Netzvereinfachung zum Opfer
		if not nm0.begins_with("Wheel") and not nm0.begins_with("Tire") and not nm0.begins_with("Rim"):
			var a := xf * mi.mesh.get_aabb()
			aabb = a if first else aabb.merge(a)
			first = false
		if _dress(mi, pick):
			lights.append(mi)
		# Der Auflieger hat ein eigenes Kennzeichen und eine eigene Planenfarbe
		mi.set_instance_shader_parameter("car_seed", fposmod(num * 3.7 + 0.41, 1.0) if rear != null and rear.is_ancestor_of(mi) else num)
	shade_only(root)
	gi_receive(root)
	CarContact.attach(root, file)
	var size := Vector3(1.8, 1.3, 4.4)
	if not first:
		size = Vector3(maxf(aabb.size.x - 0.25, 1.4), maxf(aabb.size.y - 0.4, 0.9), maxf(aabb.size.z - 0.1, 3.0))
	return {"root": root, "wheels": _wheels(root), "lights": lights, "size": size}
