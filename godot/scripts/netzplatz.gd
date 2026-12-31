class_name Netzplatz
extends Mesh
## Platzhalter für ein Netz, das erst in Kameranähe geladen wird (geruest.gd). Er kennt Werkstoffe und Hülle, mehr lesen die Module beim
## Einbau nicht. Auf der Grafikkarte teilen sich alle mit gleicher Flächenzahl ein winziges Netz, sonst meldet der Renderer beim Setzen der
## Werkstoffe Fehler.

@export var datei := ""                          # Modelldatei
@export var kennung := ""                        # Schlüssel in der Teiledatei
@export var stoffe: Array[Material] = []
@export var huelle := AABB()

static var _winzig := {}                         # Flächenzahl -> ArrayMesh
static var _sperre := Mutex.new()


func _get_rid() -> RID:
	_sperre.lock()
	var n := stoffe.size()
	if not _winzig.has(n):
		var m := ArrayMesh.new()
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = PackedVector3Array([Vector3.ZERO, Vector3.ZERO, Vector3.ZERO])
		for i in n:
			m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		_winzig[n] = m
	var r: RID = (_winzig[n] as ArrayMesh).get_rid()
	_sperre.unlock()
	return r


func _get_surface_count() -> int:
	return stoffe.size()


func _surface_get_material(i: int) -> Material:
	return stoffe[i]


func _surface_set_material(i: int, m: Material) -> void:
	stoffe[i] = m


func _get_aabb() -> AABB:
	return huelle


func _surface_get_array_len(_i: int) -> int:
	return 0


func _surface_get_array_index_len(_i: int) -> int:
	return 0


func _surface_get_arrays(_i: int) -> Array:
	return []


func _surface_get_blend_shape_arrays(_i: int) -> Array[Array]:
	return []


func _surface_get_lods(_i: int) -> Dictionary:
	return {}


func _surface_get_format(_i: int) -> int:
	return 0


func _surface_get_primitive_type(_i: int) -> int:
	return Mesh.PRIMITIVE_TRIANGLES


func _get_blend_shape_count() -> int:
	return 0


func _get_blend_shape_name(_i: int) -> StringName:
	return &""


func _set_blend_shape_name(_i: int, _n: StringName) -> void:
	pass
