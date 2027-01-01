class_name SteamerModel
## Schiffe der Weißen Flotte: lädt die Modelle aus assets/models/schiffe (gebaut mit tools/blender/flotte), hängt die
## Werkstoffe an, staffelt die Ausbaustufen nach Entfernung und stellt bewegliche Teile bereit.
##   Knoten "Rad_S" / "Rad_B" (um x drehen), "Schornstein" (um x nach achtern klappen), "Rauch" (Austritt an der Mündung)
## Ursprung: halbe Länge, Mitte, Wasserspiegel. Bug nach -Z.

const PFAD := "res://assets/models/schiffe/"
## Betriebsflotte: Schlüssel = Dateiname. "farben" weichen von den Hausfarben (grüne Linien) ab.
const FLEET := [
	{"key": "wehlen", "name": "Stadt Wehlen"},
	{"key": "diesbar", "name": "Diesbar"},
	{"key": "meissen", "name": "Meissen"},
	{"key": "pillnitz", "name": "Pillnitz"},
	{"key": "krippen", "name": "Krippen"},
	{"key": "rathen", "name": "Kurort Rathen"},
	{"key": "pirna", "name": "Pirna"},
	{"key": "dresden", "name": "Dresden"},
	{"key": "leipzig", "name": "Leipzig"},
	{"key": "august", "name": "August der Starke"},
	{"key": "cosel", "name": "Gräfin Cosel"},
]
## Bis zu dieser Entfernung (zur Schiffsmitte) gilt die jeweilige Ausbaustufe. Die zweite Grenze liegt knapp unter der Flussbreite:
## Vom Neustädter Ufer aus steht die ganze Flotte damit in Stufe 2 (rund 17 000 Dreiecke je Schiff, ein Bildpunkt = 20 cm).
const STUFEN := [80.0, 150.0, 480.0, 4500.0]
## Schatten wirft immer die nächsteinfachere Stufe, vom anderen Ufer aus also Stufe 3 mit rund 5 000 Dreiecken
const SCHATTEN := {1: Vector2(0.0, 80.0), 2: Vector2(80.0, 150.0), 3: Vector2(150.0, 460.0)}
const SAND := Color(0.74, 0.65, 0.47)
const BLAU := Color(0.09, 0.19, 0.50)
const DACH := Color(0.385, 0.39, 0.39)
## Zierlinie unter Deck (unten, oben) und der weiße Streifen darunter: bei allen älteren Dampfern gleich vermessen
const LINIE := Vector2(-1.22, -1.00)
const WEISS := 0.22
## Radkästen: Am 5. Mai 2024 liefen alle im selben Licht, Kurort Rathen war am blassesten, Meissen und Diesbar am kräftigsten
const SAND_HELL := Color(0.77, 0.70, 0.585)
const FARBEN := {
	"dresden": {"scheuer": Color(0.10, 0.105, 0.11), "wp_hoehe": 0.30},      # Scheuerleiste 2026 fast schwarz, bis 2025 grün
	"leipzig": {"linie": BLAU, "dachfarbe": DACH},
	"wehlen": {"kasten": SAND_HELL, "band": LINIE, "weiss": WEISS, "oberband": SAND, "rot_hoehe": 0.09, "dachfarbe": DACH},      # Radkasten 2024 und 2025 blasser als der Rumpf
	"diesbar": {"kasten": SAND, "band": LINIE, "weiss": WEISS, "rot_hoehe": 0.06, "dachfarbe": DACH},
	"krippen": {"kasten": Color(0.77, 0.69, 0.55), "band": Vector2(-1.15, -0.92), "weiss": WEISS, "rot_hoehe": 0.08},
	"pillnitz": {"kasten": Color(0.75, 0.665, 0.49), "band": LINIE, "weiss": WEISS, "dachfarbe": DACH},
	"rathen": {"kasten": Color(0.785, 0.735, 0.645), "band": Vector2(-1.27, -1.05), "weiss": WEISS, "dachfarbe": DACH},
	"pirna": {"kasten": SAND, "band": Vector2(-1.27, -1.05), "weiss": WEISS, "dachfarbe": DACH},
	"meissen": {"kasten": SAND, "band": LINIE, "weiss": WEISS, "linie": BLAU, "dachfarbe": DACH},
}

static var _daten := {}
static var _stoffe := {}


## Maße und Anbauorte des Schiffs (aus <schiff>.json, in Schiffskoordinaten: t ab Vorsteven, y Steuerbord, z Höhe)
static func daten(key: String) -> Dictionary:
	if not _daten.has(key):
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(PFAD + key + ".json"))
		_daten[key] = d if d is Dictionary else {}
	return _daten[key]


## Schiffskoordinaten (t, y, z) -> Modellraum
static func ort(d: Dictionary, p: Array) -> Vector3:
	return Vector3(float(p[1]), float(p[2]), float(p[0]) - float(d["laenge"]) * 0.5)


static func _material(key: String, art: String) -> ShaderMaterial:
	var k := key + art
	if _stoffe.has(k):
		return _stoffe[k]
	var m := ShaderMaterial.new()
	m.shader = load({"koerper": "res://shaders/ship.gdshader", "fein": "res://shaders/ship_fine.gdshader", "glas": "res://shaders/ship_glass.gdshader"}[art])
	if art == "fein":
		m.render_priority = 1                       # Geländer nach den Scheiben zeichnen
	if key == "anleger":
		m.set_shader_parameter("anleger", true)      # Bauteile am Ufer (scripts/landings.gd)
		m.set_shader_parameter("dachfarbe", Color(0.56, 0.565, 0.56))      # Hüttendächer heller als die Schiffsdächer
	elif art == "koerper":
		var f: Dictionary = FARBEN.get(key, {})
		for n in f:
			m.set_shader_parameter(n, f[n])
		if f.has("linie"):
			m.set_shader_parameter("scheuer", f["linie"])
		var d := daten(key)
		var orte: Array = [Vector4.ZERO, Vector4.ZERO, Vector4.ZERO]
		var st: Array = d.get("strahler", [])
		for i in mini(3, st.size()):
			var o := ort(d, st[i])
			orte[i] = Vector4(o.x, o.y, o.z, 0.5)
		m.set_shader_parameter("strahler", orte)
		m.set_shader_parameter("hub", float(d.get("hub", 0.0)))
	_stoffe[k] = m
	return m


## Überdachte Abschnitte der Decks (höchstens vier): z von, z bis, Höhe über dem Boden, halbe Breite
static func ueberdacht(key: String, daecher: Array) -> void:
	var m := _material(key, "koerper")
	m.set_shader_parameter("daecher", mini(daecher.size(), 4))
	var v := PackedVector4Array()
	for i in 4:
		v.append(daecher[i] if i < daecher.size() else Vector4.ZERO)
	m.set_shader_parameter("dach", v)


## Innenlicht eines Schiffs (1 = in Betrieb, kleiner = aufgelegt) und Leuchten auf den Decks
static func salonlicht(key: String, wert: float, deck := 0.0) -> void:
	for art: String in ["koerper", "glas"]:
		_material(key, art).set_shader_parameter("salonlicht", wert)
	_material(key, "koerper").set_shader_parameter("decklicht", deck)


static func build(key: String) -> Node3D:
	var root := Node3D.new()
	root.name = key
	var d := daten(key)
	var ps: PackedScene = load(PFAD + key + ".glb") if ResourceLoader.exists(PFAD + key + ".glb") else null
	if ps == null:
		push_warning("Schiffsmodell fehlt: " + key)
		return root
	var g := ps.instantiate() as Node3D
	for c in g.get_children():
		g.remove_child(c)
		c.owner = null
		root.add_child(c)
	g.free()
	var netze := root.find_children("*", "MeshInstance3D", true, false)
	var huellen := {}                                    # je Bauteil eine Hülle für alle Stufen, siehe huelle()
	for mi: MeshInstance3D in netze:
		var e := mi.get_parent()
		huellen[e] = (huellen[e] as AABB).merge(mi.mesh.get_aabb()) if huellen.has(e) else mi.mesh.get_aabb()
	for mi: MeshInstance3D in netze:
		var st := int(String(mi.name).right(1))
		mi.custom_aabb = huellen[mi.get_parent()]
		for i in mi.mesh.get_surface_count():
			var sm := mi.mesh.surface_get_material(i)
			mi.set_surface_override_material(i, _material(key, sm.resource_name if sm else "koerper"))
		var bis: float = STUFEN[st]
		if st == 2 and String(mi.name).begins_with("Rad"):
			bis = STUFEN[3]
		mi.visibility_range_end = bis
		if st > 0:
			mi.visibility_range_begin = STUFEN[st - 1]
			mi.set_instance_shader_parameter("fern", 1.0)
		# Harter Wechsel ohne Rand: Beim Überblenden sind beide Stufen halb durchsichtig und man sieht durch den Rumpf auf Rad
		# und Kessel, bei einem liegenden Schiff so lange, wie man dort steht.
		mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
		mi.gi_mode = GeometryInstance3D.GI_MODE_DYNAMIC
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if SCHATTEN.has(st):
			var sm := mi.duplicate() as MeshInstance3D
			sm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			sm.visibility_range_begin = SCHATTEN[st].x
			sm.visibility_range_end = SCHATTEN[st].y
			mi.get_parent().add_child(sm)
	for f: Dictionary in d.get("fahnen", []):
		root.add_child(_flagge(d, f))
	return root


## Gemeinsame Hülle aller Ausbaustufen an den gegebenen Orten. Die Engine misst die Entfernung zur Mitte der Hülle. Hat jede Stufe
## ihre eigene, schalten sie an verschiedenen Stellen um und dazwischen fehlt das Bauteil ganz.
static func huelle(netze: Array, orte: Array) -> AABB:
	var eine := (netze[0] as Mesh).get_aabb()
	for m: Mesh in netze:
		eine = eine.merge(m.get_aabb())
	var r := (orte[0] as Transform3D) * eine
	for x: Transform3D in orte:
		r = r.merge(x * eine)
	return r


## Tuch am Stock, weht nach achtern; Wellengang rechnet der Shader
static func _flagge(d: Dictionary, f: Dictionary) -> MeshInstance3D:
	var h := float(f["h"])
	var l := h * 1.6
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var nx := 14
	var ny := 5
	for i in nx + 1:
		for j in ny + 1:
			st.set_uv(Vector2(float(i) / nx, float(j) / ny))
			st.set_normal(Vector3.RIGHT)
			st.add_vertex(Vector3(0.0, -h * j / ny, l * i / nx))
	for i in nx:
		for j in ny:
			var a := i * (ny + 1) + j
			for q in [a, a + 1, a + ny + 2, a, a + ny + 2, a + ny + 1]:
				st.add_index(q)
	var mi := MeshInstance3D.new()
	mi.name = "Flagge"
	mi.mesh = st.commit()
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/ship_flag.gdshader")
	m.set_shader_parameter("art", {"deutschland": 0, "sachsen": 1, "reederei": 2, "dresden": 3}.get(String(f["art"]), 0))
	mi.material_override = m
	mi.position = ort(d, [f["t"], 0.0, f["z"]])
	mi.custom_aabb = AABB(Vector3(-l, -h * 2.0, -0.5), Vector3(l * 2.0, h * 3.0, l + 1.0))
	mi.visibility_range_end = 500.0
	return mi
