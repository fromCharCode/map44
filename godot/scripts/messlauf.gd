extends Node
## Messlauf (F8): Was kostet die Grafikkarte an dieser Stelle? Schaltet bei angehaltenem Spiel Bäume, Schatten, Effekte und Bauteile der
## Stadt nacheinander kurz aus, misst die Grafikzeit mit und ohne und schreibt die Unterschiede nach leistung.txt. Danach ist alles wie zuvor.
##
## Nötig, weil sich Grafikkarten hier stark unterscheiden: An der Tolkewitzer Straße brauchte eine RX 6700 XT 37 ms, ein M5 Pro 19 ms, am
## Altmarkt lagen beide nah beieinander.

const EIN := 5                   # Bilder nach jedem Umschalten, bis die Zeitmessung nachkommt
const MESSEN := 9
const DEUTLICH := 0.6            # ab hier wird nachgemessen (ms)
const AB := 0.15                 # kleinere Unterschiede (ms) gehen im Rauschen unter

var main: Node
var schreiben: Callable          # nimmt eine Zeile für leistung.txt

var _laeuft := false
var _rid: RID


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_rid = get_viewport().get_viewport_rid()


func _unhandled_key_input(ev: InputEvent) -> void:
	var k := ev as InputEventKey
	if k and k.pressed and not k.echo and k.physical_keycode == KEY_F8 and not _laeuft and not get_tree().paused:
		lauf()


func lauf() -> void:
	_laeuft = true
	main.hud.message("Messlauf, bitte rund 25 Sekunden warten", 60.0)
	await get_tree().process_frame
	await get_tree().process_frame
	var vsync := DisplayServer.window_get_vsync_mode()
	var grenze := Engine.max_fps
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)      # sonst taktet die Karte bei kurzer Last herunter
	Engine.max_fps = 0
	get_tree().paused = true
	var env: EnvManager = main.env_mgr
	var ort: Vector3 = main.world.focus
	var kam := get_viewport().get_camera_3d()
	var blick := -kam.global_transform.basis.z if kam else Vector3.FORWARD
	await _zeit()                                                          # Karte auf Takt bringen
	var ganz := await _zeit()
	var werte: Array = []
	for t: Array in _teile(env):
		var d := await _unterschied(t[1])
		if d >= DEUTLICH:                                                  # ein einzelner Ruckler sähe genauso aus, also noch einmal
			d = minf(d, await _unterschied(t[1]))
		if d >= AB:
			werte.append([t[0], d])
	env.apply_quality(env.quality)                                         # stellt Effekte, Schatten und Auflösung sicher wieder her
	get_tree().paused = false
	Engine.max_fps = grenze
	DisplayServer.window_set_vsync_mode(vsync)
	werte.sort_custom(func(a: Array, b: Array) -> bool: return a[1] > b[1])
	var p := PackedStringArray()
	for w: Array in werte:
		p.append("%s %.1f" % w)
	schreiben.call("MESSLAUF bei %.0f,%.0f Blick %.2f,%.2f | %s | 3D-Auflösung %.0f %% | GPU gesamt %.1f ms | davon %s" % [ort.x, ort.z, blick.x, blick.z,
		EnvManager.QUALITY_NAMES[env.quality], env.effective_scale() * 100.0, ganz, ", ".join(p)])
	main.hud.message("Messlauf fertig: %.0f ms, gespeichert in leistung.txt" % ganz, 6.0)
	_laeuft = false


func _unterschied(schalter: Callable) -> float:
	schalter.call(false)
	var ohne := await _zeit()
	schalter.call(true)
	return await _zeit() - ohne


func _zeit() -> float:
	for i in EIN:
		await get_tree().process_frame
	var s := PackedFloat32Array()
	for i in MESSEN:
		await get_tree().process_frame
		s.append(RenderingServer.viewport_get_measured_render_time_gpu(_rid))
	s.sort()
	return s[MESSEN / 2]


## [Name, Umschalter(an)] für alles, was gerade zu sehen ist
func _teile(env: EnvManager) -> Array:
	var u := env.env
	var vp := get_viewport()
	var skala := vp.scaling_3d_scale
	var r: Array = [["halbe Bildpunkte", func(an: bool) -> void: vp.scaling_3d_scale = skala if an else skala * 0.707],
		["Sonnenschatten", func(an: bool) -> void: env.sun.shadow_enabled = an]]
	for e: Array in [["SSIL", "ssil_enabled"], ["SSAO", "ssao_enabled"], ["Spiegelungen", "ssr_enabled"], ["Nebel", "volumetric_fog_enabled"], ["Glühen", "glow_enabled"]]:
		if u.get(e[1]):
			r.append([e[0], func(an: bool) -> void: u.set(e[1], an)])
	var gruppen := {"Bäume": [main.tree_lod], "Bodenbewuchs": [main.ground_cover], "Verkehr": [main.traffic], "Fußgänger": [main.peds]}
	for kachel: Node in main.world.get_children():
		for k in kachel.get_children():
			if not k is Node3D:
				continue
			var s: Script = k.get_script()
			var n := s.resource_path.get_file().get_basename() if s else String(k.name).rstrip("0123456789_@")
			if not gruppen.has(n):
				gruppen[n] = []
			gruppen[n].append(k)
	for n: String in gruppen:
		var da: Array = (gruppen[n] as Array).filter(func(k: Variant) -> bool: return is_instance_valid(k) and k is Node3D and (k as Node3D).visible)
		if not da.is_empty():
			r.append([n, func(an: bool) -> void:
				for k: Node3D in da:
					k.visible = an])
	return r
