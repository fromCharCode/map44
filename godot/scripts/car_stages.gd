class_name CarStages
extends RefCounted
## Einfache Stufen der Pkw für geparkte Autos und fernen Verkehr, je Stufe ein Netz und ein Material (siehe
## tools/cars/stages.py). Gezeichnet wird immer als MultiMesh mit Farbe und Zusatzwerten je Instanz:
##   Farbe          Lack (sRGB, wie ParkedCars.COLORS)
##   Zusatzwerte.x  Kennzahl 0..1 (Kennzeichen, Schmutz), gleich wie „car_seed“ des vollen Modells
##   Zusatzwerte.y  Leuchten als Bitmuster: 1 Bremse, 2 Blinker links, 4 rechts, 8 Fahrlicht, 16 Tagfahrlicht, 32 rückwärts
##   Zusatzwerte.z  row_of(Datei): Zeile des Modells, nötig bei Hülle und Schattenkörper
##   Zusatzwerte.w  aufgelöst 0..1, sonst 0. Damit blendet ein einzelnes Auto weich aus

const DIR := "res://assets/models/cars/stages/"
## Reihenfolge der Zeilen in Datentextur und Atlas, gleich wie MODELS in tools/cars/stages.py
const ORDER := ["kompakt_modern", "kleinwagen_modern", "suv_kompakt", "kombi_nord", "limousine_ober", "suv_gross", "elektro_limo",
	"transporter_modern", "taxi_limousine"]
const POINTS_W := 256
## Hülle und Schattenkörper stehen im Netz nur mit Nummern, der Shader setzt die Lage. Für die Sichtprüfung gilt dieser Rahmen
const BOX := AABB(Vector3(-1.3, -0.05, -2.95), Vector3(2.6, 2.15, 5.9))

static var cache := {}           # alles Geladene; ParkedCars._static_parts zeigt auf dasselbe Verzeichnis und leert es am Ende


## Einmal im Haupt-Thread laden, der Kachel-Thread liest danach nur noch
static func prewarm() -> void:
	if cache.has("hull"):
		return
	var root := (load(DIR + "stages.glb") as PackedScene).instantiate()
	var img := PackedFloat32Array()
	img.resize(POINTS_W * ORDER.size() * 2 * 4)
	for r in ORDER.size():
		cache["mid_" + ORDER[r]] = (root.find_child("Mid_" + ORDER[r], true, false) as MeshInstance3D).mesh
		for k in 2:
			var a := (root.find_child(("Hull_" if k == 0 else "Shade_") + ORDER[r], true, false) as MeshInstance3D).mesh.surface_get_arrays(0)
			var vs: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var uv: PackedVector2Array = a[Mesh.ARRAY_TEX_UV]
			for i in vs.size():
				var o := ((r * 2 + k) * POINTS_W + int(uv[i].x + 0.5)) * 4
				img[o] = vs[i].x
				img[o + 1] = vs[i].y
				img[o + 2] = vs[i].z
			if r == 0:
				var me := ArrayMesh.new()
				me.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
				me.custom_aabb = BOX
				cache["hull" if k == 0 else "shade"] = me
	root.free()
	cache["points"] = ImageTexture.create_from_image(Image.create_from_data(POINTS_W, ORDER.size() * 2, false, Image.FORMAT_RGBAF, img.to_byte_array()))


static func has(file: String) -> bool:
	return ORDER.has(file.get_basename())


static func row_of(file: String) -> int:
	return maxi(ORDER.find(file.get_basename()), 0)


## Mittelstufe, rund 4400 Dreiecke, ein eigenes Netz je Modell
static func mid_mesh(file: String) -> Mesh:
	prewarm()
	return cache["mid_" + ORDER[row_of(file)]]


## Fernstufe, 270 Dreiecke, ein Netz für alle Modelle
static func hull_mesh() -> Mesh:
	prewarm()
	return cache["hull"]


## Schattenkörper, 84 Dreiecke, ein Netz für alle Modelle
static func shade_mesh() -> Mesh:
	prewarm()
	return cache["shade"]


## Material einer Stufe („mid“, „hull“, „shade“). user trennt Benutzer mit verschiedenen Reichweiten (geparkt, Verkehr)
static func material(stage: String, user := "parked") -> ShaderMaterial:
	prewarm()
	var key := "mat_%s_%s" % [stage, user]
	if cache.has(key):
		return cache[key]
	var m := ShaderMaterial.new()
	m.resource_name = "CarStage"
	m.shader = load("res://shaders/" + {"mid": "car_mid", "hull": "car_far", "shade": "car_shade"}[stage] + ".gdshader")
	match stage:
		"mid":
			m.set_shader_parameter("plates", load("res://assets/textures/cars/plates.png"))
			CarSky.attach(m)
		"hull":
			m.set_shader_parameter("points", cache["points"])
			m.set_shader_parameter("colors", load(DIR + "stages_color.png"))
			m.set_shader_parameter("surface", load(DIR + "stages_surface.png"))
		"shade":
			m.set_shader_parameter("points", cache["points"])
	cache[key] = m
	return m


## Reichweiten setzen: bis mid die Mittelstufe, danach die Hülle bis far. Beide überblenden auf 6 m gegenläufig.
static func set_reach(mid: float, far: float, shade: float, user := "parked") -> void:
	material("mid", user).set_shader_parameter("reach", Vector4(-2.0, -1.0, mid - 3.0, mid + 3.0))
	material("hull", user).set_shader_parameter("reach", Vector4(mid - 3.0, mid + 3.0, far * 0.88, far))
	material("shade", user).set_shader_parameter("reach", Vector2(shade * 0.8, shade))


static func new_multimesh(mesh: Mesh) -> MultiMesh:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = mesh
	return mm


## MultiMesh mit wechselnder Belegung. Ein Auto behält seinen Platz, solange es gezeichnet wird, sonst zögen TAA und
## Bewegungsvektoren Schlieren. Änderungen sammelt der eigene Puffer, flush() übergibt ihn höchstens einmal je Bild.
class Pool extends RefCounted:
	const STRIDE := 20
	var inst := MultiMeshInstance3D.new()
	var mm: MultiMesh
	var buf := PackedFloat32Array()
	var count := 0
	var _free := PackedInt32Array()
	var _used := 0
	var _dirty := false

	func _init(mesh: Mesh, mat: Material, shadow: bool) -> void:
		mm = CarStages.new_multimesh(mesh)
		inst.multimesh = mm
		inst.material_override = mat
		inst.gi_mode = GeometryInstance3D.GI_MODE_DYNAMIC          # empfängt Licht der Umgebung, siehe CarModel.gi_receive
		inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		inst.visible = false

	func take(xf: Transform3D, col: Color, cu: Color) -> int:
		var i := _used
		if _free.is_empty():
			_used += 1
			if _used * STRIDE > buf.size():
				var n := buf.size() / STRIDE
				buf.resize((n + 16) * STRIDE)
				for k in range(n, n + 16):              # freie Plätze zählen im Hüllquader mit, deshalb hierher statt zum Ursprung
					buf[k * STRIDE + 3] = xf.origin.x
					buf[k * STRIDE + 7] = xf.origin.y
					buf[k * STRIDE + 11] = xf.origin.z
		else:
			i = _free[_free.size() - 1]
			_free.resize(_free.size() - 1)
		count += 1
		var b := xf.basis
		var o := i * STRIDE
		var v := [b.x.x, b.y.x, b.z.x, xf.origin.x, b.x.y, b.y.y, b.z.y, xf.origin.y, b.x.z, b.y.z, b.z.z, xf.origin.z,
			col.r, col.g, col.b, 1.0, cu.r, cu.g, cu.b, cu.a]
		for k in STRIDE:
			buf[o + k] = v[k]
		_dirty = true
		return i

	func drop(i: int) -> void:
		for k in 12:
			if k % 4 != 3:
				buf[i * STRIDE + k] = 0.0          # Größe null, der Ort bleibt: Der Hüllquader soll nicht zum Ursprung wachsen
		_free.append(i)
		count -= 1
		_dirty = true

	## Deckung 0..1 eines Autos
	func cover(i: int, w: float) -> void:
		buf[i * STRIDE + 19] = 1.0 - w
		_dirty = true

	func flush() -> void:
		if not _dirty:
			return
		_dirty = false
		inst.visible = count > 0
		if count == 0:
			_free.clear()
			_used = 0
			buf.clear()
			return
		var n := buf.size() / STRIDE
		if mm.instance_count != n:
			mm.instance_count = n
		mm.buffer = buf
