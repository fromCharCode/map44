class_name TramDoors
extends RefCounted
## Fahrgasttüren einer Straßenbahn: Ablauf an der Haltestelle, Bewegung der Türflügel, Türleuchten, Fahrgastraum.
##
## Aufruf aus TramUnit: einmal TramDoors.new(bodies), je Bild step(delta, verbleibende Haltezeit an einer Haltestelle),
## und die Haltezeit durch hold() führen, damit die Bahn nie mit offener Tür anfährt. Hat das Modell keine Türknoten,
## tut die Klasse nichts.
##
## Geschlossen zeichnet je Wagenabschnitt ein Netz alle Flügel (Leaves_*). Erst wenn sich in dem Abschnitt etwas bewegt,
## treten die einzelnen Flügel (Door_*) an seine Stelle. Der Fahrgastraum (Interior_*) erscheint nur bei offener Tür in der
## Nähe, aus der Ferne steht eine Fläche mit scheinbarem Innenraum in der Öffnung (Inlet_*).

enum {SHUT, RELEASED, WARNING, CLOSING}

const OPEN_TIME := 2.2          # Sekunden je Bewegung
const CLOSE_TIME := 2.6
const RELEASE_WAIT := 0.6       # bis zur ersten Tür. Nicht kürzer: Die Haltezeit beginnt, wenn die Bahn noch 0,2 s ausrollt
const WARN_TIME := 1.6
const LEAD := WARN_TIME + CLOSE_TIME + 1.0      # so lange vor der Abfahrt beginnt die Warnung
const MAX_HOLD := 8.0           # länger hält keine Tür die Bahn auf, sonst staut sich hinter ihr der ganze Knoten
const SHORT_STOP := 10.0        # kürzere Halte lohnen das Öffnen nicht
const NEAR := 60.0              # Fahrgastraum statt Ersatzfläche
const FAR := 160.0              # darüber bleibt das Bild der geschlossenen Türen stehen
const LIGHT_DIST := 40.0

var state := SHUT
var warn := false               # Warnleuchte blinkt (Ansatzpunkt für einen Ton)
var _t := 0.0
var _look := 0.0
var _held := 0.0                # so lange wartet die abfahrbereite Bahn schon auf ihre Türen
var _dist := 0.0
var _secs: Array = []           # je Abschnitt {body, leaves, lamp, inlet, inner, shade, doors: [{z, half, k, wait, used, nodes, offs, light}]}
var _unit: Node3D
var drinnen := false            # der Spieler fährt mit: Fahrgastraum und einzelne Flügel bleiben sichtbar (mitfahrt.gd)
var _night := 0.0


func _init(bodies: Array) -> void:
	for b in bodies:
		var sec := (b as Node).find_child("Section_*", true, false) as Node3D
		if sec == null or not sec.has_meta("extras"):
			continue
		var ex: Dictionary = sec.get_meta("extras")
		var s := {"body": b, "leaves": null, "lamp": null, "inlet": null, "inner": null, "shade": null, "doors": []}
		var spans: Array = ex.get("doors", [])
		for i in spans.size() / 2:
			s.doors.append({"z": float(spans[i * 2]), "half": float(spans[i * 2 + 1]), "k": 0.0, "wait": 0.0, "used": false, "nodes": [], "offs": [], "light": null})
		for n in sec.get_children():
			var mi := n as MeshInstance3D
			if mi == null:
				continue
			for i in mi.mesh.get_surface_count():       # alle Seitenscheiben auf die Maße des Fahrgastraums
				var m := mi.mesh.surface_get_material(i)
				if m != null and String(m.resource_name) == "TramWindow":
					mi.set_surface_override_material(i, window(ex.get("inner", []), false))
			match String(mi.name).get_slice("_", 0):
				"Leaves": s.leaves = mi
				"DoorLamp": s.lamp = mi
				"Inlet": s.inlet = mi
				"Interior": s.inner = mi
				"DoorShade": s.shade = mi
				"Door": _add_leaf(s, mi)
				_: continue
			_dress(mi, ex.get("inner", []))
		if s.inner != null or not s.doors.is_empty():
			_secs.append(s)
	if not _secs.is_empty():
		_unit = (_secs[0].body as Node3D).get_parent() as Node3D
	_show()


func _add_leaf(s: Dictionary, mi: MeshInstance3D) -> void:
	var off: Array = (mi.get_meta("extras", {}) as Dictionary).get("open_offset", [0.09, 0.0, 0.0])
	var z := mi.get_aabb().get_center().z
	var best: Dictionary = {}
	for d: Dictionary in s.doors:
		if best.is_empty() or absf(d.z - z) < absf(best.z - z):
			best = d
	if best.is_empty():
		return
	best.nodes.append(mi)
	best.offs.append(Vector3(off[0], off[1], off[2]))
	mi.set_instance_shader_parameter("doorway", Vector2(best.z, best.half))


# --- Werkstoffe -----------------------------------------------------------------------------------------------------

## inner = [halbe Breite, Boden, Decke, Fenster unten, Fenster oben] des Modells
static func _dress(mi: MeshInstance3D, inner: Array) -> void:
	var nm := String(mi.name)
	var cast := nm.begins_with("Door_")
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if cast else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if nm.begins_with("DoorShade"):
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	elif cast or nm.begins_with("Leaves"):
		mi.lod_bias = 4.0
	for i in mi.mesh.get_surface_count():
		var m := mi.mesh.surface_get_material(i)
		if m == null:
			continue
		match String(m.resource_name):
			"TramInlet": mi.set_surface_override_material(i, window(inner, true))
			"TramInner": mi.set_surface_override_material(i, _inner_mat(inner))
			"TramPane": mi.set_surface_override_material(i, _pane_mat())
			"DoorLamp": mi.set_surface_override_material(i, _lamp_mat())


static func _key(kind: String, inner: Array) -> String:
	return "tram_%s_%d" % [kind, roundi(float(inner[0]) * 1000.0) if inner.size() > 0 else 0]


## Scheiben mit scheinbarem Innenraum in den Maßen des Modells
static func window(inner: Array, open_air: bool) -> ShaderMaterial:
	var key := _key("inlet" if open_air else "window", inner)
	if not CarModel._ai_light.has(key):
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/tram_window.gdshader")
		if inner.size() >= 5:
			m.set_shader_parameter("half_width", inner[0])
			m.set_shader_parameter("floor_y", inner[1])
			m.set_shader_parameter("ceil_y", inner[2])
			m.set_shader_parameter("pane", Vector2(inner[3], inner[4]))
		# Sitzreihen hinter den Scheiben im Mittelton des Bezugs (fahrgaeste.gd, bezug)
		m.set_shader_parameter("seat_col", Color(0.36, 0.28, 0.17) if inner.size() > 0 and float(inner[0]) > 1.15 else Color(0.55, 0.45, 0.20))
		m.set_shader_parameter("open_air", 1.0 if open_air else 0.0)
		CarModel._ai_light[key] = m
	return CarModel._ai_light[key]


static func _inner_mat(inner: Array) -> ShaderMaterial:
	var key := _key("inner", inner)
	if not CarModel._ai_light.has(key):
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/tram_inner.gdshader")
		if inner.size() >= 3:
			m.set_shader_parameter("half_width", inner[0])
			m.set_shader_parameter("floor_y", inner[1])
			m.set_shader_parameter("strip", Vector2(0.56, float(inner[2]) - 0.02))
		Fahrgaeste.bezug(m, "loewe" if inner.size() > 0 and float(inner[0]) > 1.15 else "punkte")          # der breite Wagen ist der NGT DX DD
		CarModel._ai_light[key] = m
	return CarModel._ai_light[key]


## Scheibe von innen: Vor ihr liegt der dunklere Wagen und nicht der Himmel. Das Autoglas (car_glass.gdshader) spiegelte dem Fahrgast
## die Wolken vor die Häuserzeile
static func _pane_mat() -> StandardMaterial3D:
	if not CarModel._ai_light.has("tram_pane"):
		var m := StandardMaterial3D.new()
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.albedo_color = Color(0.02, 0.03, 0.028, 0.16)
		m.roughness = 0.06
		m.metallic_specular = 0.12
		CarModel._ai_light["tram_pane"] = m
	return CarModel._ai_light["tram_pane"]


static func _lamp_mat() -> ShaderMaterial:
	if not CarModel._ai_light.has("tram_door_lamp"):
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/tram_door.gdshader")
		CarModel._ai_light["tram_door_lamp"] = m
	return CarModel._ai_light["tram_door_lamp"]


# --- Ablauf ---------------------------------------------------------------------------------------------------------

func closed() -> bool:
	return state == SHUT


## Haltezeit, die nicht abläuft, solange noch eine Tür offen ist. left kommt je Bild um die Bildzeit verringert herein, der Rest
## bis 0,02 s ist deshalb genau die gewartete Zeit. Im normalen Ablauf sind es höchstens gut 4 s. Nach MAX_HOLD gelten die Türen
## als geschlossen, auch wenn step() gar nicht mehr aufgerufen wird.
func hold(left: float) -> float:
	if state == SHUT or left >= 0.02:
		return left
	_held += 0.02 - left
	if _held < MAX_HOLD:
		return 0.02
	for s: Dictionary in _secs:
		for d: Dictionary in s.doors:
			if d.k > 0.0:
				_move(d, 0.0)
	_set_state(SHUT, 0.0)
	_show()
	return left


## left = verbleibende Haltezeit an einer Haltestelle, sonst 0
func step(delta: float, left: float) -> void:
	if _secs.is_empty() or (state == SHUT and left < SHORT_STOP):
		return
	_t += delta
	_look -= delta
	if _look <= 0.0:
		_look = 0.25
		_look_around()
	var all_shut := true
	match state:
		SHUT:
			_release()
			all_shut = false
		RELEASED:
			for s: Dictionary in _secs:
				for d: Dictionary in s.doors:
					if d.used and _t > d.wait:
						_move(d, move_toward(d.k, 1.0, delta / OPEN_TIME))
			if left < LEAD:
				_set_state(WARNING, 2.0)
			all_shut = false
		WARNING:
			if _t > WARN_TIME:
				_set_state(CLOSING, 2.0)
			all_shut = false
		CLOSING:
			for s: Dictionary in _secs:
				for d: Dictionary in s.doors:
					if d.k > 0.0:
						_move(d, move_toward(d.k, 0.0, delta / CLOSE_TIME))
						all_shut = false
	if all_shut:
		_set_state(SHUT, 0.0)
	_show()


func _release() -> void:
	# Fahrgäste drücken die Taster nacheinander, an manchen Türen will niemand ein- oder aussteigen
	var any := false
	var wartend := _wartender()
	for s: Dictionary in _secs:
		for d: Dictionary in s.doors:
			d.used = drinnen or wartend or randf() > 0.14
			d.wait = RELEASE_WAIT + randf() * randf() * 2.0
			any = any or d.used
	if not any:
		for s: Dictionary in _secs:
			if not s.doors.is_empty():
				s.doors[0].used = true
				break
	_look_around()
	if _dist < NEAR and _unit is TramUnit:
		Mitfahrt.bahn_besetzen(_unit as TramUnit)          # gleich ist der Fahrgastraum zu sehen
	_set_state(RELEASED, 1.0)


## Steht der Spieler am Bahnsteig, gehen alle Türen auf: Er drückt den Taster an der Tür, vor der er steht
func _wartender() -> bool:
	var tr: Variant = _unit.get("system").get("traffic") if _unit != null and _unit.get("system") != null else null
	var w: Variant = (tr as Object).get("walker") if tr != null else null
	return w is Node3D and (w as Node3D).global_position.distance_to((_secs[0].body as Node3D).global_position) < 70.0


## Türen eines Wagenabschnitts: [{z, half, k = Öffnung 0..1, …}]
func tueren(body: Node3D) -> Array:
	for s: Dictionary in _secs:
		if s.body == body:
			return s.doors
	return []


## Fahrgasträume mit ihren Sitzen: [[Abschnitt, Netz des Innenraums, seats aus dem Modell], …]
func raeume() -> Array:
	var r: Array = []
	for s: Dictionary in _secs:
		if s.inner == null:
			continue
		var sec := (s.inner as Node).get_parent()
		var ex: Dictionary = sec.get_meta("extras", {})
		r.append([s.body, s.inner, ex.get("seats", []), float((ex.get("inner", [1.0, 0.35]) as Array)[1])])
	return r


func fahrgast(an: bool) -> void:
	drinnen = an
	_look_around()
	_show()


func _set_state(to: int, sig: float) -> void:
	state = to
	if to == SHUT or to == RELEASED:
		_held = 0.0
	warn = to == WARNING or to == CLOSING
	_t = 0.0
	for s: Dictionary in _secs:
		for mi: MeshInstance3D in [s.lamp, s.leaves]:
			if mi != null:
				mi.set_instance_shader_parameter("door_sig", sig)
		for d: Dictionary in s.doors:
			for n: MeshInstance3D in d.nodes:
				n.set_instance_shader_parameter("door_sig", sig)


## Erst nach außen, dann zur Seite (Schwenkschiebetür wie beim Bus), an den Enden sanft
func _move(d: Dictionary, k: float) -> void:
	d.k = k
	var e := k * k * (3.0 - 2.0 * k)
	var k1 := clampf(e / 0.22, 0.0, 1.0)
	var k2 := clampf((e - 0.14) / 0.86, 0.0, 1.0)
	for i in d.nodes.size():
		var off: Vector3 = d.offs[i]
		var p := Vector3(off.x * k1, off.y * k1, off.z * k2)
		var n := d.nodes[i] as MeshInstance3D
		n.position = p
		n.set_instance_shader_parameter("leaf", p)


func _look_around() -> void:
	var cam := _unit.get_viewport().get_camera_3d() if _unit != null and _unit.is_inside_tree() else null
	_dist = INF
	if cam != null:
		for s: Dictionary in _secs:
			_dist = minf(_dist, (s.body as Node3D).global_position.distance_to(cam.global_position))
	var tr: Variant = _unit.get("system").get("traffic") if _unit != null and _unit.get("system") != null else null
	_night = float((tr as Object).get("night")) if tr != null else 0.0


## Was gerade zu sehen ist. Durch eine offene Tür reicht der Blick bis in die Nachbarabschnitte, deshalb gilt der
## Fahrgastraum für den ganzen Zug.
func _show() -> void:
	var any := false
	for s: Dictionary in _secs:
		for d: Dictionary in s.doors:
			any = any or d.k > 0.0
	var inside := drinnen or (any and _dist < NEAR)
	for s: Dictionary in _secs:
		var moved := false
		for d: Dictionary in s.doors:
			moved = moved or d.k > 0.0
		moved = drinnen or (moved and _dist < FAR)
		if s.inner != null:
			(s.inner as Node3D).visible = inside
		if s.leaves != null:
			(s.leaves as Node3D).visible = not moved
		if s.shade != null:
			(s.shade as Node3D).visible = not moved
		if s.inlet != null:
			(s.inlet as Node3D).visible = moved and not inside
		for d: Dictionary in s.doors:
			for n: MeshInstance3D in d.nodes:
				n.visible = moved
			_light(s, d)


## Einstiegslicht auf Trittkante und Bahnsteig, nur nachts und nah: ohne Schatten, weil der Lichtkegel klein ist
func _light(s: Dictionary, d: Dictionary) -> void:
	var want: float = clampf(d.k * 1.5, 0.0, 1.0) * smoothstep(0.25, 0.8, _night) if _dist < LIGHT_DIST else 0.0
	if d.light == null:
		if want <= 0.0:
			return
		var l := OmniLight3D.new()
		l.light_color = Color(1.0, 0.93, 0.80)
		l.omni_range = 3.2
		l.omni_attenuation = 1.4
		l.light_specular = 0.3
		l.shadow_enabled = false
		l.distance_fade_enabled = true
		l.distance_fade_begin = LIGHT_DIST * 0.6
		l.distance_fade_length = LIGHT_DIST * 0.3
		l.light_bake_mode = Light3D.BAKE_DISABLED
		(s.body as Node3D).add_child(l)
		l.position = Vector3(_door_x(d) + 0.25, 2.25, d.z)
		d.light = l
	(d.light as OmniLight3D).visible = want > 0.0
	(d.light as OmniLight3D).light_energy = 0.9 * want


static func _door_x(d: Dictionary) -> float:
	return (d.nodes[0] as MeshInstance3D).get_aabb().end.x if not d.nodes.is_empty() else 1.2
