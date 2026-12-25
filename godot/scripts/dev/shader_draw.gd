extends Node
## Zeichnet jede Schadensfassung einmal mit der Grafikkarte (Entwickler): je Fassung ein Dreieck, dazu die Shader der Effekte.
## Läuft im Crash-Prüfstand vor den Fällen, wenn in dessen Datei "shaders": 1 steht (crash_studio.gd). Ohne Fälle endet er danach.
## variant_check.gd prüft kopflos, was der Übersetzer von Godot meldet. Ob Metal den fertigen Shader annimmt, zeigt erst das Zeichnen:
## Lehnt es ihn ab, stürzt Godot beim ersten Bild ab, und die Zeile „URTEIL“ fehlt. Jede Fassung wird deshalb vor ihrem ersten Bild
## genannt, die letzte Zeile vor einem Absturz ist die schuldige.
## Undurchsichtige Fassungen müssen außerdem im Bild zu sehen sein, das magentafarbene Rechteck dahinter darf nicht durchscheinen.

const EFFECTS := ["damage_smoke", "damage_fire", "damage_haze", "damage_spark", "damage_fluid"]
const SEE_THROUGH := ["car_glass", "tram_window"] + EFFECTS      # hier ist der Hintergrund mit Recht zu sehen
const BACK := Color(1.0, 0.0, 1.0)
const WAIT := 4                    # Bilder je Fassung: Godot übersetzt manche Varianten erst im zweiten


class Ear extends Logger:
	var list := PackedStringArray()

	func _log_error(_function: String, _file: String, _line: int, code: String, rationale: String, _editor_notify: bool, type: int, _traces: Array[ScriptBacktrace]) -> void:
		if type != ERROR_TYPE_WARNING:
			list.append(rationale if rationale != "" else code)


signal finished

var picture := ""                 # Übersicht aller Fassungen hierhin schreiben
var ear := Ear.new()
var cam: Camera3D
var items: Array[MeshInstance3D] = []
var at := -1
var frames := 0
var bad := 0
var t0 := 0


func _ready() -> void:
	OS.add_logger(ear)
	EnvManager.register_globals()
	t0 = Time.get_ticks_msec()
	var we := WorldEnvironment.new()
	we.environment = Environment.new()
	we.environment.background_mode = Environment.BG_COLOR
	we.environment.background_color = Color(0.5, 0.6, 0.7)
	we.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	we.environment.ambient_light_color = Color.WHITE
	add_child(we)
	# Sonne mit Schatten und eine Laterne: erst dann übersetzt Godot auch die Schatten- und Lichtwege der Shader
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-40, 30, 0)
	sun.shadow_enabled = true
	add_child(sun)
	var lamp := OmniLight3D.new()
	lamp.position = Vector3(1.0, 1.0, 2.0)
	lamp.omni_range = 8.0
	lamp.shadow_enabled = true
	add_child(lamp)
	cam = Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = 0.3
	add_child(cam)
	cam.make_current()
	var show := DamageLook.swatches()
	add_child(show)
	for c in show.get_children():
		items.append(c)
	for nm: String in EFFECTS:
		var mi := MeshInstance3D.new()
		var q := QuadMesh.new()
		q.size = Vector2(0.2, 0.2)
		mi.mesh = q
		mi.name = nm
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/%s.gdshader" % nm)
		m.set_shader_parameter("noise_tex", DamageFx.noise())
		mi.material_override = m
		mi.position.x = 0.25 * items.size()
		add_child(mi)
		items.append(mi)
	var back := QuadMesh.new()
	back.size = Vector2(0.26, 0.26)
	var bm := StandardMaterial3D.new()
	bm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	bm.albedo_color = BACK
	back.material = bm
	for i in items.size():
		var b := MeshInstance3D.new()
		b.mesh = back
		b.position = Vector3(0.25 * i, 0.0, -0.4)
		add_child(b)
		items[i].visible = false


func _process(_delta: float) -> void:
	if at < 0:
		at = 0
		_next()
		return
	frames += 1
	if frames < WAIT:
		return
	var nm := String(items[at].name)
	var img := get_viewport().get_texture().get_image()
	var c := img.get_pixel(img.get_width() / 2, img.get_height() / 2)
	var hidden := nm != "damage_shade" and not SEE_THROUGH.has(nm.trim_suffix("_rad")) and absf(c.r - BACK.r) + absf(c.g - BACK.g) + absf(c.b - BACK.b) < 0.15
	var ok := ear.list.is_empty() and not hidden
	bad += int(not ok)
	print("GEZEICHNET %-18s %s, Bildmitte %s%s" % [nm, "gut" if ok else "FALSCH", c.to_html(false), ", nicht zu sehen" if hidden else ""])
	for e in ear.list:
		print("        ", e.left(200))
	ear.list.clear()
	at += 1
	if at < items.size():
		_next()
		return
	set_process(false)
	if picture != "":
		# alle nebeneinander, für den Blick mit dem Auge
		var size := get_viewport().get_visible_rect().size
		cam.position = Vector3(0.25 * (items.size() - 1) * 0.5, 0.0, 2.0)
		cam.size = 0.25 * items.size() * size.y / size.x
		for i in 4:
			await get_tree().process_frame
		get_viewport().get_texture().get_image().save_jpg(picture, 0.9)
	print("URTEIL Zeichnen: %d von %d Fassungen falsch, %.1f s" % [bad, items.size(), (Time.get_ticks_msec() - t0) / 1000.0])
	OS.remove_logger(ear)
	finished.emit()


func _next() -> void:
	print("zeichne ", items[at].name)
	items[at].visible = true
	cam.position = Vector3(items[at].position.x, 0.0, 2.0)
	frames = 0
