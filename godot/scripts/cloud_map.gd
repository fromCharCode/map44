class_name CloudMap
extends RefCounted
## Wolkenkarte: Die volumetrischen Wolken werden nicht mehr in jedem Bild für den ganzen Himmel gerechnet, sondern Kachel
## für Kachel in eine Karte der oberen Himmelshälfte (shaders/cloud_map.glsl). Drei Ebenen: Zwei fertige Stände blendet
## shaders/sky.gdshader weich ineinander und führt sie mit dem Wind mit, in der dritten entsteht der nächste.
## Alle Kacheln eines Stands rechnen mit denselben Werten (Sonne, Wetter, Wolkenzeit), deshalb gibt es keine Nähte.

const SIZE: Array[int] = [1024, 1536, 2048, 2048]      # Kantenlänge je Grafikstufe; 2048 entspricht etwa einem halben Bildpunkt bei 1080p
const STEPS: Array[int] = [26, 36, 48, 64]             # Grobschritte durch die Wolkenschicht
const TILE := Vector2i(256, 128)
const WIND := Vector2(0.0062, 0.0027)       # km je Wolkensekunde, wie in cloud_map.glsl
const HURRY := 16                           # höchstens so viele Kacheln je Bild, wenn die Zeit gerafft läuft

var tex := Texture2DArrayRD.new()
var ready := false
var _rd: RenderingDevice
var _shader: RID
var _pipe: RID
var _sampler: RID
var _params: RID
var _img: RID
var _set: RID
var _noise: Array = []
var _size := 0
var _steps := 48
var _want := 2
var _a := 0                 # Ebene des älteren, des neueren und des entstehenden Stands
var _b := 1
var _c := 2
var _solo := true           # nach einem Sprung ist nur der neuere Stand gültig
var _time: Array[float] = [0.0, 0.0, 0.0]                # Wolkenzeit je Ebene
var _next := 0              # nächste Kachel
var _state := PackedFloat32Array()          # Werte des entstehenden Stands
var _work_time := 0.0
var _started := 0.0
var _cycle := 4.0           # Dauer eines Durchgangs in Wolkensekunden
var _last_ct := 0.0
var _count := 0
var clear_at := 1.0          # Durchlass der Wolken an der zuletzt abgefragten Stelle (0 = ganz verdeckt)
var _probe: RID
var _probe_wait := 0


static func register_globals() -> void:
	RenderingServer.global_shader_parameter_add("cloud_state", RenderingServer.GLOBAL_VAR_TYPE_VEC4, Vector4.ZERO)
	RenderingServer.global_shader_parameter_add("cloud_drift", RenderingServer.GLOBAL_VAR_TYPE_VEC4, Vector4.ZERO)


func setup(noise: Texture2D, shape: Texture3D, detail: Texture3D) -> void:
	_rd = RenderingServer.get_rendering_device()
	if _rd == null:
		return                                  # ohne Bildausgabe (Server, Prüfläufe) gibt es nichts zu rechnen
	_noise = [noise, shape, detail]
	RenderingServer.call_on_render_thread(_init_rd)


func set_quality(q: int) -> void:
	_want = clampi(q, 0, SIZE.size() - 1)
	_steps = STEPS[_want]


func _init_rd() -> void:
	var f: RDShaderFile = load("res://shaders/cloud_map.glsl")
	var spirv := f.get_spirv() if f else null
	if spirv == null or spirv.compile_error_compute != "":
		push_error("Wolkenkarte: Shader nicht übersetzt: %s" % (spirv.compile_error_compute if spirv else "Datei fehlt"))
		return
	_shader = _rd.shader_create_from_spirv(spirv, "Wolkenkarte")
	_pipe = _rd.compute_pipeline_create(_shader)
	var st := RDSamplerState.new()
	st.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	st.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	st.repeat_u = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
	st.repeat_v = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
	st.repeat_w = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
	_sampler = _rd.sampler_create(st)
	_params = _rd.uniform_buffer_create(64)


func _make_map() -> void:
	## Karte in der Größe der Grafikstufe anlegen; der Himmel liest sie über tex
	_size = SIZE[_want]
	var old := _img
	var fmt := RDTextureFormat.new()
	fmt.width = _size
	fmt.height = _size
	fmt.array_layers = 3
	fmt.texture_type = RenderingDevice.TEXTURE_TYPE_2D_ARRAY
	fmt.format = RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT
	fmt.usage_bits = RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_STORAGE_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT
	_img = _rd.texture_create(fmt, RDTextureView.new())
	tex.texture_rd_rid = _img
	var us: Array[RDUniform] = []
	var u := RDUniform.new()
	u.uniform_type = RenderingDevice.UNIFORM_TYPE_IMAGE
	u.binding = 0
	u.add_id(_img)
	us.append(u)
	for i in 3:
		u = RDUniform.new()
		u.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
		u.binding = i + 1
		u.add_id(_sampler)
		u.add_id(RenderingServer.texture_get_rd_texture((_noise[i] as Texture).get_rid()))
		us.append(u)
	u = RDUniform.new()
	u.uniform_type = RenderingDevice.UNIFORM_TYPE_UNIFORM_BUFFER
	u.binding = 4
	u.add_id(_params)
	us.append(u)
	_set = _rd.uniform_set_create(us, _shader, 0)
	if old.is_valid():
		_rd.free_rid(old)                       # der alte Uniform-Satz hängt an der Textur und geht mit ihr


func update(ct: float, sun: Vector3, e0: float, moon: Vector3, turbidity: float, cover: float, dark: float) -> bool:
	## Je Bild aufrufen. Liefert true, wenn der ganze Himmel auf einmal neu entstanden ist (Zeitsprung, neues Wetter)
	if _rd == null or not _shader.is_valid():
		return false
	var now := PackedFloat32Array([sun.x, sun.y, sun.z, e0, moon.x, moon.y, moon.z, turbidity, cover, dark, 1.0, 1.0])
	var jump: bool = not ready or _size != SIZE[_want] or ct < _last_ct or ct - _last_ct > 60.0
	var hurry := 0.0
	if ready:
		# wie weit Sonne und Wetter dem entstehenden Stand davongelaufen sind: danach richtet sich das Tempo
		var turn := rad_to_deg(sun.angle_to(Vector3(_state[0], _state[1], _state[2])))
		var change := maxf(absf(cover - _state[8]), absf(dark - _state[9]))
		hurry = maxf(turn / 0.5, change / 0.02)
		jump = jump or turn > 12.0 or change > 0.35
	_last_ct = ct
	if jump:
		_begin(ct, now, ct)
		RenderingServer.call_on_render_thread(_render.bind(0, -1, _b, _pack()))
		_time[_b] = ct
		_solo = true
		ready = true
		_begin(ct, now, ct + _cycle * 2.0)
	else:
		var tiles := (_size / TILE.x) * (_size / TILE.y)
		var n := mini(clampi(ceili(hurry), 1, HURRY), tiles - _next)
		RenderingServer.call_on_render_thread(_render.bind(_next, n, _c, _pack() if _next == 0 else PackedByteArray()))
		_next += n
		if _next >= tiles:
			_time[_c] = _work_time
			var old := _a
			_a = _b
			_b = _c
			_c = old
			_solo = false
			_cycle = clampf(ct - _started, 0.2, 20.0)
			_begin(ct, now, ct + _cycle * 2.0)
	var k := 1.0 if _solo else smoothstep(0.0, 1.0, float(_next) / float((_size / TILE.x) * (_size / TILE.y)))
	# Gilt nur der neuere Stand, lesen die Shader ihn auch als älteren. In einer frisch angelegten Karte ist die Ebene _a noch leer, ihr
	# zufälliger Inhalt kann NaN sein und bleibt es auch mit Gewicht 0. Über das Himmelslicht wurde dadurch nach F2 die ganze Stadt schwarz,
	# bis der nächste Stand fertig war (2 bis 6 s)
	var alt := _b if _solo else _a
	var da: Vector2 = WIND * (ct - float(_time[alt]))
	var db: Vector2 = WIND * (ct - float(_time[_b]))
	RenderingServer.global_shader_parameter_set("cloud_state", Vector4(alt, _b, k, 1.0))
	RenderingServer.global_shader_parameter_set("cloud_drift", Vector4(da.x, da.y, db.x, db.y))
	return jump


## Wie frei steht ein Himmelskörper? Liest alle 40 Bilder 8 mal 8 Punkte (rund 0,7°) der fertigen Karte zurück, Ergebnis in clear_at
func probe(dir: Vector3, ct: float) -> void:
	_probe_wait -= 1
	if _probe_wait > 0 or _rd == null or not ready or not _img.is_valid() or dir.y < 0.012:
		return
	_probe_wait = 40
	const R := 6371.12      # RG + 0,12 km wie in sky.gdshader
	const TOP := 6372.65     # RG + 1,65 km
	var d := -R * dir.y + sqrt(R * R * dir.y * dir.y + TOP * TOP - R * R)
	var w: Vector2 = WIND * (ct - float(_time[_b]))
	var p := Vector3(dir.x * d + w.x, dir.y * d, dir.z * d + w.y)
	var s := absf(p.x) + absf(p.y) + absf(p.z)
	var uv := Vector2(p.x + p.z, p.x - p.z) / s * 0.5 + Vector2(0.5, 0.5)
	var at := Vector2i(uv * float(_size)).clamp(Vector2i(4, 4), Vector2i(_size - 5, _size - 5)) - Vector2i(4, 4)
	RenderingServer.call_on_render_thread(_read_probe.bind(at, _b))


func _read_probe(at: Vector2i, layer: int) -> void:
	if not _probe.is_valid():
		var fmt := RDTextureFormat.new()
		fmt.width = 8
		fmt.height = 8
		fmt.format = RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT
		fmt.usage_bits = RenderingDevice.TEXTURE_USAGE_CAN_COPY_TO_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT | RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
		_probe = _rd.texture_create(fmt, RDTextureView.new())
	if _rd.texture_copy(_img, _probe, Vector3(at.x, at.y, 0), Vector3.ZERO, Vector3(8, 8, 1), 0, 0, layer, 0) == OK:
		_rd.texture_get_data_async(_probe, 0, _probe_done)


func _probe_done(data: PackedByteArray) -> void:
	if data.size() < 512:
		return
	var sum := 0.0
	for i in 64:
		sum += data.decode_half(i * 8 + 6)
	clear_at = clampf(sum / 64.0, 0.0, 1.0)


func _begin(ct: float, now: PackedFloat32Array, work_time: float) -> void:
	## Neuer Stand: Werte einfrieren. Am stärksten sichtbar ist er zwei Durchgänge später, dafür wird die Wolkenzeit
	## vorausberechnet; der Rest gleicht sich über den Windversatz aus.
	_next = 0
	_state = now
	_started = ct
	_work_time = work_time
	_count += 1


func _pack() -> PackedByteArray:
	var p := _state.duplicate()
	p.append_array(PackedFloat32Array([_work_time, float(_steps), float(SIZE[_want]), fmod(_count * 0.618034, 1.0)]))
	return p.to_byte_array()


func _render(first: int, count: int, layer: int, params: PackedByteArray) -> void:
	## Kacheln rechnen (count < 0: alle); läuft im Zeichenthread
	if not _shader.is_valid():
		return
	if _size != SIZE[_want]:
		_make_map()
	if not params.is_empty():
		_rd.buffer_update(_params, 0, params.size(), params)
	var cols := _size / TILE.x
	if count < 0:
		count = cols * (_size / TILE.y)
	var l := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(l, _pipe)
	_rd.compute_list_bind_uniform_set(l, _set, 0)
	for i in range(first, first + count):
		var push := PackedInt32Array([(i % cols) * TILE.x, (i / cols) * TILE.y, layer, 0]).to_byte_array()
		_rd.compute_list_set_push_constant(l, push, push.size())
		_rd.compute_list_dispatch(l, TILE.x / 8, TILE.y / 8, 1)
	_rd.compute_list_end()


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and _rd != null:
		tex.texture_rd_rid = RID()
		for r: RID in [_probe, _img, _params, _sampler, _shader]:      # Uniform-Satz und Pipeline hängen daran
			if r.is_valid():
				_rd.free_rid(r)
