class_name LiveShot
extends Node
## Grafik-Labor (Entwickler): hält das Spiel offen und führt Befehle aus einer Datei aus – Shader neu laden, Kamera
## setzen, Bilder speichern, messen – ohne die Stadt jedes Mal neu aufzubauen (Start: ~75 s je Lauf).
##
##   godot --path godot -- --cam=1794,-1696,0,0,1.7 --live=<ordner> [--loadr=600]
##
## Danach <ordner>/cmd.json schreiben (Liste von Schritten), das Ergebnis steht in <ordner>/done.txt:
##   {"reload": ["res://shaders/facade.gdshader"]}        Shader von der Platte neu einlesen
##   {"cam": [x, z, yaw, pitch, h], "y": <absolut>}        Kamera; lädt fehlende Kacheln und wartet darauf
##   {"time": 15.5} {"weather": 2} {"wait": 60}
##   {"shot": "/pfad/bild.png"}  {"perf": "Name"}          Bild speichern bzw. GPU-/CPU-Zeit messen
##   {"run": "/pfad/skript.gd"}                            static func run(main) ausführen (Rückgabe ins Protokoll)
##   {"quit": true}

var main: Node
var fly: Camera3D
var env_mgr: EnvManager
var dir := ""
var _busy := false
var _ready_sent := false
var _log: PackedStringArray = []


func start(m: Node, cam: Camera3D, em: EnvManager, d: String) -> void:
	main = m
	fly = cam
	env_mgr = em
	dir = d
	env_mgr.time_scale = 0.0
	DirAccess.make_dir_recursive_absolute(dir)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)


func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame


var _verdeckt := 0               # erzwungene Bilder bei verdecktem Fenster


func _process(_d: float) -> void:
	if _busy and not DisplayServer.window_can_draw():
		# Ist das Fenster ganz verdeckt, zeichnet macOS es nicht: Aufnahmen warteten dann endlos auf frame_post_draw
		RenderingServer.force_draw(false, _d)
		_verdeckt += 1
	if _busy or main == null or not main.ready_to_play:
		return
	if not _ready_sent:
		_ready_sent = true
		var rf := FileAccess.open(dir.path_join("ready.txt"), FileAccess.WRITE)
		rf.store_string("bereit\n")
		rf.close()
	var p := dir.path_join("cmd.json")
	if not FileAccess.file_exists(p):
		Engine.max_fps = 10         # im Leerlauf drosseln: ein offenes Labor soll den Rechner nicht belasten
		return
	Engine.max_fps = 30             # schont den Rechner; nur "perf" misst ohne Deckel
	_busy = true
	var steps = JSON.parse_string(FileAccess.get_file_as_string(p))
	DirAccess.remove_absolute(p)
	_log.clear()
	if steps is Array:
		for s in steps:
			await _step(s)
			# Zwischenstand, damit Messwerte bei einem Abbruch nicht verloren gehen
			var pf := FileAccess.open(dir.path_join("progress.txt"), FileAccess.WRITE)
			pf.store_string("\n".join(_log) + "\n")
			pf.close()
	else:
		_log.append("FEHLER: cmd.json ist keine Liste")
	var f := FileAccess.open(dir.path_join("done.txt"), FileAccess.WRITE)
	f.store_string("\n".join(_log) + "\n")
	f.close()
	_busy = false


func _step(s: Dictionary) -> void:
	if s.has("reload"):
		for path in s["reload"]:
			var res = load(path)
			if res is Shader:
				(res as Shader).code = FileAccess.get_file_as_string(path)
		await _frames(3)
	if s.has("time"):
		env_mgr.set_time(float(s["time"]))
	if s.has("weather"):
		env_mgr.set_weather(int(s["weather"]))
		env_mgr.snap_weather()
	if s.has("run"):
		var scr := GDScript.new()
		scr.source_code = FileAccess.get_file_as_string(String(s["run"]))
		if scr.reload() == OK:
			var r = await scr.call("run", main)
			if r != null:
				_log.append(str(r))
		else:
			_log.append("FEHLER im Skript " + String(s["run"]))
	if s.has("cam"):
		var c: Array = s["cam"]
		var w: World = main.world
		# main.gd setzt den Lade-Fokus jedes Bild auf die Kamera -> zuerst die Kamera versetzen
		fly.position = Vector3(c[0], fly.position.y, c[1])
		var t0 := Time.get_ticks_msec()
		await _frames(2)
		w._timer = 0.0
		await _frames(3)
		while not w.all_loaded() and Time.get_ticks_msec() - t0 < 150000:
			await _frames(5)
		var y: float = float(s["y"]) if s.has("y") else w.height_at(c[0], c[1]) + float(c[4])
		fly.position = Vector3(c[0], y, c[1])
		fly.rotation = Vector3(deg_to_rad(c[3]), deg_to_rad(c[2]), 0.0)
		fly.fov = float(s.get("fov", 70.0))
	if s.has("wait"):
		await _frames(int(s["wait"]))
	if s.has("shot"):
		await _frames(int(s.get("frames", 90)))
		await RenderingServer.frame_post_draw
		var img := get_viewport().get_texture().get_image()
		if String(s["shot"]).ends_with(".jpg"):
			img.save_jpg(String(s["shot"]), 0.9)        # deutlich kleiner als PNG, reicht zum Beurteilen
		else:
			img.save_png(String(s["shot"]))
		_log.append("Bild %s  %.0f FPS" % [s["shot"], Engine.get_frames_per_second()])
	if s.has("perf"):
		_log.append(await _perf(String(s["perf"])))
	if s.has("quit"):
		get_tree().quit()


func _perf(label: String) -> String:
	var rid := get_viewport().get_viewport_rid()
	Engine.max_fps = 0
	await _frames(30)
	var gpu := 0.0
	var cpu := 0.0
	var dc := 0.0
	var pr := 0.0
	var v0 := _verdeckt
	var t0 := Time.get_ticks_usec()
	const N := 120
	for i in N:
		await get_tree().process_frame
		gpu += RenderingServer.viewport_get_measured_render_time_gpu(rid)
		cpu += RenderingServer.viewport_get_measured_render_time_cpu(rid) + RenderingServer.get_frame_setup_time_cpu()
		dc += Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
		pr += Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)
	var ft := (Time.get_ticks_usec() - t0) / 1000.0 / N
	Engine.max_fps = 30
	return "PERF %-34s GPU %5.2f ms | CPU %5.2f ms | Bild %5.2f ms (%3.0f FPS) | %5.0f Draws | %5.2f Mio Dreiecke | VRAM %4.0f MB%s" % [label,
		gpu / N, cpu / N, ft, 1000.0 / ft, dc / N, pr / N / 1e6, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0,
		"" if _verdeckt == v0 else " | Fenster verdeckt, Zeit nicht wertbar"]
