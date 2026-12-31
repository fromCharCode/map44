class_name DamageLook
extends RefCounted
## Aussehen beschädigter Wagen. Beim ersten Treffer tauscht attach() die Netze gegen die Schadensfassung
## (assets/models/cars/damage/, gebaut von tools/damage/build.py) und die Materialien gegen Varianten mit Verformung und
## Schadensmaske; detach() stellt das heile Auto wieder her. Die Varianten entstehen zur Laufzeit aus den vorhandenen
## Fahrzeug-Shadern: Änderungen an Lack oder Glas gelten dadurch ohne Nacharbeit auch für beschädigte Wagen.

const WERKSTOFF_VORRAT := preload("res://scripts/werkstoff_vorrat.gd")
const DIR := "res://assets/models/cars/damage/"
const CORE := "res://shaders/damage_core.gdshaderinc"
const ADD := {"car_paint": "damage_paint", "car_detail": "damage_detail", "car_glass": "damage_glass", "car_lights": "damage_lights", "vehicle_part": "damage_detail", "tram_window": "damage_window", "bus_interior": "damage_inner"}
const NODES := ["Body", "Glass", "Interior", "Lights", "Far"]
const CRUMPLE_TEX := "res://assets/textures/damage/damage_crumple.png"
## Knoten am Wagen, die nicht zur Karosserie gehören. Sie verformen sich nicht und zählen weder für den Umriss noch für Trümmer:
## „Contact“ ist die dunkle Zone auf der Straße (car_contact.gd), bei Schräglage blendet ihr Shader sie selbst aus. „Hoses“ sind die
## Wendelleitungen am Sattelzug, sie drehen sich beim Lenken und passen deshalb in kein Verschiebungsgitter
const NOT_CAR := ["Contact", "Hoses"]
const DETAIL_TEX := "res://assets/textures/damage/damage_detail.png"
const NPARTS := 29
const NPANES := 14
const KEEP := 6                            # so viele Schadensfassungen bleiben geladen

static var pin := ""                      # Modell des Spielerwagens, wird nie vergessen
static var _variant := {}                 # Shader-Pfad -> Shader
static var _sets := {}                    # Modelldatei -> {"meshes", "parts", "meta"} (leer = keine Schadensfassung)

var mats: Array[ShaderMaterial] = []
var set_data := {}
var by_name := {}                         # Materialname im Modell -> Schadensmaterial dieses Wagens
var refined := 0                          # so oft wurden Netze gegen feinere getauscht (Prüfskripte lesen es)
var _undo: Array = []                     # [MeshInstance3D, Netz, [Überschreibungen], custom_aabb]
var _loose_shade: MeshInstance3D          # wirft den Schatten loser Teile, siehe _shade()
var _loose := 0
var _wheels := {}                         # Radknoten -> [ShaderMaterial] der Räder mit eigenem Schaden


static var _crumple: Texture3D
static var _detail: Texture2D              # bleibt geladen, sonst holt sie jeder erste Treffer neu von der Platte


static func detail() -> Texture2D:
	if _detail == null:
		_detail = load(DETAIL_TEX)
	return _detail


static func crumple() -> Texture3D:
	if _crumple == null:
		_crumple = load(CRUMPLE_TEX)
	return _crumple


static func clear_cache() -> void:
	_detail = null
	_crumple = null
	_variant.clear()
	_sets.clear()


## Im Hintergrund laden, damit der erste Aufprall nicht auf die Platte wartet
static func prepare(file: String) -> void:
	var p := DIR + file.get_basename() + ".glb"
	if not _sets.has(file) and ResourceLoader.exists(p) and ResourceLoader.load_threaded_get_status(p) == ResourceLoader.THREAD_LOAD_INVALID_RESOURCE:
		ResourceLoader.load_threaded_request(p)


## Liegt die Schadensfassung bereit (oder gibt es keine)? Sonst wird sie jetzt angefordert
static func ready_for(file: String) -> bool:
	if _sets.has(file):
		return true
	var p := DIR + file.get_basename() + ".glb"
	if not ResourceLoader.exists(p):
		return true
	var st := ResourceLoader.load_threaded_get_status(p)
	if st == ResourceLoader.THREAD_LOAD_INVALID_RESOURCE:
		ResourceLoader.load_threaded_request(p)
		return false
	return st != ResourceLoader.THREAD_LOAD_IN_PROGRESS


## Gehört die Schadensfassung noch zu diesem Modell? Verglichen wird der Umriss der Karosserie. Ist sie veraltet, verformt
## sich das Originalnetz ohne einzelne Bauteile, statt dass beim Aufprall ein anderes Auto auftaucht.
static func fits(root: Node3D, meta: Dictionary) -> bool:
	var b := root.find_child("Body", true, false) as MeshInstance3D
	if b == null or b.mesh == null or not meta.has("body"):
		return true
	var box := b.mesh.get_aabb()
	var lo := Vector3(meta["body"][0][0], meta["body"][0][1], meta["body"][0][2])
	var hi := Vector3(meta["body"][1][0], meta["body"][1][1], meta["body"][1][2])
	return box.position.distance_to(lo) < 0.006 and box.end.distance_to(hi) < 0.006


## Schadensfassung eines Modells laden, leer wenn es keine gibt
static func model_set(file: String) -> Dictionary:
	if _sets.has(file):
		# zuletzt benutzt nach hinten: die Reihenfolge im Wörterbuch ist die der Benutzung
		var have: Dictionary = _sets[file]
		_sets.erase(file)
		_sets[file] = have
		return have
	var out := {}
	var base := DIR + file.get_basename()
	if ResourceLoader.exists(base + ".glb") and FileAccess.file_exists(base + ".json"):
		var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(base + ".json"))
		var ps: PackedScene
		if ResourceLoader.load_threaded_get_status(base + ".glb") in [ResourceLoader.THREAD_LOAD_IN_PROGRESS, ResourceLoader.THREAD_LOAD_LOADED]:
			ps = ResourceLoader.load_threaded_get(base + ".glb")
		else:
			ps = load(base + ".glb")
		var root := ps.instantiate()
		var meshes := {}
		var parts := {}
		for n in root.find_children("*", "MeshInstance3D", true, false):
			var nm := String(n.name)
			if nm.begins_with("Part_"):
				parts[int(nm.substr(5))] = (n as MeshInstance3D).mesh
			else:
				meshes[nm] = (n as MeshInstance3D).mesh
		root.free()
		_pack(meta["hull"])
		out = {"meshes": meshes, "parts": parts, "meta": meta}
	_sets[file] = out
	# rund 11 MB je Modell: ältere vergessen. Wagen, die ihre Netze noch zeigen, halten sie selbst fest
	while _sets.size() > KEEP:
		var k: Array = _sets.keys()
		_sets.erase(k[1] if k[0] == pin else k[0])
	return out


static func _pack(hull: Dictionary) -> void:
	for k in hull:
		hull[k]["d"] = PackedFloat32Array(hull[k]["d"])
		hull[k]["nu"] = int(hull[k]["nu"])
		hull[k]["nv"] = int(hull[k]["nv"])


static var _big := {}


## Vermessene Scheiben und Außenhaut von Bus und Bahn (tools/damage/bus_glass.py). Der Spielerwagen lädt sie beim Vorwärmen,
## damit der erste Treffer nicht darauf wartet
static func big() -> Dictionary:
	if _big.is_empty():
		var j: Variant = JSON.parse_string(FileAccess.get_file_as_string(DIR + "glass_bus.json"))
		_big = j if j is Dictionary else {"-": {}}
		for k in _big:
			_pack(_big[k].get("hull", {}))
	return _big


## Netze einsetzen, die an der Trefferstelle feiner geteilt sind (DamageFine). Gleiche Flächen in gleicher Reihenfolge, die
## Schadensmaterialien bleiben also, wo sie sind. detach() setzt die Originale wieder ein
func refine(meshes: Dictionary) -> void:
	for u in _undo:
		var mi := u[0] as MeshInstance3D
		if not is_instance_valid(mi) or not meshes.has(String(mi.name)):
			continue
		var m: Mesh = meshes[String(mi.name)]
		var n := (u[1] as Mesh).get_surface_count()
		if m.get_surface_count() != n:
			continue
		var list: Array = []
		for i in n:
			list.append(mi.get_surface_override_material(i))
		mi.mesh = m
		for i in n:
			mi.set_surface_override_material(i, list[i])
	refined += 1


## Außenhaut eines Modells ohne Bauteilnummern, leer, wenn keine vermessen ist. Erkannt wird es am Umriss des Aufbaus, weil
## Bahnabschnitte in jedem Modell gleich heißen
static func skin(root: Node3D) -> Dictionary:
	var k := key_of(root)
	return {} if k == "" else _big[k]["hull"]


## Name des vermessenen Modells in glass_bus.json, bei Bahnen mit Abschnitt („tram_dxdd.glb:Section_0“)
static func key_of(root: Node3D) -> String:
	for n in root.find_children("*Body*", "MeshInstance3D", true, false):
		if (n as MeshInstance3D).mesh == null:
			continue
		var b := (n as MeshInstance3D).mesh.get_aabb()
		for k in big():
			var a: Variant = _big[k].get("body")
			if a is Array and b.position.distance_to(Vector3(a[0][0], a[0][1], a[0][2])) < 0.01 and b.end.distance_to(Vector3(a[1][0], a[1][1], a[1][2])) < 0.01:
				return k
	return ""


static func bus_panes(file: String) -> Array:
	var out: Array = []
	for p in big().get(file, {}).get("panes", []):
		out.append({"c": Vector3(p["c"][0], p["c"][1], p["c"][2]), "s": Vector3(p["s"][0], p["s"][1], p["s"][2]), "kind": p["kind"], "slot": 0})
	return out


## Fenster eines Bahnabschnitts: Mitte, halbe Maße
static func tram_panes(key: String) -> Array:
	var out: Array = []
	for p in big().get(key, {}).get("glass", []):
		out.append([Vector3(p[0][0], p[0][1], p[0][2]), Vector3(p[1][0], p[1][1], p[1][2])])
	return out


## Fahrzeug-Shader um die Schadensteile ergänzen: Kern nach den vorhandenen Einbindungen, je eine Zeile am Ende von
## vertex() und fragment()
static func variant(sh: Shader) -> Shader:
	var key := sh.resource_path
	if _variant.has(key):
		return _variant[key]
	var nm := key.get_file().get_basename()
	if not ADD.has(nm):
		_variant[key] = null
		return null
	var v: Shader = WERKSTOFF_VORRAT.eigener(extend_code(nm, sh.code))
	_variant[key] = v
	return v


## Quelltext der Schadensfassung. nm = Name des Shaders ohne Endung. Einzeln aufrufbar, damit dev/variant_check.gd auch
## Shader aus einem anderen Stand prüfen kann, bevor beide zusammenkommen
static func extend_code(nm: String, code: String) -> String:
	var at := code.rfind("#include")
	if at < 0:
		at = code.find("render_mode")
	at = code.find("\n", at) + 1
	# der Fahrgastraum weicht wie der Unterbau etwas weiter zurück als das Blech davor, sonst stünde er durch die Falten
	if nm == "bus_interior":
		code = code.insert(at, "#define DMG_INNER\n")
	# Lack und Glas mit eigener Himmelsspiegelung (car_sky): sie muss den Beulen folgen, siehe DMG_SKY in den Anhängen
	code = code.insert(at, ("#define DMG_SKY\n" if code.contains("car_sky(") else "") + "#include \"%s\"\n" % CORE)
	code = _append(code, "vertex", "\n\t{\n\t\tvec3 d_v;\n\t\tvec3 d_n;\n\t\tvec4 d_f;\n\t\tivec3 d_id;\n\t\tfloat d_e;\n\t\tdmg_p = VERTEX + dmg_off;\n\t\tdmg_n = NORMAL;\n\t\tdmg_vertex(VERTEX + dmg_off, NORMAL, CUSTOM0, MODEL_MATRIX, IN_SHADOW_PASS, d_v, d_n, d_f, d_id, d_e);\n\t\tVERTEX = d_v - dmg_off;\n\t\tNORMAL = d_n;\n\t\tdmg_f = d_f;\n\t\tdmg_id = d_id;\n\t\tdmg_edge = d_e;\n\t}\n")
	code = _append(code, "fragment", "\n#include \"res://shaders/%s.gdshaderinc\"\n" % ADD[nm])
	if nm == "car_paint":
		# blankes Blech spiegelt auch das direkte Licht metallisch, der Klarlack darüber ist dort weg
		code = code.replace("float f = 0.04 + 0.96 * pow(1.0 - lh, 5.0);", "float f0 = mix(0.04, 0.55, dmg_bare);\n\tfloat f = f0 + (1.0 - f0) * pow(1.0 - lh, 5.0);")
	return code


static func _append(code: String, fn: String, text: String) -> String:
	var a := code.find("void %s()" % fn)
	if a < 0:
		return code + "\nvoid %s() {%s}\n" % [fn, text]
	var i := code.find("{", a)
	var depth := 0
	while i < code.length():
		var ch := code[i]
		if ch == "{":
			depth += 1
		elif ch == "}":
			depth -= 1
			if depth == 0:
				return code.insert(i, text)
		i += 1
	return code


## Alle Netze eines Wagens oder Rads, die zum Fahrzeug selbst gehören. Jede Teilesuche des Schadensmodells läuft hierüber
static func pieces(root: Node) -> Array[MeshInstance3D]:
	var out: Array[MeshInstance3D] = []
	var stack: Array = [root]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		if _foreign(n):
			continue
		if n is MeshInstance3D and (n as MeshInstance3D).mesh != null:
			out.append(n)
		var c := n.get_children()
		c.reverse()                                # Reihenfolge wie im Baum
		stack.append_array(c)
	return out


static func _foreign(n: Node) -> bool:
	return NOT_CAR.any(func(k: String) -> bool: return String(n.name).begins_with(k))


## Kleines Musterstück mit allen Netzen und Schadensmaterialien, nur zum Übersetzen der Shader gedacht
## Je ein kleines Dreieck mit jeder Schadensfassung, auch denen, die nur an Bus, Bahn und Lkw vorkommen. Einmal gezeichnet, sind sie
## übersetzt: Der erste Treffer an einer Bahn hielt das Bild sonst fast eine halbe Sekunde an. Metal übersetzt je Aufbau der
## Eckpunkte neu, forms nennt deshalb die Fälle: 1 mit Texturlage (Bus), 0 ohne (Bahn), dazu 2 gepackt (Modell von der Platte)
## statt offen (an der Trefferstelle geteilt). dev/crash_studio.gd prüft damit auch, ob Metal die Fassungen annimmt
static func swatches(forms := [1]) -> Node3D:
	var out := Node3D.new()
	for form: int in forms:
		var tri := _swatch(form)
		for nm: String in ADD.keys() + ["damage_shade"]:
			var sh := load("res://shaders/%s.gdshader" % nm) as Shader
			for wheel in ([0.0, 1.0] if nm in ["car_detail", "vehicle_part"] else [0.0]):
				var m := ShaderMaterial.new()
				m.shader = variant(sh) if ADD.has(nm) else sh
				m.set_shader_parameter("dmg_tex", detail())
				m.set_shader_parameter("dmg_crumple", crumple())
				m.set_shader_parameter("dmg_ids", 0.0)
				m.set_shader_parameter("dmg_wheel", wheel)
				var mi := MeshInstance3D.new()
				mi.name = nm + ("_rad" if wheel > 0.0 else "") + ("" if form == forms[0] else "_%d" % form)
				mi.mesh = tri
				mi.material_override = m
				mi.position.x = 0.25 * out.get_child_count()
				mi.extra_cull_margin = 60.0          # ohne Gitter liegt die Verschiebung bei null, das Bauteil darf trotzdem nie wegfallen
				out.add_child(mi)
	return out


static func _swatch(form: int) -> ArrayMesh:
	var arr: Array = []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = PackedVector3Array([Vector3(-0.1, -0.1, 0), Vector3(0, 0.1, 0), Vector3(0.1, -0.1, 0)])
	arr[Mesh.ARRAY_NORMAL] = PackedVector3Array([Vector3.BACK, Vector3.BACK, Vector3.BACK])
	if form & 2:
		arr[Mesh.ARRAY_TANGENT] = PackedFloat32Array([1, 0, 0, 1, 1, 0, 0, 1, 1, 0, 0, 1])      # DamageFine liefert keine
	if form & 1:
		arr[Mesh.ARRAY_TEX_UV] = PackedVector2Array([Vector2(0, 1), Vector2(0.5, 0), Vector2(1, 1)])
	arr[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 2])
	var tri := ArrayMesh.new()
	tri.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr, [], {}, Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES if form & 2 else 0)
	return tri


static func sample(root: Node3D, p_set: Dictionary) -> Node3D:
	var out := swatches([1, 0, 3, 2])
	if p_set.is_empty():
		return out
	detail()
	crumple()                                  # 3D-Textur: beim ersten Treffer von der Platte geholt kostete sie ein sichtbares Ruckeln
	var by := {}
	for mi in pieces(root):
		for i in mi.mesh.get_surface_count():
			var own := mi.mesh.surface_get_material(i)
			by[own.resource_name if own else ""] = mi.get_active_material(i)
	var list: Array = p_set["meshes"].values()
	list.append_array(p_set["parts"].values().slice(0, 2))
	for me in list:
		var mi := MeshInstance3D.new()
		mi.mesh = me
		for i in (me as Mesh).get_surface_count():
			var own := (me as Mesh).surface_get_material(i)
			var src := by.get(own.resource_name if own else "") as ShaderMaterial
			var v := variant(src.shader) if src != null and src.shader != null else null
			if v != null:
				var d := src.duplicate() as ShaderMaterial
				d.shader = v
				mi.set_surface_override_material(i, d)
		out.add_child(mi)
	var sh := root.find_child("Shade", true, false) as MeshInstance3D
	if sh != null:
		for me: Mesh in [sh.mesh, p_set["meshes"]["Body"]]:
			var mi := MeshInstance3D.new()
			mi.mesh = me
			var m := ShaderMaterial.new()
			m.shader = load("res://shaders/damage_shade.gdshader")
			mi.material_override = m
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			out.add_child(mi)
	return out


func active() -> bool:
	return not _undo.is_empty()


## Netze und Materialien tauschen. Ohne Schadensfassung (Busse, Bahnen, Altbestand) bleibt das Netz, wie es ist.
func attach(root: Node3D, p_set: Dictionary, field: DamageField, seed: float) -> void:
	if active():
		return
	set_data = p_set
	var made := {}
	var stack: Array = [root]
	var todo: Array[MeshInstance3D] = []
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		if String(n.name).begins_with("Wheel") or String(n.name).begins_with("MirrorView") or _foreign(n):
			continue
		stack.append_array(n.get_children())
		if n is MeshInstance3D and (n as MeshInstance3D).mesh != null:
			# Das Fernmodell zuerst (auch beim Zurücksetzen, siehe _undo): Die Nahteile hängen daran (CarModel.near_of). Bekämen sie ihr
			# neues Netz vorher, meldete Godot beim Fernmodell je Teil einen Fehler, mitten im Aufprall
			if n.name == &"Far":
				todo.push_front(n)
			else:
				todo.append(n)
	for mi in todo:
		if String(mi.name).contains("Shade"):          # auch „Rear_Shade“ am Auflieger und „DoorShade_0“ an der Bahn
			_shade(mi, root, p_set)
			continue
		var over: Array = []
		var list: Array = []
		var off := _offset(mi, root) if p_set.is_empty() else Vector3.ZERO
		for i in mi.mesh.get_surface_count():
			var src := mi.get_active_material(i)
			over.append(mi.get_surface_override_material(i))
			var m := _mat(src, made, off)
			list.append(m)
			var own := mi.mesh.surface_get_material(i)
			by_name[own.resource_name if own else ""] = m
		_undo.append([mi, mi.mesh, over, mi.custom_aabb])
		var nm := String(mi.name)
		var box := mi.mesh.get_aabb()
		if not p_set.is_empty() and p_set["meshes"].has(nm):
			mi.mesh = p_set["meshes"][nm]
			for i in mi.mesh.get_surface_count():
				var own := mi.mesh.surface_get_material(i)
				mi.set_surface_override_material(i, by_name.get(own.resource_name if own else "", list[0]))
		else:
			for i in list.size():
				mi.set_surface_override_material(i, list[i])
		mi.custom_aabb = box.grow(0.9)            # offene Türen und Hauben ragen über das heile Auto hinaus
	put("dmg_lo", field.lo)
	put("dmg_size", field.size)
	put("dmg_res", Vector3(field.res))
	put("dmg_tex", detail())
	put("dmg_crumple", crumple())
	put("dmg_mask", DamageMask.none())
	put("dmg_field", DamageField.none())
	put("dmg_prev", DamageField.none())
	put("dmg_seed", seed)
	put("dmg_ids", 0.0 if p_set.is_empty() else 1.0)
	if not p_set.is_empty():
		var m: Dictionary = p_set["meta"]
		put("dmg_hood_box", Vector4(m["hood_front"], m["hood_rear"], m["hood_y0"], m["hood_y1"]))
		var k: Dictionary = m["parts"].get("2", {})
		if not k.is_empty():
			put("dmg_lid_box", Vector4(k["hi"][2], k["lo"][2], k["hi"][1] - 0.06, k["hi"][1]))


## Netze an verschobenen Knoten (Türen und Hinterwagen von Bussen) rechnen in eigenen Koordinaten: ihre Lage im Wagen
func _offset(n: Node3D, root: Node3D) -> Vector3:
	var out := Vector3.ZERO
	var up: Node = n
	while up != root and up is Node3D:
		out += (up as Node3D).position
		up = up.get_parent()
	return out


## Schattenkörper des Wagens mitverformen (fehlt er im Modell, wirft die Karosserie ihren Schatten weiter selbst). Dazu kommt
## ein zweites Netz, das nur Schatten wirft und von der Karosserie nur zeigt, was lose hängt.
func _shade(mi: MeshInstance3D, root: Node3D, p_set: Dictionary) -> void:
	var over: Array = []
	for i in mi.mesh.get_surface_count():
		over.append(mi.get_surface_override_material(i))
	_undo.append([mi, mi.mesh, over, mi.custom_aabb])
	mi.custom_aabb = mi.mesh.get_aabb().grow(0.9)
	var sh := load("res://shaders/damage_shade.gdshader") as Shader
	var m := ShaderMaterial.new()
	m.shader = sh
	for i in mi.mesh.get_surface_count():
		mi.set_surface_override_material(i, m)
	mats.append(m)
	if p_set.is_empty():
		m.set_shader_parameter("dmg_off", _offset(mi, root))
	if p_set.is_empty() or not p_set["meshes"].has("Body"):
		return
	var lo := PackedVector3Array([Vector3.INF, Vector3.INF])
	var hi := lo.duplicate()
	for i in 2:
		var p: Dictionary = p_set["meta"]["parts"].get(str(13 + i), {})
		if not p.is_empty():
			lo[i] = Vector3(p["lo"][0], p["lo"][1], p["lo"][2])
			hi[i] = Vector3(p["hi"][0], p["hi"][1], p["hi"][2])
	m.set_shader_parameter("dmg_mir_lo", lo)
	m.set_shader_parameter("dmg_mir_hi", hi)
	var body := root.find_child("Body", true, false) as MeshInstance3D
	if body == null:
		return
	var l := ShaderMaterial.new()
	l.shader = sh
	l.set_shader_parameter("dmg_shade", 1)
	mats.append(l)
	_loose_shade = MeshInstance3D.new()
	_loose_shade.name = "LoseTeile"
	_loose_shade.mesh = p_set["meshes"]["Body"]
	_loose_shade.material_override = l
	_loose_shade.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	_loose_shade.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	_loose_shade.custom_aabb = mi.custom_aabb
	_loose_shade.lod_bias = mi.lod_bias            # vereinfachte Stufen stünden über das Blech hinaus (CarModel.shade_only)
	# Weiter weg wirft das Fernmodell den ganzen Schatten. Die Kopie hängt neben der Karosserie, deren Verweis gilt also auch hier
	_loose_shade.visibility_range_end = body.visibility_range_end
	_loose_shade.visibility_parent = body.visibility_parent
	_loose_shade.visible = false
	body.get_parent().add_child(_loose_shade)
	_loose_shade.transform = body.transform
	_loose = 0


## Welche Bauteile lose hängen (Bit je Nummer). Abgefallene gehören nicht dazu, sie werfen als Trümmer eigene Schatten
func loose(bits: int) -> void:
	if _loose_shade == null or bits == _loose:
		return
	_loose = bits
	_loose_shade.visible = bits != 0
	put("dmg_loose", bits)


func _mat(src: Material, made: Dictionary, off := Vector3.ZERO) -> Material:
	var key := [src, off]
	if made.has(key):
		return made[key]
	var sm := src as ShaderMaterial
	var out: Material = src
	if sm != null and sm.shader != null:
		var v := variant(sm.shader)
		if v != null:
			var d := sm.duplicate() as ShaderMaterial
			d.shader = v
			if off != Vector3.ZERO:
				d.set_shader_parameter("dmg_off", off)
			mats.append(d)
			out = d
	made[key] = out
	return out


## Material eines abgefallenen Teils: wie am Wagen, zeigt aber nur dieses Teil und behält die Verformung von jetzt
func part_material(src: Material, id: int, snap: ImageTexture3D, cache: Dictionary) -> Material:
	var nm := src.resource_name if src else ""
	var m := by_name.get(nm) as ShaderMaterial
	if m == null:
		return src
	if not cache.has(m):
		var d := m.duplicate() as ShaderMaterial
		d.set_shader_parameter("dmg_only", id)
		d.set_shader_parameter("dmg_mix", 1.0)
		if snap != null:
			d.set_shader_parameter("dmg_field", snap)
		cache[m] = d
	return cache[m]


func put(name: StringName, value: Variant) -> void:
	for m in mats:
		m.set_shader_parameter(name, value)


## Schadensmaterialien nur für dieses Rad: heile Räder bleiben beim Original
func _wheel(wheel: Node3D, radius: float) -> Array:
	if _wheels.has(wheel):
		return _wheels[wheel]
	var out: Array = []
	for mi in pieces(wheel):
		var over: Array = []
		for i in mi.mesh.get_surface_count():
			over.append(mi.get_surface_override_material(i))
			var sm := mi.get_active_material(i) as ShaderMaterial
			var v := variant(sm.shader) if sm != null and sm.shader != null else null
			if v == null:
				continue
			var d := sm.duplicate() as ShaderMaterial
			d.shader = v
			d.set_shader_parameter("dmg_wheel", 1.0)
			d.set_shader_parameter("dmg_ids", 0.0)
			d.set_shader_parameter("dmg_rad", radius)
			d.set_shader_parameter("dmg_tex", detail())
			mi.set_surface_override_material(i, d)
			out.append(d)
		_undo.append([mi, mi.mesh, over, mi.custom_aabb])
	_wheels[wheel] = out
	return out


## Reifen platt machen (oder mit 0 wieder heil)
func flatten(wheel: Node3D, amount: float, radius := 0.345) -> void:
	if wheel != null:
		for m in _wheel(wheel, radius):
			(m as ShaderMaterial).set_shader_parameter("dmg_flat", amount)


## Rad im Brand: verkohlter Reifen, matte Felge
func char_wheel(wheel: Node3D, amount: float, radius := 0.345) -> void:
	if wheel != null:
		for m in _wheel(wheel, radius):
			(m as ShaderMaterial).set_shader_parameter("dmg_burn", amount)


func detach() -> void:
	if _loose_shade != null and is_instance_valid(_loose_shade):
		_loose_shade.queue_free()
	_loose_shade = null
	_loose = 0
	for u in _undo:
		var mi := u[0] as MeshInstance3D
		if not is_instance_valid(mi):
			continue
		mi.mesh = u[1]
		for i in mi.mesh.get_surface_count():
			mi.set_surface_override_material(i, (u[2] as Array)[i] if i < (u[2] as Array).size() else null)
		mi.custom_aabb = u[3]
	_undo.clear()
	_wheels.clear()
	mats.clear()
	by_name.clear()
