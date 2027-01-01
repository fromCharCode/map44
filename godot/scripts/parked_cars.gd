class_name ParkedCars
extends Node3D
## Geparkte Autos am Straßenrand, Gullydeckel und Entwässerungsgitter (MultiMesh je Zelle, mit Kollision).

const CELL := 125.0
# aktuelle Modelle (tools/blender/cars_build.py), nach Häufigkeit im Stadtbild mehrfach genannt
const MODELS := ["kompakt_modern.glb", "kleinwagen_modern.glb", "suv_kompakt.glb", "kombi_nord.glb", "kompakt_modern.glb",
	"limousine_ober.glb", "suv_kompakt.glb", "kleinwagen_modern.glb", "suv_gross.glb", "kompakt_modern.glb",
	"elektro_limo.glb", "kombi_nord.glb", "transporter_modern.glb"]
const SIZES := {"kompakt_modern.glb": Vector3(1.78, 1.46, 4.3), "kleinwagen_modern.glb": Vector3(1.75, 1.45, 4.05),
	"suv_kompakt.glb": Vector3(1.84, 1.65, 4.5), "suv_gross.glb": Vector3(1.95, 1.76, 4.95),
	"kombi_nord.glb": Vector3(1.88, 1.48, 4.95), "limousine_ober.glb": Vector3(1.88, 1.47, 4.95),
	"elektro_limo.glb": Vector3(1.84, 1.44, 4.72), "transporter_modern.glb": Vector3(1.93, 1.97, 5.15)}
# Lackfarben nach Zulassungsanteilen (28 Einträge): rund 30 % Grau/Silber, 25 % Schwarz, 20 % Weiß, 11 % Blau,
# 7 % Rot, Rest Grün/Orange/Beige. Reihenfolge gemischt, weil die Kartendaten fortlaufend zählen
const COLORS := [
	Color(0.36, 0.37, 0.39), Color(0.05, 0.05, 0.06), Color(0.87, 0.87, 0.86), Color(0.50, 0.52, 0.55), Color(0.10, 0.16, 0.34),
	Color(0.09, 0.09, 0.10), Color(0.27, 0.28, 0.30), Color(0.55, 0.07, 0.09), Color(0.68, 0.69, 0.71), Color(0.05, 0.05, 0.06),
	Color(0.85, 0.86, 0.87), Color(0.36, 0.37, 0.39), Color(0.12, 0.12, 0.14), Color(0.16, 0.27, 0.21), Color(0.87, 0.87, 0.86),
	Color(0.27, 0.28, 0.30), Color(0.07, 0.08, 0.10), Color(0.14, 0.26, 0.48), Color(0.62, 0.63, 0.64), Color(0.85, 0.86, 0.87),
	Color(0.05, 0.05, 0.06), Color(0.50, 0.52, 0.55), Color(0.65, 0.10, 0.10), Color(0.09, 0.09, 0.10), Color(0.87, 0.87, 0.86),
	Color(0.20, 0.30, 0.42), Color(0.43, 0.44, 0.45), Color(0.62, 0.55, 0.44),
]
# Drei Stufen je Auto, alle Grenzen in m je Grafikstufe (Niedrig, Mittel, Hoch):
#   volles Modell   die nächsten NEAR_MAX Autos im Umkreis NEAR_IN
#   Mittelstufe     bis MID_R, rund 4400 Dreiecke, je Modell ein MultiMesh, nur in Kacheln nahe der Kamera
#   Hülle           bis FAR_R, 270 Dreiecke, je Zelle EIN MultiMesh für alle Modelle (CarStages)
# Hülle und Mittelstufe überblendet der Shader nach Entfernung, dafür fällt keine Rechenzeit an. Schatten wirft ein
# eigener Körper mit 84 Dreiecken bis SHADE_R, darüber hinaus genügt der dunkle Fleck unter der Hülle.
const NEAR_IN := [14.0, 18.0, 20.0]
static var NEAR_MAX := [3, 5, 8]           # über alle Kacheln zusammen; veränderlich für Messungen
const NEAR_HYST := 3.0
const MID_R := [40.0, 60.0, 60.0]
const FAR_R := [190.0, 240.0, 300.0]
const SHADE_R := [40.0, 60.0, 60.0]
const FADE := 0.3                          # s, so lange löst sich die Mittelstufe über dem vollen Modell auf

var terrain: Terrain


func build(t: Terrain, city: Dictionary) -> void:
	terrain = t
	_cars(city["parked"], _wall_grid((city.get("barriers", []) as Array) + _garden_lines(t)), _tree_grid(city.get("trees", [])))
	_details(city["manholes"], city["grates"])


static var _static_parts := {}             # dasselbe Verzeichnis wie CarStages.cache (main.gd leert es beim Beenden)


## Im Haupt-Thread vor dem ersten Kachelaufbau aufrufen: Der Kachel-Thread liest danach nur noch (gleichzeitiges
## Instanziieren derselben Szene in zwei Threads führte zu Abstürzen).
static func prewarm() -> void:
	CarStages.prewarm()
	_static_parts = CarStages.cache
	for st in ["mid", "hull", "shade"]:
		CarStages.material(st)
	CarStages.set_reach(MID_R[2], FAR_R[2], SHADE_R[2])
	CarContact.material("parked").set_shader_parameter("reach", Vector2(MID_R[2] - 3.0, MID_R[2] + 3.0))
	_reach_q = 2


func _cell(x: float, z: float) -> Vector2i:
	return Vector2i(floori((x + 1000.0) / CELL), floori((z + 1000.0) / CELL))


## Gartenzäune und Hecken der Kachel (vorgarten.gd) in der Form der Kartenmauern
static func _garden_lines(t: Terrain) -> Array:
	var out: Array = []
	var path := Vorgarten.DIR + Tile.key_at(t.center.x, t.center.y) + ".json"
	if not Vorgarten.enabled or not FileAccess.file_exists(path):
		return out
	var all: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	for e: Array in (all if all is Array else []):
		var pts: Array = []
		for i in range(0, (e[4] as Array).size() - 1, 2):
			pts.append([e[4][i], e[4][i + 1]])
		out.append({"kind": "wall", "pts": pts})
	return out


## Baumstämme je 8-m-Feld. dressing.gd hat die Bäume vorher bereinigt
static func _tree_grid(trees: Array) -> Dictionary:
	var out := {}
	for b: Array in trees:
		var key := Vector2i(floori(float(b[0]) / 8.0), floori(float(b[1]) / 8.0))
		if not out.has(key):
			out[key] = PackedVector2Array()
		out[key].append(Vector2(b[0], b[1]))
	return out


## Steht ein Stamm in der Grundfläche (dazu 15 cm für die halbe Stammdicke)?
static func _in_tree(trees: Dictionary, pos: Vector3, yaw: float, size: Vector3) -> bool:
	var to_car := Transform3D(Basis(Vector3.UP, yaw), pos).affine_inverse()
	for cx in range(floori((pos.x - 2.9) / 8.0), floori((pos.x + 2.9) / 8.0) + 1):
		for cz in range(floori((pos.z - 2.9) / 8.0), floori((pos.z + 2.9) / 8.0) + 1):
			for b: Vector2 in trees.get(Vector2i(cx, cz), PackedVector2Array()):
				var p := to_car * Vector3(b.x, pos.y, b.y)
				if absf(p.x) < size.x * 0.5 + 0.15 and absf(p.z) < size.z * 0.5 + 0.15:
					return true
	return false


## Mauerabschnitte je 16-m-Feld (Anfang und Ende abwechselnd), jeder in allen Feldern, in deren Nähe er liegt
func _wall_grid(barriers: Array) -> Dictionary:
	var out := {}
	for br in barriers:
		if not (String(br.get("kind", "")) in ["retaining_wall", "city_wall", "wall"]) or bool(br.get("bridge", false)):
			continue
		var pts: Array = br["pts"]
		for i in pts.size() - 1:
			var a := Vector2(pts[i][0], pts[i][1])
			var b := Vector2(pts[i + 1][0], pts[i + 1][1])
			var r := Rect2(a, Vector2.ZERO).expand(b).grow(3.0)      # halbe Diagonale des längsten Autos: 2,8 m
			for cx in range(floori(r.position.x / 16.0), floori(r.end.x / 16.0) + 1):
				for cz in range(floori(r.position.y / 16.0), floori(r.end.y / 16.0) + 1):
					var key := Vector2i(cx, cz)
					if not out.has(key):
						out[key] = PackedVector2Array()
					out[key].append(a)
					out[key].append(b)
	return out


## Läuft eine Mauer durch die Grundfläche? 10 cm Rand bleiben frei: Dicht an der Mauer zu parken ist erlaubt.
static func _in_wall(walls: Dictionary, pos: Vector3, yaw: float, size: Vector3) -> bool:
	var segs: PackedVector2Array = walls.get(Vector2i(floori(pos.x / 16.0), floori(pos.z / 16.0)), PackedVector2Array())
	if segs.is_empty():
		return false
	var to_car := Transform3D(Basis(Vector3.UP, yaw), pos).affine_inverse()
	var hx := size.x * 0.5 - 0.1
	var hz := size.z * 0.5 - 0.1
	var foot := PackedVector2Array([Vector2(-hx, -hz), Vector2(hx, -hz), Vector2(hx, hz), Vector2(-hx, hz)])
	var at := Vector2(pos.x, pos.z)
	for i in range(0, segs.size(), 2):
		if Geometry2D.get_closest_point_to_segment(at, segs[i], segs[i + 1]).distance_squared_to(at) > 9.0:
			continue
		var a := to_car * Vector3(segs[i].x, pos.y, segs[i].y)
		var b := to_car * Vector3(segs[i + 1].x, pos.y, segs[i + 1].y)
		var line := PackedVector2Array([Vector2(a.x, a.z), Vector2(b.x, b.z)])
		if not Geometry2D.intersect_polyline_with_polygon(line, foot).is_empty():
			return true
	return false


func _cars(parked: Array, walls: Dictionary, trees: Dictionary) -> void:
	var nums := {}                                 # [file, cell] -> Anzahl
	for pk in parked:
		var file: String = MODELS[int(pk[3]) % MODELS.size()]
		if file == "transporter_modern.glb" and int(pk[3]) % 3 != 0:
			file = "kompakt_modern.glb"
		var pos := Vector3(pk[0], 0, pk[1])
		var size: Vector3 = SIZES.get(file, Vector3(1.8, 1.4, 4.4))
		var fit: Array = _fit_ground(pos, float(pk[2]), size) if pk.size() < 5 else [Transform3D(Basis(Vector3.UP, float(pk[2])), Vector3(pos.x, pk[4], pos.z)), true]      # fünfte Angabe: Höhe eines Parkdecks
		if not fit[1] or _in_wall(walls, pos, float(pk[2]), size) or _in_tree(trees, pos, float(pk[2]), size):
			continue                               # Böschung, Straßenende, Mauer, Zaun oder Baum: hier könnte kein Auto stehen
		var cell := _cell(pos.x, pos.z)
		var key := [file, cell]
		var li: int = nums.get(key, 0)
		nums[key] = li + 1
		if not _cells.has(cell):
			_cells[cell] = PackedInt32Array()
		var i := _spots.size()
		_cells[cell].append(i)
		_spots.append([(fit[0] as Transform3D).origin, key, li, fit[0], COLORS[(int(pk[3]) / 3) % COLORS.size()],
			fposmod(pos.x * 0.731 + pos.z * 1.137, 1.0), true, null, 0, i])
	for cell in _cells:
		var list: PackedInt32Array = _cells[cell]
		var px: Array = []
		var pc: Array = []
		var ps: Array = []
		for i in list:
			var sp: Array = _spots[i]
			px.append(sp[3])
			pc.append(sp[4])
			ps.append(_custom(sp))
		var mm := CarStages.new_multimesh(CarStages.hull_mesh())
		RenderUtil.fill_multimesh(mm, px, Transform3D.IDENTITY, pc, ps, true)          # ein- und ausparkende Wagen: _show_far
		var inst := MultiMeshInstance3D.new()
		inst.multimesh = mm
		inst.material_override = CarStages.material("hull")
		inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		# Godot misst zur Mitte der Zelle, die Autos blendet der Shader einzeln aus: Zuschlag ist die halbe Zellendiagonale
		inst.visibility_range_end = FAR_R[2] + CELL * 0.71
		add_child(inst)
		_hulls.append(inst)
		if OS.get_thread_caller_id() != OS.get_main_thread_id():
			OS.delay_usec(300)                     # Renderer-Befehle strecken, siehe RenderUtil.fill_multimesh
		# Kollision: eine Box je Auto
		var body := StaticBody3D.new()
		body.collision_layer = 1
		body.set_meta("parked_owner", self)
		add_child(body)
		for n in list.size():
			var sp: Array = _spots[list[n]]
			sp[7] = mm
			sp[8] = n
			var cs := CollisionShape3D.new()
			cs.set_meta("pk", [sp[1], sp[2]])
			var bs := BoxShape3D.new()
			var sz: Vector3 = SIZES[sp[1][0]]
			bs.size = Vector3(sz.x, sz.y - 0.35, sz.z)
			cs.shape = bs
			cs.transform = (sp[3] as Transform3D) * Transform3D(Basis(), Vector3(0, 0.35 + (sz.y - 0.35) * 0.5, 0))
			body.add_child(cs)


## je Auto [Ort, [Datei, Zelle], Nummer, Transform, Farbe, Kennzahl, vorhanden, MultiMesh der Hülle, Platz darin, eigener
## Index]. TrafficParking liest die ersten sieben Einträge und schaltet Plätze über _near, _leave und _show_far.
var _spots: Array = []
var _group_mms := {}     # leer; TrafficParking fragt danach, die Farbe setzt jetzt _show_far
var _cells := {}         # Zelle -> Indizes in _spots
var _hulls: Array[MultiMeshInstance3D] = []
var _act := {}           # Index -> [Platz Mittelstufe, Platz Schattenkörper, Deckung der Mittelstufe, Platz der dunklen Zone am Boden]
var _pools := {}         # Modelldatei -> CarStages.Pool, dazu "shade" und "contact"
var _near := {}          # Index -> [Knoten, Modelldatei, geht weg?]
var _want: Array = []    # Kandidaten für das volle Modell [Abstand², Index], nächste zuerst
var _spare := {}         # Modelldatei -> Array freier Detailmodelle
var _at := Vector3.INF   # Kameraort der letzten Einteilung
var _q := -1             # Grafikstufe, auf die die Sichtweite der Hüllen steht
static var _near_total := 0
static var _reach_q := -1


func _ready() -> void:
	# Der Kachelbau nimmt alle Kleinteile aus der globalen Beleuchtung (RenderUtil.gi_off). Autos ohne sie spiegeln nur den
	# freien Himmel und leuchten in Straßenschluchten seitlich grau.
	for h in _hulls:
		h.gi_mode = GeometryInstance3D.GI_MODE_DYNAMIC


func _custom(sp: Array) -> Color:
	return Color(sp[5], 0.0, float(CarStages.row_of(sp[1][0])), 0.0)


func _process(dt: float) -> void:
	## Einteilen, sobald sich die Kamera 2 m bewegt hat; volle Modelle höchstens eins je Bild aufstellen, damit nichts stockt
	if _spots.is_empty():
		return
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	var q := _quality()
	if q != _q:
		_q = q
		for h in _hulls:
			h.visibility_range_end = FAR_R[q] + CELL * 0.71
	if q != _reach_q:
		_reach_q = q
		CarStages.set_reach(MID_R[q], FAR_R[q], SHADE_R[q])
		CarContact.material("parked").set_shader_parameter("reach", Vector2(MID_R[q] - 3.0, MID_R[q] + 3.0))
		CarModel.set_quality(q)
		CarSky.ensure(get_tree())
	var at := cam.global_position
	if at.distance_squared_to(_at) > 4.0:
		_sort(at, MID_R[q] + 7.0, NEAR_IN[q], at.distance_squared_to(_at) > 400.0)
		_at = at
	_swap(at, q)
	_fade(dt)
	for k in _pools:
		(_pools[k] as CarStages.Pool).flush()


func _quality() -> int:
	var env = get_tree().current_scene.get("env_mgr") if get_tree().current_scene != null else null
	return clampi(int(env.quality), 0, 2) if env != null else 2


## Autos im Umkreis r in die Mittelstufe aufnehmen, die übrigen entlassen. jump: Kamera gesprungen, ohne Überblendung
func _sort(at: Vector3, r: float, near: float, jump: bool) -> void:
	for i in _act.keys():
		if at.distance_squared_to(_spots[i][0]) > (r + 4.0) * (r + 4.0):
			if _near.has(i):
				_leave(i)
			_release(i)
	_want.clear()
	var c0 := _cell(at.x - r, at.z - r)
	var c1 := _cell(at.x + r, at.z + r)
	for cx in range(c0.x, c1.x + 1):
		for cz in range(c0.y, c1.y + 1):
			for i in _cells.get(Vector2i(cx, cz), PackedInt32Array()):
				var sp: Array = _spots[i]
				if not sp[6]:
					continue
				var d := at.distance_squared_to(sp[0])
				if d < r * r and not _act.has(i):
					_act[i] = [_pool(sp[1][0]).take(sp[3], sp[4], _custom(sp)), _pool("shade").take(sp[3], sp[4], _custom(sp)), 1.0,
						_pool("contact").take(sp[3], sp[4], _custom(sp))]
				if d < near * near:
					_want.append([d, i])
	_want.sort_custom(func(a, b): return a[0] < b[0])
	for i in _near.keys():
		var d := at.distance_to(_spots[i][0])
		if d > near + NEAR_HYST:
			_near[i][2] = true
			if jump:
				_leave(i)


func _pool(key: String) -> CarStages.Pool:
	if not _pools.has(key):
		var p: CarStages.Pool
		match key:
			"shade": p = CarStages.Pool.new(CarStages.shade_mesh(), CarStages.material("shade"), true)
			"contact": p = CarStages.Pool.new(CarContact.mesh(), CarContact.material("parked"), false)
			_: p = CarStages.Pool.new(CarStages.mid_mesh(key), CarStages.material("mid"), false)
		add_child(p.inst)
		_pools[key] = p
	return _pools[key]


func _release(i: int) -> void:
	if not _act.has(i):
		return
	_pool(_spots[i][1][0]).drop(_act[i][0])
	_pool("shade").drop(_act[i][1])
	_pool("contact").drop(_act[i][3])
	_act.erase(i)


## Die nächsten Autos bekommen das volle Modell. Sind alle vergeben, weicht das fernste dieser Kachel.
func _swap(at: Vector3, q: int) -> void:
	for w in _want:
		var i: int = w[1]
		if _near.has(i):
			_near[i][2] = false
			continue
		if not _act.has(i):
			continue
		if _near_total < int(NEAR_MAX[q]):
			_enter(i)
			return
		for k in _near:
			if _near[k][2]:
				return                             # es wird schon ein Platz frei
		var worst := -1
		var wd := sqrt(at.distance_squared_to(_spots[i][0])) + 2.0
		for k in _near:
			var d := at.distance_to(_spots[k][0])
			if d > wd:
				wd = d
				worst = k
		if worst >= 0:
			_near[worst][2] = true
		return


## Die Mittelstufe liegt deckungsgleich über dem vollen Modell und löst sich darüber auf, beim Entfernen umgekehrt
func _fade(dt: float) -> void:
	for i in _near.keys():
		var a: Array = _act[i]
		var goal := 1.0 if _near[i][2] else 0.0
		if a[2] == goal:
			if goal > 0.5:
				_leave(i)
			continue
		a[2] = move_toward(a[2], goal, dt / FADE)
		_pool(_spots[i][1][0]).cover(a[0], a[2])


func _enter(i: int) -> void:
	var sp: Array = _spots[i]
	var file: String = sp[1][0]
	var node: Node3D
	var free: Array = _spare.get(file, [])
	if free.is_empty():
		node = CarModel.make_ai(file, sp[4], sp[5])["root"]
		_lean(node, file)
		add_child(node)
	else:
		node = free.pop_back()
		CarModel.repaint(node, sp[4], sp[5])
		node.visible = true
	node.global_transform = sp[3]
	_near[i] = [node, file, false]
	_near_total += 1
	_pool("shade").cover(_act[i][1], 0.0)


## Volles Modell für Parker: Das Fernmodell im Baum entfällt, weil ab 20 m die Mittelstufe steht. Modelle ohne eigenen
## Schattenkörper bekommen die Mittelstufe dafür (4400 statt rund 100 000 Dreiecke je Schattenstufe).
func _lean(node: Node3D, file: String) -> void:
	CarContact.remove(node)                        # die dunkle Zone am Boden bleibt beim Platz, siehe _pool("contact")
	var far := node.find_child("Far", true, false)
	if far != null:
		CarModel.near_alone(node)
		far.get_parent().remove_child(far)
		far.free()
	if node.find_child("Shade", true, false) != null:       # neuere Modelle bringen ihren Schattenkörper mit
		return
	for n in node.find_children("*", "MeshInstance3D", true, false):
		(n as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if not CarStages.cache.has("mat_near"):
		CarStages.cache["mat_near"] = StandardMaterial3D.new()
	var sh := MeshInstance3D.new()
	sh.name = "Shade"
	sh.mesh = CarStages.mid_mesh(file)
	sh.material_override = CarStages.cache["mat_near"]
	sh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	node.add_child(sh)


## Volles Modell sofort wegnehmen, die Mittelstufe steht wieder ganz
func _leave(i: int) -> void:
	var it: Array = _near[i]
	_near.erase(i)
	_near_total -= 1
	(it[0] as Node3D).visible = false
	if not _spare.has(it[1]):
		_spare[it[1]] = []
	if (_spare[it[1]] as Array).size() < 2:
		_spare[it[1]].append(it[0])
	else:
		(it[0] as Node).queue_free()
	if _act.has(i):
		_act[i][2] = 1.0
		_pool(it[1]).cover(_act[i][0], 1.0)
		_pool("shade").cover(_act[i][1], 1.0)


## Auto zeigen oder wegnehmen (angestoßen, ausgeparkt, eingeparkt), Farbe aus dem Eintrag übernehmen
func _show_far(sp: Array, on: bool) -> void:
	var i: int = sp[9]
	if _near.has(i):
		_leave(i)
	_release(i)
	var mm: MultiMesh = sp[7]
	var xf: Transform3D = sp[3]
	mm.set_instance_transform(sp[8], xf if on else Transform3D(Basis().scaled(Vector3.ZERO), xf.origin))
	if on:
		mm.set_instance_color(sp[8], sp[4])
	_at = Vector3.INF                              # im nächsten Bild neu einteilen


func _exit_tree() -> void:
	for i in _near.keys():
		_leave(i)
	_at = Vector3.INF


## Auto auf das Gelände stellen: Höhe und Neigung aus den vier Radaufstandspunkten (halb auf dem Bordstein!).
## Rückgabe [Transform, steht es dort glaubhaft?]
func _fit_ground(pos: Vector3, yaw: float, size: Vector3) -> Array:
	var b := Basis(Vector3.UP, yaw)
	var hx := size.x * 0.42
	var hz := size.z * 0.32
	var pts := [Vector3(-hx, 0, -hz), Vector3(hx, 0, -hz), Vector3(-hx, 0, hz), Vector3(hx, 0, hz)]
	var raw := PackedFloat32Array()
	for q in pts:
		var w: Vector3 = pos + b * q
		raw.append(terrain.height_at(w.x, w.z))
	# Trifft ein Rad eine Mauerlinie, springt dort die Höhe. Maßstab ist deshalb der mittlere von fünf Werten, davon darf ein
	# Rad so weit abweichen, wie es 17 % Steigung und ein Bordstein zulassen (steilste Straßen in Loschwitz: rund 15 %).
	var five := raw.duplicate()
	five.append(terrain.height_at(pos.x, pos.z))
	five.sort()
	var lim := 0.10 + 0.17 * Vector2(hx, hz).length()
	var ys := PackedFloat32Array()
	for h in raw:
		ys.append(clampf(h, five[2] - lim, five[2] + lim))
	var pitch := clampf(atan2((ys[0] + ys[1] - ys[2] - ys[3]) * 0.5, hz * 2.0), -deg_to_rad(12.0), deg_to_rad(12.0))
	# Drehung um +Z hebt die rechte Seite
	var roll := clampf(atan2((ys[1] + ys[3] - ys[0] - ys[2]) * 0.5, hx * 2.0), -deg_to_rad(9.0), deg_to_rad(9.0))
	var xf := Transform3D(b * Basis(Vector3.RIGHT, pitch) * Basis(Vector3.BACK, roll), Vector3(pos.x, (ys[0] + ys[1] + ys[2] + ys[3]) * 0.25, pos.z))
	var off := 0
	var worst := 0.0
	for k in 4:
		var d := absf((xf * (pts[k] as Vector3)).y - raw[k])
		worst = maxf(worst, d)
		off += 1 if d > 0.3 else 0
	if off >= 2 or worst >= 0.5:
		return [xf, false]
	# Die Stoßfänger reichen 0,7 bis 0,9 m über die Räder hinaus: Sie dürfen weder in Hang oder Mauer stecken noch über das
	# Ende einer Zufahrt in die Luft ragen
	for sz: float in [-0.49, 0.49]:
		for sx: float in [-0.45, 0.0, 0.45]:
			var p := xf * Vector3(size.x * sx, 0.0, size.z * sz)
			if absf(terrain.height_at(p.x, p.z) - p.y) > 0.5:
				return [xf, false]
	return [xf, true]


## Vom Spieler angestoßen: Auto aus dem MultiMesh nehmen und als Physikkörper weiterführen.
func knock(shape_node: Node, dv: Vector3, w_y: float) -> void:
	if not is_instance_valid(shape_node) or not shape_node.has_meta("pk"):
		return
	var cs := shape_node as CollisionShape3D
	if cs.disabled:
		return
	var meta: Array = shape_node.get_meta("pk")
	var key: Array = meta[0]
	var li: int = meta[1]
	var file: String = key[0]
	var xf := cs.global_transform * Transform3D(Basis(), -cs.position)
	var color := Color.WHITE
	var num := 0.0
	for i in _spots.size():
		var sp: Array = _spots[i]
		if sp[2] == li and sp[1] == key:
			xf = sp[3]
			color = sp[4]
			num = sp[5]
			sp[6] = false                      # steht nicht mehr am Straßenrand
			if _near.has(i):
				_leave(i)
			_show_far(sp, false)
			break
	cs.set_deferred("disabled", true)
	var body := RigidBody3D.new()
	body.name = "ParkedWreck"
	body.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_ON     # Kachel selbst ist OFF
	body.mass = 1250.0
	body.collision_layer = 4
	body.collision_mask = 1 | 2 | 4
	body.linear_damp = 0.12
	body.angular_damp = 1.6
	body.center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	body.center_of_mass = Vector3(0, 0.55, 0)
	var pm := PhysicsMaterial.new()
	pm.friction = 0.8
	pm.bounce = 0.05
	body.physics_material_override = pm
	var sz: Vector3 = SIZES.get(file, Vector3(1.8, 1.4, 4.4))
	var shape := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(sz.x, sz.y - 0.35, sz.z)
	shape.shape = bs
	shape.position = Vector3(0, 0.35 + (sz.y - 0.35) * 0.5, 0)
	body.add_child(shape)
	var made := CarModel.make_ai(file, color, num)
	body.add_child(made["root"])
	add_child(body)
	body.global_transform = xf.translated(Vector3(0, 0.02, 0))
	body.linear_velocity = dv
	body.angular_velocity = Vector3(0, w_y, 0)
	DamageWreck.take(body, made, file, sz, 12.0 if dv.length() > 0.8 else 0.0)      # SCHADEN: Räder, Beulen, Alarm (damage_wreck.gd)


func _details(manholes: Array, grates: Array) -> void:
	## Gullydeckel und Entwässerungsgitter, je 125-m-Zelle ein MultiMesh (die Sichtweite misst Godot zur
	## Zellmitte – ein MultiMesh je Kachel war nur nahe der Kachelmitte sichtbar).
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.09, 0.09, 0.1)
	mat.metallic = 0.7
	mat.roughness = 0.5
	var disc := CylinderMesh.new()
	disc.top_radius = 0.36
	disc.bottom_radius = 0.36
	disc.height = 0.03
	disc.radial_segments = 14
	disc.rings = 1
	var box := BoxMesh.new()
	box.size = Vector3(0.55, 0.03, 0.34)
	var cells := {}
	for m in manholes:
		var key := [0, _cell(m[0], m[1])]
		if not cells.has(key):
			cells[key] = []
		cells[key].append(Transform3D(Basis(), Vector3(m[0], terrain.height_at(m[0], m[1]) + 0.012, m[1])))
	for g in grates:
		var key := [1, _cell(g[0], g[1])]
		if not cells.has(key):
			cells[key] = []
		cells[key].append(Transform3D(Basis(Vector3.UP, g[2]), Vector3(g[0], terrain.height_at(g[0], g[1]) + 0.012, g[1])))
	for key in cells:
		var xfs: Array = cells[key]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = disc if key[0] == 0 else box
		RenderUtil.fill_multimesh(mm, xfs)
		var inst := MultiMeshInstance3D.new()
		inst.multimesh = mm
		inst.material_override = mat
		inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		inst.visibility_range_end = RenderUtil.cell_range(180.0, RenderUtil.half_extent(xfs))
		inst.visibility_range_end_margin = 20.0
		inst.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
		add_child(inst)
