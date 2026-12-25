class_name CarContact
extends RefCounted
## Dunkle Zone auf der Straße unter jedem Fahrzeug (shaders/car_contact.gdshader). Sie ersetzt das Himmelslicht, das der Wagenboden
## abhält, und ist deshalb auch im Hausschatten, bei Wolken und nachts da. Ein Zeichenaufruf mit zwölf Dreiecken je Wagen.
## Der Knoten ist ein MultiMesh mit einem Platz: Schadensmodell und Umlackieren gehen alle MeshInstance3D eines Wagens durch, ihn nicht.

const ROWS := 32
## Maße je Modell: halbe Breite, vorderes und hinteres Ende, Höhe des Wagenbodens; Vorder- und Hinterachse, halbe Spur, halbe Reifenbreite
const TABLE := {
	"kompakt_modern": [0.86, -2.175, 2.115, 0.20, -1.315, 1.315, 0.770, 0.108],
	"kleinwagen_modern": [0.84, -2.095, 1.955, 0.20, -1.275, 1.275, 0.750, 0.098],
	"suv_kompakt": [0.89, -2.250, 2.250, 0.24, -1.340, 1.340, 0.795, 0.118],
	"kombi_nord": [0.91, -2.370, 2.570, 0.20, -1.470, 1.470, 0.815, 0.118],
	"limousine_ober": [0.91, -2.340, 2.610, 0.19, -1.480, 1.480, 0.810, 0.118],
	"suv_gross": [0.94, -2.390, 2.560, 0.25, -1.490, 1.490, 0.840, 0.135],
	"elektro_limo": [0.89, -2.280, 2.440, 0.18, -1.440, 1.440, 0.800, 0.118],
	"transporter_modern": [0.93, -2.550, 2.590, 0.27, -1.600, 1.600, 0.830, 0.108],
	"taxi_limousine": [0.91, -2.340, 2.610, 0.19, -1.480, 1.480, 0.810, 0.118]}
const NODE := "Contact"

static var _rows := {}                       # Name -> Zeile; die ersten wie CarStages.ORDER, damit dessen Zusatzwerte passen
static var _foot := PackedVector4Array()
static var _axle := PackedVector4Array()


static func _setup() -> void:
	if not _rows.is_empty():
		return
	_foot.resize(ROWS)
	_axle.resize(ROWS)
	for f: String in CarStages.ORDER:
		_add(f, TABLE[f])


static func _add(key: String, v: Array) -> int:
	if _rows.has(key):
		return _rows[key]
	if _rows.size() >= ROWS:
		push_warning("CarContact: keine freie Zeile für %s" % key)
		return -1
	var r := _rows.size()
	_rows[key] = r
	_foot[r] = Vector4(v[0], v[1], v[2], v[3])
	_axle[r] = Vector4(v[4], v[5], v[6], v[7])
	for k in CarStages.cache:
		if String(k).begins_with("mat_contact"):
			_fill(CarStages.cache[k])
	return r


static func _fill(m: ShaderMaterial) -> void:
	m.set_shader_parameter("foot", _foot)
	m.set_shader_parameter("axle", _axle)


## Kasten für alle Modelle, der Shader setzt die Maße
static func mesh() -> Mesh:
	if not CarStages.cache.has("contact"):
		var b := BoxMesh.new()
		b.size = Vector3(2.0, 2.0, 2.0)
		b.custom_aabb = AABB(Vector3(-2.0, -0.4, -7.0), Vector3(4.0, 0.6, 14.0))
		CarStages.cache["contact"] = b
	return CarStages.cache["contact"]


## user trennt Benutzer mit verschiedenen Reichweiten: „near“ hängt am vollen Modell, „parked“ an der Mittelstufe der Parker
static func material(user := "near") -> ShaderMaterial:
	_setup()
	var key := "mat_contact_" + user
	if not CarStages.cache.has(key):
		var m := ShaderMaterial.new()
		m.resource_name = "CarContact"
		m.shader = load("res://shaders/car_contact.gdshader")
		m.render_priority = -8                 # vor den Scheiben, sonst dunkelte er auch deren Spiegelung ab
		CarStages.cache[key] = m
		_fill(m)
	return CarStages.cache[key]


## Anteil der Sonne am Licht auf offener Straße, aus CarSky._light()
static func set_light(to_sun: Vector3, sun: Vector3, shade: Vector3) -> void:
	var direct := sun.dot(Vector3(0.2126, 0.7152, 0.0722)) * maxf(to_sun.y, 0.0)
	var sky := shade.dot(Vector3(0.2126, 0.7152, 0.0722)) * 2.2      # die Fahrbahn sieht rund doppelt so viel Himmel wie eine Hauswand
	for k in CarStages.cache:
		if String(k).begins_with("mat_contact"):
			(CarStages.cache[k] as ShaderMaterial).set_shader_parameter("sun_share", direct / maxf(direct + sky, 1e-4))


## An ein volles Modell hängen. Unbekannte Modelle (Busse, Lkw, Altbestand) werden aus Karosserie und Rädern vermessen, der
## Nachläufer eines Gelenkbusses („Rear“) getrennt, weil er in der Kurve abknickt.
static func attach(root: Node3D, file: String) -> void:
	_setup()
	var key := file.get_file().get_basename()
	if TABLE.has(key):
		_put(root, _rows[key])
		return
	var rear := root.find_child("Rear", true, false) as Node3D
	for part: Node3D in [root, rear]:
		if part == null:
			continue
		var k := key if part == root else key + "/Rear"
		if not _rows.has(k):
			var v := _measure(part, rear if part == root else null)
			if v.is_empty() or _add(k, v) < 0:
				continue
		_put(part, _rows[k])


static func _put(at: Node3D, row: int) -> void:
	var c := CarStages.cache
	var key := "contact_%d" % row
	if not c.has(key):
		var mm := CarStages.new_multimesh(mesh())
		mm.instance_count = 1
		mm.set_instance_transform(0, Transform3D.IDENTITY)
		mm.set_instance_color(0, Color.WHITE)
		mm.set_instance_custom_data(0, Color(0.0, 0.0, float(row), 0.0))
		c[key] = mm
	var inst := MultiMeshInstance3D.new()
	inst.name = NODE
	inst.multimesh = c[key]
	inst.material_override = material()
	inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	inst.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	at.add_child(inst)


static func remove(root: Node) -> void:
	for n in root.find_children(NODE, "MultiMeshInstance3D", true, false):
		n.get_parent().remove_child(n)
		n.free()


## Maße wie in TABLE, in den Koordinaten von part. Leer, wenn das Modell keine Räder oder keine Karosserie hat
static func _measure(part: Node3D, skip: Node) -> Array:
	var box := AABB()
	var none := true
	var at: Array[Vector3] = []
	var r := 0.0
	var stack: Array = [[part, Transform3D.IDENTITY]]
	while not stack.is_empty():
		var it: Array = stack.pop_back()
		var n: Node = it[0]
		if n == skip and n != null:
			continue
		var xf: Transform3D = it[1]
		if n is Node3D and n != part:
			xf = xf * (n as Node3D).transform
		if String(n.name).begins_with("Wheel_"):
			at.append(xf.origin)
			r = maxf(r, xf.origin.y)
			continue
		if n is MeshInstance3D and String(n.name).contains("Body"):
			var a := xf * (n as MeshInstance3D).mesh.get_aabb()
			box = a if none else box.merge(a)
			none = false
		for c in n.get_children():
			stack.append([c, xf])
	if none or at.is_empty():
		return []
	var z0 := INF
	var z1 := -INF
	var track := 0.0
	for p in at:
		z0 = minf(z0, p.z)
		z1 = maxf(z1, p.z)
		track = maxf(track, absf(p.x))
	var tire := 0.11 if box.size.z < 5.6 else 0.15
	var half := minf(maxf(-box.position.x, box.end.x), track + tire + 0.03)     # ohne die Außenspiegel
	return [half, box.position.z, box.end.z, clampf(box.position.y + 0.04, 0.18, 0.40), z0, z1, track, tire]
