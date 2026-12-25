class_name TreeLOD
extends Node3D
## Bäume der geladenen Kacheln: Fernbäume je Kachel, dazu rund um die Kamera Zellen (50 m) mit den Netzen L0/L1/L2.
##
## Die Überblendung eines Baums rechnet der Shader aus der Entfernung (TreeModels, shaders/tree_near.gdshader). Hier
## bekommt jede Zelle je Art und Stufe genau die Bäume, die der Shader dort zeigen kann, mit SLACK Metern Zuschlag.
## Ganze Zellen in allen Stufen zu zeichnen war einfacher, kostete aber mehrfach so viele Dreiecke, denn im Shader auf
## einen Punkt gezogene Bäume laufen trotzdem durch den Vertex-Shader. Neu sortiert wird eine Zelle erst, wenn die
## Kamera weiter gefahren ist, als ihr Zuschlag oder ihr Abstand zur nächsten Stufengrenze deckt.
## Schatten werfen eigene, gröbere Netze (STAGES): Eine Krone liegt meist in zwei bis drei Schattenkaskaden zugleich.
## Der Knoten läuft ohne Physik-Interpolation (sonst gleiten neu belegte Instanzen einen Physikschritt lang).

## Zuschlag auf die Stufengrenzen in Metern; deckt die Fahrt zwischen zwei Sortierungen
const SLACK := 5.0
## Zeit je Bild fürs Sortieren (Mikrosekunden), die nächsten Zellen zuerst
const BUDGET := 900
## Knoten je Art und Zelle: [Detailstufe, nur Schatten]
const STAGES := [[0, false], [1, false], [2, false], [1, true], [2, true]]


class NearCell:
	var d: Dressing
	var key: Vector2i
	var at := Vector3.ZERO          # Kameraort der letzten Sortierung
	var room := -1.0                # so weit darf die Kamera sich entfernen, bis neu sortiert wird
	var nodes := {}                 # Art * 8 + Stufe -> [MultiMeshInstance3D, Baumnummern]

	func clear() -> void:
		for e in nodes.values():
			(e[0] as Node).queue_free()
		nodes.clear()


var tiles := {}                 # Dressing -> Baumdaten (TreeModels.build_tile), {} solange der Aufbau läuft
var focus := Vector3.ZERO
var _q := -1
var _timer := 0.0
var _last_eye := Vector3(1e9, 0, 1e9)
var _dirty := false
var _temporal := true
var _cells := {}                # [Dressing-ID, Zelle] -> NearCell
var _from := PackedFloat32Array()        # je Eintrag in STAGES: ab und bis zu dieser Entfernung gebraucht
var _to := PackedFloat32Array()
var _edges := PackedFloat32Array()       # alle Stufengrenzen
static var _geuebt := false      # Der erste Auftrag überhaupt läuft allein, siehe parallel.gd
var _wartend: Array = []        # [Dressing, Bäume, Gelände], solange er läuft
var _jobs := {}                 # Dressing-ID -> [Task-ID, Ergebnis-Array]

var _sun: DirectionalLight3D
var _sonne := Vector3.ZERO      # zuletzt an die Shader gegeben

static var instance: TreeLOD


func setup() -> void:
	instance = self
	process_priority = 100          # nach der Kamera: cam_pos muss zum Bild passen
	TreeModels.prewarm()
	# Beim Laden werden schon Zellen sortiert, bevor main.gd die Grafikstufe setzt: Ohne Stufengrenzen bräche _sort ab
	set_quality(TreeModels.quality)


func register(d: Dressing) -> void:
	if d.tree_data.is_empty() or tiles.has(d):
		return
	# Bäume aus Dressing (falls dort noch Kugelkronen gebaut wurden) weichen den eigenen
	var old := {}
	for mm in d.tree_data.get("mm", []):
		old[mm] = true
	if not old.is_empty():
		for c in d.get_children():
			if c is MultiMeshInstance3D and old.has((c as MultiMeshInstance3D).multimesh):
				(c as Node).queue_free()
	d.tree_data["mm"] = []
	var tile := d.get_parent() as Tile
	if tile != null:
		start(d, tile.city.get("trees", []), tile.terrain)


func start(d: Dressing, trees: Array, ter: Terrain) -> void:
	tiles[d] = {}
	if not _geuebt and not _jobs.is_empty():
		_wartend.append([d, trees, ter])
		return
	# 10 000 bis 18 000 Bäume je Kachel: Artenwahl und Puffer im Arbeits-Thread, sonst stockt das Bild
	var res: Array = []
	_jobs[d.get_instance_id()] = [WorkerThreadPool.add_task(func(): res.append(TreeModels.build_tile(trees, ter))), res, d]


func _collect_jobs() -> void:
	for id in _jobs.keys():
		var j: Array = _jobs[id]
		if not WorkerThreadPool.is_task_completed(j[0]):
			continue
		WorkerThreadPool.wait_for_task_completion(j[0])
		_geuebt = true
		_jobs.erase(id)
		var td: Dictionary = j[1][0]
		if not is_instance_valid(j[2]) or not tiles.has(j[2]):
			for n in td["insts"]:
				(n as Node).free()
			continue
		for n in td["insts"]:
			add_child(n)
		tiles[j[2]] = td
		_dirty = true
	_start_waiting()


func _start_waiting() -> void:
	if not _wartend.is_empty() and (_geuebt or _jobs.is_empty()):
		var lst := _wartend
		_wartend = []
		for w: Array in lst:
			if is_instance_valid(w[0]) and tiles.has(w[0]):
				start(w[0], w[1], w[2])


func unregister(d: Dressing) -> void:
	var id := d.get_instance_id()
	if _jobs.has(id):
		# läuft noch und liest das Gelände der Kachel: abwarten, bevor die Kachel freigegeben wird
		WorkerThreadPool.wait_for_task_completion(_jobs[id][0])
		for n in _jobs[id][1][0]["insts"]:
			(n as Node).free()
		_geuebt = true
		_jobs.erase(id)
	for n in (tiles.get(d, {}) as Dictionary).get("insts", []):
		if is_instance_valid(n):
			(n as Node).queue_free()
	tiles.erase(d)
	for k in _cells.keys():
		if k[0] == id:
			(_cells[k] as NearCell).clear()
			_cells.erase(k)
	_dirty = true


func _exit_tree() -> void:
	for id in _jobs:
		WorkerThreadPool.wait_for_task_completion(_jobs[id][0])
	_jobs.clear()
	_wartend.clear()
	instance = null
	# Statisch gehaltene Texturen und Materialien vor dem Herunterfahren loslassen, sonst gibt Godot sie erst nach
	# dem RenderingServer frei (Absturz beim Beenden, siehe main.gd _release_statics)
	TreeModels.release()
	Allotments._mats.clear()
	preload("res://scripts/park_beds.gd").release()
	preload("res://scripts/park_gardens.gd").release()
	preload("res://scripts/baumscheiben.gd").release()
	GroundCover._hof_data = null


func remove_tree(d: Dressing, e: int) -> Array:
	## Baum e der Kachel d dauerhaft entfernen (umgefahren); gibt die Modellteile der Art zurück
	if not d.tree_data.has("dead"):
		d.tree_data["dead"] = {}
	d.tree_data["dead"][e] = true
	var td: Dictionary = tiles.get(d, {})
	if td.is_empty():
		return []
	if not td.has("dead"):
		td["dead"] = {}
	td["dead"][e] = true
	d.tree_data["xf"][e] = td["xf"][e]          # Lage des umfallenden Körpers: Maßstab des hier gezeigten Modells
	var p: Vector3 = td["pos"][e]
	(td["mm"][e] as MultiMesh).set_instance_transform(td["mi"][e], Transform3D(Basis().scaled(Vector3.ZERO), p))
	var ck := Vector2i(floori(p.x / TreeModels.NEAR_CELL), floori(p.z / TreeModels.NEAR_CELL))
	var c: NearCell = _cells.get([d.get_instance_id(), ck])
	if c != null:
		_sort(c, _eye())           # sofort, der fallende Körper steht schon da
	return TreeModels.solid_parts(int(td["sp"][e]))


func set_quality(q: int) -> void:
	if q == _q:
		return
	_q = q
	TreeModels.set_quality(q)
	var b := TreeModels.bands
	var w := TreeModels.cast
	_from = PackedFloat32Array([-1.0, b[0], b[2], -1.0, w.x])
	_to = PackedFloat32Array([b[1], b[3], b[5], w.x, w.y])
	_edges = PackedFloat32Array([b[0], b[1], b[2], b[3], b[5], w.x, w.y])
	for k in STAGES.size():
		_from[k] -= SLACK
		_to[k] += SLACK if _to[k] > 0.0 else 0.0
	for c: NearCell in _cells.values():
		c.room = -1.0
	_dirty = true


func _eye() -> Vector3:
	var cam := get_viewport().get_camera_3d()
	return cam.global_position if cam != null else focus


func _process(delta: float) -> void:
	var eye := _eye()
	TreeModels.set_camera(eye)
	if _sun == null:
		_sun = get_tree().root.find_child("Sun", true, false) as DirectionalLight3D
	if _sun != null:
		var s := _sun.global_basis.z
		s *= smoothstep(0.02, 0.12, s.y) if _sun.visible else 0.0
		if s.distance_squared_to(_sonne) > 1e-6:
			_sonne = s
			TreeModels.set_sonne(s)
	if not _jobs.is_empty():
		_collect_jobs()
	elif not _wartend.is_empty():
		_start_waiting()
	_timer -= delta
	if _timer <= 0.0:
		_timer = 0.2
		var vp := get_viewport()
		var temporal := vp.use_taa or vp.scaling_3d_mode == Viewport.SCALING_3D_MODE_FSR2
		if temporal != _temporal:
			_temporal = temporal
			TreeModels.set_jitter(temporal)
	if _dirty or eye.distance_squared_to(_last_eye) > 64.0:
		_last_eye = eye
		_dirty = false
		_refresh(eye)
	# fällige Zellen, nächste zuerst
	var due: Array = []
	for c: NearCell in _cells.values():
		if c.room < 0.0 or eye.distance_squared_to(c.at) > c.room * c.room:
			due.append([Vector2(eye.x, eye.z).distance_squared_to((Vector2(c.key) + Vector2(0.5, 0.5)) * TreeModels.NEAR_CELL), c])
	if due.is_empty():
		return
	due.sort_custom(func(x, y): return x[0] < y[0])
	var t0 := Time.get_ticks_usec()
	for e in due:
		_sort(e[1], eye)
		if Time.get_ticks_usec() - t0 > BUDGET:
			break


func _refresh(eye: Vector3) -> void:
	## Zellen im Umkreis an- und abmelden. 20 m Vorlauf: aufgerufen wird erst nach 8 m Fahrt.
	var c := TreeModels.NEAR_CELL
	var reach := float(TreeModels.bands[5]) + c * 0.7072 + 20.0
	var f := Vector2(eye.x, eye.z)
	var r := ceili(reach / c)
	var cx := floori(f.x / c)
	var cz := floori(f.y / c)
	for d in tiles.keys():
		if not is_instance_valid(d):
			tiles.erase(d)
			continue
		if (tiles[d] as Dictionary).is_empty():
			continue
		var have: Dictionary = tiles[d]["cells"]
		var id: int = d.get_instance_id()
		for ix in range(cx - r, cx + r + 1):
			for iz in range(cz - r, cz + r + 1):
				var ck := Vector2i(ix, iz)
				if not have.has(ck) or _cells.has([id, ck]) or f.distance_to((Vector2(ck) + Vector2(0.5, 0.5)) * c) > reach:
					continue
				var n := NearCell.new()
				n.d = d
				n.key = ck
				_cells[[id, ck]] = n
	for k in _cells.keys():
		if f.distance_to((Vector2(k[1]) + Vector2(0.5, 0.5)) * c) > reach + 15.0:
			(_cells[k] as NearCell).clear()
			_cells.erase(k)


func _sort(c: NearCell, eye: Vector3) -> void:
	## Bäume der Zelle auf die Stufen verteilen; nur geänderte Listen bekommen ein neues MultiMesh
	if not is_instance_valid(c.d) or (tiles.get(c.d, {}) as Dictionary).is_empty():
		return
	var td: Dictionary = tiles[c.d]
	var dead: Dictionary = td.get("dead", {})
	var pos: PackedVector3Array = td["pos"]
	var group: Dictionary = td["cells"][c.key]
	var lo := 1e9
	var hi := 0.0
	for s in group:
		var lists := [[], [], [], [], []]
		for i in group[s]:
			if dead.has(i):
				continue
			var dist := eye.distance_to(pos[i])
			lo = minf(lo, dist)
			hi = maxf(hi, dist)
			for k in 5:
				if dist > _from[k] and dist < _to[k]:
					(lists[k] as Array).append(i)
		for k in 5:
			_fill(c, s, k, lists[k], td["xf"])
	var gap := 1e9
	for e in _edges:
		gap = minf(gap, maxf(lo - e, e - hi))
	c.at = eye
	c.room = maxf(SLACK, gap) - 1.5


func _fill(c: NearCell, s: int, k: int, list: Array, xf: Array) -> void:
	var key := s * 8 + k
	var e: Array = c.nodes.get(key, [])
	if list.is_empty():
		if not e.is_empty():
			(e[0] as Node).queue_free()
			c.nodes.erase(key)
		return
	if not e.is_empty() and e[1] == list:
		return
	var l: int = STAGES[k][0]
	var mesh: Mesh = TreeModels.raw_lods(TreeModels.TREES[s])[l]
	var part := mesh.get_aabb().grow(0.4)          # Wind
	var box := AABB()
	var xs: Array = []
	for i in list:
		var t: Transform3D = xf[i]
		var b := t * part
		box = b if xs.is_empty() else box.merge(b)
		xs.append(t)
	# Immer ein frisches MultiMesh: beim Umsetzen im alten hielte die Bewegungsunschärfe (TAA) den Platzwechsel der
	# Instanzen für eine Bewegung und verschmierte die Kronen ein Bild lang
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh
	RenderUtil.fill_multimesh(mm, xs)
	var inst: MultiMeshInstance3D
	if e.is_empty():
		inst = MultiMeshInstance3D.new()
		inst.material_override = TreeModels.near_material(l)
		inst.gi_mode = GeometryInstance3D.GI_MODE_DISABLED        # Laub nicht in SDFGI rastern (verdunkelt die Umgebung)
		inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if STAGES[k][1] else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	else:
		inst = e[0]
	inst.multimesh = mm
	inst.custom_aabb = box
	if e.is_empty():
		add_child(inst)
	c.nodes[key] = [inst, list]
