extends Node3D
## Nahstufe der Laternen einer Kachel. Das Grundmodell steht in MultiMeshes zu 125 m, dort wählt Godot die Netzstufe für
## die ganze Zelle. Ein rundes Modell wäre deshalb für alle Laternen der Zelle voll gezeichnet worden. Hier bekommen nur die
## Laternen rund um die Kamera eine Nahhülle über das Grundmodell, dazu wirft das Grundmodell dort einen Schatten.
## Die Hülle umschließt das Grundmodell überall, beim Überblenden entsteht also keine Lücke.

const HULL := 40.0                       # Nahhülle: Mitte der Überblendung
const FADE := 5.0
const SHADOW := 90.0                     # Schatten: Reichweite in der Vorgabe
const STEP := 2.0                        # neu auswählen, wenn sich die Kamera so weit bewegt hat
const CELL := 60.0

## Schattenweite für alle Kacheln, unabhängig von der Hülle. 0 schaltet den Laternenschatten ab, Änderungen gelten ab dem
## nächsten Bild: Dressing.LampNear.shadow_range = 0.0
static var shadow_range := SHADOW

var _shapes: Array = []                  # Kollisionsform je Laterne; ohne Meta „brk“ ist sie umgefahren
var _xfs: Array = []
var _hull: Array = []                    # Modellteile {mesh, xf}
var _base: Array = []
var _grid := {}
var _on := {}                            # Laterne -> [Knoten der Hülle, Knoten des Schattens]
var _free := [[], []]
var _last := Vector3(1e9, 0, 1e9)
var _used := -1.0                        # Schattenweite der letzten Auswahl


func setup(shapes: Array, xfs: Array, hull: Array, base: Array) -> void:
	_shapes = shapes
	_xfs = xfs
	_hull = hull
	_base = base
	for i in xfs.size():
		var o := (xfs[i] as Transform3D).origin
		var k := Vector2i(floori(o.x / CELL), floori(o.z / CELL))
		if not _grid.has(k):
			_grid[k] = PackedInt32Array()
		_grid[k].append(i)


func _process(_delta: float) -> void:
	# Umgefahrene Laternen sofort räumen, sonst bliebe die Hülle ein Bild lang ohne Mast stehen
	for i in _on.keys():
		if not standing(i):
			_drop(i)
	var cam := get_viewport().get_camera_3d()
	if cam != null and (_used != shadow_range or cam.global_position.distance_squared_to(_last) > STEP * STEP):
		_last = cam.global_position
		select(_last)


func standing(i: int) -> bool:
	return is_instance_valid(_shapes[i]) and (_shapes[i] as Node).has_meta("brk")


func select(at: Vector3) -> void:
	_used = shadow_range
	var near := HULL + FADE + STEP * 2.0         # Vorlauf: Die Hülle steht bereit, bevor sie sichtbar wird
	var far := maxf(near, shadow_range)
	var want := {}                               # Laterne -> [Hülle, Schatten]
	var a := Vector2i(floori((at.x - far) / CELL), floori((at.z - far) / CELL))
	var b := Vector2i(floori((at.x + far) / CELL), floori((at.z + far) / CELL))
	for cz in range(a.y, b.y + 1):
		for cx in range(a.x, b.x + 1):
			for i in _grid.get(Vector2i(cx, cz), PackedInt32Array()):
				var d := (_xfs[i] as Transform3D).origin.distance_to(at)
				if d < far and standing(i):
					want[i] = [d < near, d < shadow_range]
	for i in _on.keys():
		if not want.has(i):
			_drop(i)
	for i in want:
		if not _on.has(i):
			_on[i] = [[], []]
		var e: Array = _on[i]
		for kind in 2:
			if want[i][kind] and (e[kind] as Array).is_empty():
				e[kind] = _take(kind, _hull if kind == 0 else _base, _xfs[i])
			elif not want[i][kind] and not (e[kind] as Array).is_empty():
				_give(kind, e[kind])
				e[kind] = []


func _drop(i: int) -> void:
	var e: Array = _on[i]
	_give(0, e[0])
	_give(1, e[1])
	_on.erase(i)


func _give(kind: int, set_: Array) -> void:
	if set_.is_empty():
		return
	for n in set_:
		(n as Node3D).visible = false
	(_free[kind] as Array).append(set_)


func _take(kind: int, parts: Array, xf: Transform3D) -> Array:
	var set_: Array = []
	if not (_free[kind] as Array).is_empty():
		set_ = (_free[kind] as Array).pop_back()
	else:
		for part in parts:
			var mi := MeshInstance3D.new()
			mi.mesh = part["mesh"]
			mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			if kind == 0:
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				mi.lod_bias = 20.0           # eine vereinfachte Hülle läge stellenweise unter dem Grundmodell
				mi.visibility_range_end = HULL
				mi.visibility_range_end_margin = FADE
				mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
			else:
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			add_child(mi)
			set_.append(mi)
	for j in set_.size():
		(set_[j] as Node3D).transform = xf * (parts[j]["xf"] as Transform3D)
		(set_[j] as Node3D).visible = true
	return set_
