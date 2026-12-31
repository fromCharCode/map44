extends RefCounted
## Hält Shader bis zum Programmende fest. Godot löscht den Shader einer Bauart von StandardMaterial3D, sobald ihr letzter Werkstoff verschwindet, und legt
## ihn beim nächsten Modell neu an. Unter Metal (Godot 4.7.1) läuft das Löschen im Hauptfaden ohne die Sperre, unter der die Hintergrundfäden Shader
## anlegen. Trifft beides denselben Quelltext, löscht der Treiber den falschen Eintrag und das Spiel stürzt beim nächsten Freigeben ab. Beim ersten Start
## nach der Installation traf das zwei von zehn Läufen, weil das Löschen dann auf die laufende Übersetzung wartet.
## Eine Bauart sind die Schalter eines Werkstoffs ohne Farben, Zahlen und Bilder. BAUARTEN nennt nur, was von der Vorgabe abweicht.
## tools/werkstoff_bauarten.gd sucht die Bauarten in allen Modellen zusammen und meldet, was hier fehlt. Die übrigen stammen aus Skripten.

const BAUARTEN := [
	{},
	{"cull_mode": 2},
	{"emission_enabled": true},
	{"normal_enabled": true},
	{"shading_mode": 0},
	{"texture_filter": 5},
	{"transparency": 1},
	{"transparency": 2},
	{"transparency": 4},
	{"vertex_color_use_as_albedo": true},
	{"backlight_enabled": true, "cull_mode": 2},
	{"cull_mode": 2, "emission_enabled": true},
	{"cull_mode": 2, "transparency": 1},
	{"cull_mode": 2, "transparency": 2},
	{"cull_mode": 2, "transparency": 4},
	{"cull_mode": 2, "vertex_color_use_as_albedo": true},
	{"emission_enabled": true, "emission_operator": 1},
	{"normal_enabled": true, "vertex_color_use_as_albedo": true},
	{"transparency": 2, "vertex_color_use_as_albedo": true},
	{"transparency": 4, "vertex_color_use_as_albedo": true},
	{"cull_mode": 2, "emission_enabled": true, "transparency": 1},
	{"cull_mode": 2, "normal_enabled": true, "transparency": 2},
	{"cull_mode": 2, "texture_filter": 5, "transparency": 1},
	{"cull_mode": 2, "transparency": 1, "vertex_color_use_as_albedo": true},
	{"cull_mode": 2, "transparency": 2, "vertex_color_use_as_albedo": true},
	{"emission_enabled": true, "emission_operator": 1, "texture_filter": 5},
	{"normal_enabled": true, "uv1_triplanar": true, "uv1_world_triplanar": true},
	{"normal_enabled": true, "vertex_color_is_srgb": true, "vertex_color_use_as_albedo": true},
	{"billboard_mode": 1, "shading_mode": 0, "transparency": 1, "vertex_color_use_as_albedo": true},
	{"cull_mode": 2, "texture_filter": 5, "transparency": 1, "vertex_color_use_as_albedo": true},
	{"normal_enabled": true, "uv1_triplanar": true, "uv1_world_triplanar": true, "vertex_color_use_as_albedo": true},
	{"billboard_mode": 3, "shading_mode": 2, "specular_mode": 2, "transparency": 1, "vertex_color_use_as_albedo": true},
	{"cull_mode": 2, "distance_fade_mode": 1, "texture_filter": 5, "transparency": 1, "vertex_color_use_as_albedo": true},
	{"cull_mode": 2, "normal_enabled": true, "texture_filter": 5, "uv1_triplanar": true, "uv1_world_triplanar": true},
]
const SHADER := "res://shaders/"

static var _werkstoffe: Array[Material] = []
static var _shader := {}                                # Pfad -> Shader
static var _schalter := PackedStringArray()
static var _eigene := {}                                # Quelltext -> Shader
static var _teilchen := {}                              # Aufrufstelle -> erster Werkstoff
static var _schloss := Mutex.new()


## Einmal vor dem ersten Modell
static func anlegen() -> void:
	if not _werkstoffe.is_empty():
		return
	for b: Dictionary in BAUARTEN:
		var m: BaseMaterial3D = ORMMaterial3D.new() if b.has("orm") else StandardMaterial3D.new()
		for k: String in b:
			if k != "orm":
				m.set(k, b[k])
		m.get_rid()                                      # erst damit entsteht der Shader
		_werkstoffe.append(m)
	# Kacheln mit Tunnel oder Zierbecken tauschen den Bodenshader noch beim Bauen gegen eine eigene Fassung
	_shader["terrain.gdshader"] = load(SHADER + "terrain.gdshader")


## Shader aus res://shaders, die inzwischen geladen sind. Im Kachelfaden nach jeder Kachel
static func shader_merken() -> void:
	for f in ResourceLoader.list_directory(SHADER):
		if f.ends_with(".gdshader") and not _shader.has(f) and ResourceLoader.has_cached(SHADER + f):
			_shader[f] = load(SHADER + f)


## Shader aus abgewandeltem Quelltext: gleicher Text, gleicher Shader
static func eigener(code: String) -> Shader:
	_schloss.lock()
	var sh: Shader = _eigene.get(code)
	if sh == null:
		sh = Shader.new()
		sh.code = code
		_eigene[code] = sh
	_schloss.unlock()
	return sh


## Godot übersetzt je Shaderobjekt, nicht je Text. Der Vorlauf (vorwaermen.gd) trägt seine Shader hier ein, damit eigener() genau diese liefert
static func eintragen(sh: Shader) -> Shader:
	_schloss.lock()
	if not _eigene.has(sh.code):
		_eigene[sh.code] = sh
	var r: Shader = _eigene[sh.code]
	_schloss.unlock()
	return r


## Mit dem letzten Werkstoff verschwindet auch sein Shader samt allem, was dafür übersetzt wurde. Der Vorlauf behält seine deshalb bis zum Ende
static func behalten(m: Array) -> void:
	_werkstoffe.append_array(m)


## Teilchenwerkstoffe haben denselben Lebenslauf wie StandardMaterial3D. Je Aufrufstelle bleibt der erste erhalten
static func teilchen(stelle: String, m: ParticleProcessMaterial) -> ParticleProcessMaterial:
	_schloss.lock()
	if not _teilchen.has(stelle):
		_teilchen[stelle] = m
	_schloss.unlock()
	return m


static func freigeben() -> void:
	_teilchen.clear()
	_eigene.clear()
	_werkstoffe.clear()
	_shader.clear()


## Abweichungen eines Werkstoffs von der Vorgabe, nur Schalter
static func bauart(m: BaseMaterial3D) -> Dictionary:
	var vorgabe := StandardMaterial3D.new()
	if _schalter.is_empty():
		var s := PackedStringArray()
		for p in vorgabe.get_property_list():
			if p["usage"] & PROPERTY_USAGE_STORAGE and p["type"] in [TYPE_BOOL, TYPE_INT] and p["name"] not in ["render_priority", "resource_local_to_scene"]:
				s.append(p["name"])
		_schalter = s
	var b := {}
	if m is ORMMaterial3D:
		b["orm"] = true
	for k in _schalter:
		var w: Variant = m.get(k)
		if w != null and w != vorgabe.get(k):
			b[k] = w
	return b
