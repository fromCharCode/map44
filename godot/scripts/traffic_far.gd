class_name TrafficFar
extends Node3D
## Darstellung der Fahrzeuge ab etwa 80 m: je Modell drei MultiMeshes für nah, mittel und fern mit demselben Netz wie das
## Fernmodell der AICar-Fahrzeuge, nur stärker ausgedünnt. Die Puffer füllt TrafficFlow im Hintergrund, hier werden sie
## nur übergeben. Ein Fahrzeug behält seinen Platz im Puffer, solange es zu sehen ist, sonst zögen TAA und Bewegungsvektoren
## Schlieren. Gezeichnet werden nur die Plätze bis zum letzten belegten, deshalb bleiben die Puffer vorn dicht gefüllt.
## Leuchten: Zustand steht in INSTANCE_CUSTOM.y (Bitmuster), weil Instanz-Uniforms im MultiMesh für alle zugleich gelten.

const WERKSTOFF_VORRAT := preload("res://scripts/werkstoff_vorrat.gd")
const RINGS := [115.0, 260.0]                # Grenzen nah/mittel/fern
const HYST := 12.0
const STRIDE := 20
const GROW := 32
const BIT_BRAKE := 1
const BIT_LEFT := 2
const BIT_RIGHT := 4
const BIT_LIGHT := 8

var meshes: Array = []                       # Modell * 3 + Ring -> ArrayMesh
var mms: Array[MultiMesh] = []
var insts: Array[MultiMeshInstance3D] = []
var bufs: Array[PackedFloat32Array] = []
var dirty := PackedByteArray()
var who: Array[PackedInt32Array] = []        # je MultiMesh: Platz -> Fahrzeug, -1 = frei
var used := PackedInt32Array()               # so viele Plätze werden gezeichnet, der letzte davon ist immer belegt
var holes := PackedInt32Array()              # freie Plätze davor
# je Fahrzeugplatz des Verkehrsflusses
var at_set := PackedInt32Array()             # MultiMesh, -1 = nicht gezeichnet
var at_idx := PackedInt32Array()
var org := PackedFloat32Array()              # Modell -> Weg von der Vorderachse (TrafficFlow.axles) zurück zum Ursprung
var tr_of := PackedInt32Array()              # Modell -> erstes MultiMesh seines Aufliegers, -1 = keiner
var tr_set := PackedInt32Array()             # Auflieger je Fahrzeugplatz, wie at_set und at_idx
var tr_idx := PackedInt32Array()
var cabs := 0                                # ab diesem MultiMesh folgen die Auflieger
var dots := PackedFloat32Array()             # x, z aller Fahrzeuge für die Minikarte
var _dots_new := PackedFloat32Array()
var view_r := 1100.0
var tri := []


static var _lamp: ShaderMaterial


## Leuchtenshader für MultiMesh: gleicher Code wie car_lights.gdshader, die Instanz-Uniforms kommen aus INSTANCE_CUSTOM
static func lamp_material() -> ShaderMaterial:
	if _lamp != null:
		return _lamp
	var src := CarModel.lamp_material()
	var code := src.shader.code
	var re := RegEx.new()
	re.compile("instance uniform float (\\w+)\\s*:\\s*instance_index\\(\\d+\\)\\s*=\\s*([-0-9.]+);")
	var names := []
	for m in re.search_all(code):
		names.append([m.get_string(1), m.get_string(2)])
	code = re.sub(code, "varying flat float $1;", true)
	var set_ := "\n\tint tf_state = int(INSTANCE_CUSTOM.y + 0.5);\n"
	for n in names:
		var v: String = n[1]
		match n[0]:
			"brake_on": v = "float(tf_state & 1)"
			"ind_l": v = "float((tf_state >> 1) & 1)"
			"ind_r": v = "float((tf_state >> 2) & 1)"
			"lights_on": v = "float((tf_state >> 3) & 1)"
			"run_on": v = "1.0"
		set_ += "\t%s = %s;\n" % [n[0], v]
	code = code.replace("void vertex() {", "void vertex() {" + set_)
	var sh: Shader = WERKSTOFF_VORRAT.eigener(code)
	_lamp = ShaderMaterial.new()
	_lamp.shader = sh
	for p in src.shader.get_shader_uniform_list():
		var v = src.get_shader_parameter(p["name"])
		if v != null:
			_lamp.set_shader_parameter(p["name"], v)
	return _lamp


func setup(models: Array) -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	var trailers := []
	cabs = models.size() * 3
	for m in models:
		var file: String = m[0]
		var root := CarModel.szene(file).instantiate()
		var far := root.find_child("Far", true, false) as MeshInstance3D
		var src: Mesh = far.mesh if far != null else null
		var hook := root.find_child("Far_Rear", true, false) as MeshInstance3D
		tr_of.append(-1 if hook == null else cabs + trailers.size() * 3)
		if hook != null:
			trailers.append(hook.mesh)
		root.free()
		org.append(float(m[7]["o"]) if m.size() > 7 else float(m[1]) * 0.31)
		_add_rings(src, int(m[5]))
	for me in trailers:
		_add_rings(me, -1)


func _add_rings(src: Mesh, service: int) -> void:
	for ring in 3:
		var me := _ring_mesh(src, ring, service) if src != null else ArrayMesh.new()
		meshes.append(me)
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.use_custom_data = true
		mm.mesh = me
		mm.custom_aabb = AABB(Vector3(-1500, -200, -1500), Vector3(3000, 600, 3000))
		mm.visible_instance_count = 0
		mms.append(mm)
		bufs.append(PackedFloat32Array())
		who.append(PackedInt32Array())
		used.append(0)
		holes.append(0)
		dirty.append(0)
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.gi_mode = GeometryInstance3D.GI_MODE_DYNAMIC
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if ring == 0 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.visible = false
		add_child(mi)
		insts.append(mi)


## Netz eines Rings: die beim Import erzeugten Vereinfachungsstufen als eigene Netze. Godots automatische Stufe hülfe
## hier nicht, sie richtet sich nach dem Hüllquader des ganzen MultiMesh, und in dem steht die Kamera.
func _ring_mesh(src: Mesh, ring: int, service: int) -> ArrayMesh:
	var out := ArrayMesh.new()
	var n_tri := 0
	for i in src.get_surface_count():
		var arr := src.surface_get_arrays(i)
		var sd := RenderingServer.mesh_get_surface(src.get_rid(), i)
		var lods: Array = sd.get("lods", [])
		var full: PackedInt32Array = arr[Mesh.ARRAY_INDEX]
		var want := full.size()
		if ring > 0 and not lods.is_empty():
			var frac := 0.22 if ring == 1 else 0.05
			var best := full
			for ld in lods:
				var ix := _indices(ld["index_data"], int(sd["vertex_count"]))
				# die feinste Stufe, die höchstens den gewünschten Anteil hat, sonst die gröbste vorhandene
				if ix.size() < best.size() and (best.size() > want * frac):
					best = ix
			arr[Mesh.ARRAY_INDEX] = best
		n_tri += (arr[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		var mat := src.surface_get_material(i)
		var nm := String(mat.resource_name) if mat != null else ""
		match nm:
			"CarPaint":
				var p := CarModel.paint_material(Color.WHITE, 0.55, CarModel.has_baked_ao(src, i))
				p.set_shader_parameter("instance_paint", 1.0)
				if service > ServiceCar.Service.TAXI:
					p.set_shader_parameter("flake", 0.63 if service == ServiceCar.Service.POLICE else 0.0)
					p.set_shader_parameter("livery", service)
					p.set_shader_parameter("livery_text", load("res://assets/textures/cars/livery.png"))
				out.surface_set_material(i, p)
			"CarDetail":
				out.surface_set_material(i, CarModel.detail_material())
			"Glass":
				out.surface_set_material(i, CarModel.glass_material())
			"LampEmit":
				out.surface_set_material(i, lamp_material())
			_:
				out.surface_set_material(i, mat)
	if service > ServiceCar.Service.TAXI and ring < 2:
		_add_bar(out, src, service)
	tri.append(n_tri)
	return out


## Blaulichtbalken der Einsatzfahrzeuge, an derselben Stelle wie bei ServiceCar._livery
func _add_bar(out: ArrayMesh, src: Mesh, service: int) -> void:
	var z := -src.get_aabb().size.z * (0.08 if service == ServiceCar.Service.POLICE else 0.24)
	var top := 0.0
	for i in src.get_surface_count():
		for v in src.surface_get_arrays(i)[Mesh.ARRAY_VERTEX] as PackedVector3Array:
			if absf(v.x) < 0.35 and absf(v.z - z) < 0.45:
				top = maxf(top, v.y)
	var bar := ServiceCar._bar_mesh()
	for i in bar.get_surface_count():
		var arr := bar.surface_get_arrays(i)
		var vs: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
		for k in vs.size():
			vs[k] += Vector3(0.0, top, z)
		arr[Mesh.ARRAY_VERTEX] = vs
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		out.surface_set_material(out.get_surface_count() - 1, bar.surface_get_material(0) if i == 0 else ServiceCar._beacon_mat(false))


static func _indices(b: PackedByteArray, verts: int) -> PackedInt32Array:
	if verts > 65536:
		return b.to_int32_array()
	var r := PackedInt32Array()
	r.resize(b.size() / 2)
	for i in r.size():
		r[i] = b.decode_u16(i * 2)
	return r


func fit(n: int) -> void:
	var o := at_set.size()
	if n <= o:
		return
	at_set.resize(n)
	at_idx.resize(n)
	tr_set.resize(n)
	tr_idx.resize(n)
	for i in range(o, n):
		at_set[i] = -1
		tr_set[i] = -1


## Fahrzeug nicht mehr zeichnen (entfernt oder jetzt als AICar in der Szene)
func hide_slot(i: int) -> void:
	if i >= at_set.size():
		return
	var k := at_set[i]
	if k < 0:
		return
	at_set[i] = -1
	_drop(k, at_idx[i])
	if tr_set[i] >= 0:
		_drop(tr_set[i], tr_idx[i])
		tr_set[i] = -1


func _drop(k: int, n: int) -> void:
	var b := bufs[k]
	var o := n * STRIDE
	for q in 12:
		b[o + q] = 0.0
	b[o + 7] = -900.0                         # Größe null und weit unter der Karte
	who[k][n] = -1
	holes[k] += 1
	while used[k] > 0 and who[k][used[k] - 1] < 0:
		used[k] -= 1
		holes[k] -= 1
	dirty[k] = 1


## Lage aller Fahrzeuge eintragen. Läuft im Hintergrund, direkt nach dem Rechenschritt.
func fill(f: TrafficFlow, cam: Vector3, fwd: Vector2, lights: bool) -> void:
	fit(f.mode.size())
	_dots_new = PackedFloat32Array()
	for i in f.hi:
		if f.mode[i] != TrafficFlow.FLOW:
			if at_set[i] >= 0:
				hide_slot(i)
			if f.mode[i] == TrafficFlow.GUIDED:
				var g := f.net.at(f.lane[i], f.s[i])
				_dots_new.append(g.x)
				_dots_new.append(g.z)
			continue
		var ax := f.axles(i)
		var a: Vector3 = ax[0]
		var r: Vector3 = ax[1]
		_dots_new.append(a.x)
		_dots_new.append(a.z)
		var dx := a.x - cam.x
		var dz := a.z - cam.z
		var d := sqrt(dx * dx + dz * dz)
		if d > view_r or (d > 70.0 and dx * fwd.x + dz * fwd.y < -0.25 * d):
			hide_slot(i)
			continue
		var k := at_set[i]
		var ring := 0 if d < RINGS[0] else (1 if d < RINGS[1] else 2)
		if k >= 0:
			var old := k % 3
			if ring != old and absf(d - float(RINGS[mini(ring, old)])) < HYST:
				ring = old
		var want := f.model[i] * 3 + ring
		if k != want:
			hide_slot(i)
			k = want
			at_set[i] = k
			at_idx[i] = _take(i, k, f.color[i])
			if tr_of[f.model[i]] >= 0:
				tr_set[i] = tr_of[f.model[i]] + ring
				tr_idx[i] = _take(i, tr_set[i], f.color[i])
		var z := a - r
		var l := z.length()
		if l < 0.1:
			continue
		z /= -l                                # +Z zeigt nach hinten
		var x := Vector3(z.z, 0.0, -z.x).normalized()
		var y := z.cross(x)
		var p := a + z * org[f.model[i]]
		var b := bufs[k]
		var o := at_idx[i] * STRIDE
		b[o] = x.x
		b[o + 1] = y.x
		b[o + 2] = z.x
		b[o + 3] = p.x
		b[o + 4] = x.y
		b[o + 5] = y.y
		b[o + 6] = z.y
		b[o + 7] = p.y
		b[o + 8] = x.z
		b[o + 9] = y.z
		b[o + 10] = z.z
		b[o + 11] = p.z
		var st := (BIT_BRAKE if f.brk[i] == 1 else 0) | (BIT_LIGHT if lights else 0)
		if f.ind[i] == 2:
			st |= BIT_LEFT | BIT_RIGHT                # Warnblinker
		elif f.ind[i] < 0:
			st |= BIT_LEFT
		elif f.ind[i] > 0:
			st |= BIT_RIGHT
		b[o + 17] = float(st)
		dirty[k] = 1
		if tr_set[i] >= 0:
			var art: Dictionary = f.models[f.model[i]][7]
			_put_trailer(tr_set[i], tr_idx[i], p + z * float(art["j"]), f.tail(i, float(art["t"])), st)
	_close_up(f, cam, fwd)


## Auflieger: Ursprung im Drehpunkt hinge, zeigt mit +Z zur eigenen Achse axle
func _put_trailer(k: int, n: int, hinge: Vector3, axle: Vector3, st: int) -> void:
	var z := axle - hinge
	if z.length_squared() < 0.01:
		return
	z = z.normalized()
	var x := Vector3(z.z, 0.0, -z.x).normalized()
	var y := z.cross(x)
	var b := bufs[k]
	var o := n * STRIDE
	for r in 3:
		b[o + r * 4] = x[r]
		b[o + r * 4 + 1] = y[r]
		b[o + r * 4 + 2] = z[r]
		b[o + r * 4 + 3] = hinge[r]
	b[o + 17] = float(st)
	dirty[k] = 1


## Ist mehr als ein Viertel der gezeichneten Plätze leer, rückt das letzte Fahrzeug auf den vordersten freien. Nur wenn es außerhalb
## des Blickfelds ist: Der Renderer hielte den Sprung sonst für eine Bewegung und zöge es quer durchs Bild.
func _close_up(f: TrafficFlow, cam: Vector3, fwd: Vector2) -> void:
	for k in used.size():
		var guard := 0
		while holes[k] * 4 > used[k] and guard < 8:
			guard += 1
			var n := used[k] - 1
			var b := bufs[k]
			var o := n * STRIDE
			var dx := b[o + 3] - cam.x
			var dz := b[o + 11] - cam.z
			if dx * fwd.x + dz * fwd.y > f.cam_cos * sqrt(dx * dx + dz * dz) - 10.0:
				break
			var i := who[k][n]
			var to := who[k].find(-1)
			for q in STRIDE:
				b[to * STRIDE + q] = b[o + q]
			for q in 12:
				b[o + q] = 0.0
			b[o + 7] = -900.0
			who[k][to] = i
			who[k][n] = -1
			if k < cabs:
				at_idx[i] = to
			else:
				tr_idx[i] = to
			used[k] = n                       # der Platz davor kann ebenfalls frei sein
			holes[k] -= 1
			while used[k] > 0 and who[k][used[k] - 1] < 0:
				used[k] -= 1
				holes[k] -= 1
			dirty[k] = 1


## Platz im Puffer k belegen, Rückgabe seine Nummer
func _take(i: int, k: int, c: Color) -> int:
	var n := used[k]
	if holes[k] > 0:
		n = who[k].find(-1)
		holes[k] -= 1
	else:
		if n >= who[k].size():
			bufs[k].resize((n + GROW) * STRIDE)
			who[k].resize(n + GROW)
			for q in range(n, n + GROW):
				who[k][q] = -1
		used[k] = n + 1
	who[k][n] = i
	var o := n * STRIDE
	var b := bufs[k]
	b[o + 12] = c.r
	b[o + 13] = c.g
	b[o + 14] = c.b
	b[o + 15] = 1.0
	b[o + 16] = seed_of(i)
	b[o + 18] = 0.0
	b[o + 19] = 0.0
	return n


static func seed_of(i: int) -> float:
	return fposmod(float(i) * 0.61803, 1.0)


## Puffer an den Renderer geben (Hauptthread)
func push() -> void:
	dots = _dots_new
	for k in mms.size():
		if dirty[k] == 0:
			continue
		dirty[k] = 0
		var n := bufs[k].size() / STRIDE
		if mms[k].instance_count != n:
			mms[k].instance_count = n
		if n > 0:
			mms[k].buffer = bufs[k]
		mms[k].visible_instance_count = used[k]
		insts[k].visible = used[k] > 0
