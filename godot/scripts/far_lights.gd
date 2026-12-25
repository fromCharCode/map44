class_name FarLights
## Straßenlaternen in der Ferne: Die Modelle enden bei 560 m, dahinter war die Stadt nachts dunkel. Je Kachel ein Netz aus Punkten.
## Auch für andere Leuchten nutzbar (Brücken, Schiffe, Bahnhöfe): FarLights.build(Köpfe, Farben) einhängen.

static var _mat: ShaderMaterial


static func build(heads: PackedVector3Array, cols: PackedColorArray) -> MeshInstance3D:
	if _mat == null:
		_mat = ShaderMaterial.new()
		_mat.shader = load("res://shaders/far_lights.gdshader")
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = heads
	arr[Mesh.ARRAY_COLOR] = cols
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_POINTS, arr)
	mesh.surface_set_material(0, _mat)
	var inst := MeshInstance3D.new()
	inst.mesh = mesh
	inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	inst.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	return inst


static func release() -> void:
	_mat = null
