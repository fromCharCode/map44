extends Node
## Leistungsprotokoll: alle zehn Sekunden eine Zeile nach user://leistung.txt, dazu Grafikkarte, Auflösung und Einstellungen.
##
## Unter Windows liegt die Datei in %APPDATA%\Godot\app_userdata\Dresden. Das Protokoll des vorigen Starts bleibt als
## leistung_vorher.txt erhalten. Es bleibt auf dem Rechner und wird nirgendwohin gesendet.

const PFAD := "user://leistung.txt"
const VORHER := "user://leistung_vorher.txt"
const ABSTAND := 10.0            # Sekunden je Zeile
const ZEILEN := 2000             # rund fünfeinhalb Stunden

var main: Node

var _f: FileAccess
var _zeiten := PackedFloat32Array()
var _uhr := 0.0
var _letzte := 0
var _zeilen := 0
var _cpu := 0.0                  # Rechenzeit des Zeichnens auf dem Hauptprozessor, Summe
var _gpu := 0.0
var _logik := 0.0                # Skripte je Bild, Summe
var _physik := 0.0               # Physikschritte je Bild, Summe
var _marke := 0                  # Zeitpunkt des letzten Abschnittswechsels
var _bild := Vector3.ZERO        # laufendes Bild: Physik, Spiellogik, Zeichnen (mit Warten auf die Grafikkarte) in ms
var _lang := Vector3.ZERO        # dasselbe für das längste Bild des Abschnitts
var _pipelines := 0              # bis zum vorigen Abschnitt übersetzte Shaderfassungen
var _rid: RID


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if DisplayServer.get_name() == "headless":
		set_process(false)
		return
	if FileAccess.file_exists(PFAD):
		DirAccess.rename_absolute(ProjectSettings.globalize_path(PFAD), ProjectSettings.globalize_path(VORHER))
	_f = FileAccess.open(PFAD, FileAccess.WRITE)
	if _f == null:
		set_process(false)
		return
	_rid = get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(_rid, true)
	# Ein Bild besteht aus Physikschritten, Skripten und Zeichnen, die Signale trennen die drei Abschnitte
	get_tree().process_frame.connect(_nach_physik)
	RenderingServer.frame_pre_draw.connect(_nach_logik)
	RenderingServer.frame_post_draw.connect(_nach_bild)
	_kopf()
	var messlauf: Node = load("res://scripts/messlauf.gd").new()
	messlauf.name = "Messlauf"
	messlauf.main = main
	messlauf.schreiben = func(z: String) -> void: _f.store_line(z); _f.flush()
	add_child(messlauf)


func _nach_physik() -> void:
	_bild.x = _abschnitt()
	_physik += _bild.x


func _nach_logik() -> void:
	_bild.y = _abschnitt()
	_logik += _bild.y


func _nach_bild() -> void:
	_bild.z = _abschnitt()
	if _bild.x + _bild.y + _bild.z > _lang.x + _lang.y + _lang.z:
		_lang = _bild
	_bild = Vector3.ZERO


static func _uebersetzt() -> int:
	## Shaderfassungen, die seit dem Start neu übersetzt wurden. Jede kann das Bild kurz anhalten
	return int(Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_MESH) + Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_SURFACE)
		+ Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_DRAW) + Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_SPECIALIZATION))


func _abschnitt() -> float:
	var jetzt := Time.get_ticks_usec()
	var d := (jetzt - _marke) / 1000.0 if _marke > 0 else 0.0
	_marke = jetzt
	return d


func _kopf() -> void:
	var sp := OS.get_memory_info()
	var schirm := DisplayServer.window_get_current_screen()
	var v: String = ProjectSettings.get_setting("application/config/version", "")
	_f.store_line("Map44 Leistungsprotokoll %s %s" % [v, Time.get_datetime_string_from_system(false, true)])
	_f.store_line("System: %s %s, %s, %d Kerne, %.0f GB Arbeitsspeicher" % [OS.get_name(), OS.get_version(), OS.get_processor_name(),
		OS.get_processor_count(), float(sp.get("physical", 0)) / 1073741824.0])
	_f.store_line("Grafik: %s (%s), %s %s, Treiber %s" % [RenderingServer.get_video_adapter_name(), RenderingServer.get_video_adapter_vendor(),
		RenderingServer.get_current_rendering_driver_name(), RenderingServer.get_video_adapter_api_version(),
		" ".join(OS.get_video_adapter_driver_info())])
	_f.store_line("Bildschirm: %s, %.0f Hz, Fenster %s" % [DisplayServer.screen_get_size(schirm), DisplayServer.screen_get_refresh_rate(schirm),
		DisplayServer.window_get_size()])
	_f.store_line("Zeit s | Bilder/s Mittel | 1 % schlechteste | längstes Bild ms | Zeichnen CPU ms | GPU ms | Spiellogik ms | Physik ms | Aufrufe | "
		+ "Grafikspeicher MB | Stufe | Sparstufe | 3D-Auflösung % | Uhr | Wetter | Ort | km/h | Nachladen | "
		+ "längstes Bild: Physik + Logik + Zeichnen ms | neue Shaderfassungen")
	_f.flush()


func _process(_delta: float) -> void:
	var jetzt := Time.get_ticks_usec()
	if _letzte > 0:
		var dt := (jetzt - _letzte) / 1000.0
		_zeiten.append(dt)
		_uhr += dt / 1000.0
		_cpu += RenderingServer.viewport_get_measured_render_time_cpu(_rid) + RenderingServer.get_frame_setup_time_cpu()
		_gpu += RenderingServer.viewport_get_measured_render_time_gpu(_rid)
	_letzte = jetzt
	if _uhr >= ABSTAND:
		_zeile()
		_zeiten.clear()
		_uhr = 0.0
		_cpu = 0.0
		_gpu = 0.0
		_logik = 0.0
		_physik = 0.0
		_lang = Vector3.ZERO


func _zeile() -> void:
	var n := _zeiten.size()
	if n == 0 or _zeilen >= ZEILEN:
		return
	_zeilen += 1
	var s := _zeiten.duplicate()
	s.sort()
	var schlecht := 0.0
	var k := maxi(n / 100, 1)
	for i in k:
		schlecht += s[n - 1 - i]
	var env: EnvManager = main.env_mgr
	var auto: Node3D = main.player
	var ort := auto.global_position if auto else Vector3.ZERO
	var tempo: float = auto.linear_velocity.length() * 3.6 if auto is RigidBody3D else 0.0
	var neu := _uebersetzt()
	_f.store_line("%d | %.0f | %.0f | %.0f | %.1f | %.1f | %.1f | %.1f | %d | %.0f | %s | %d | %.0f | %.1f | %s | %.0f,%.0f | %.0f | %s | %.0f + %.0f + %.0f | %d" % [
		Time.get_ticks_msec() / 1000, n / _uhr, 1000.0 * k / maxf(schlecht, 0.001), s[n - 1], _cpu / n, _gpu / n, _logik / n, _physik / n,
		Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0,
		EnvManager.QUALITY_NAMES[env.quality], env.sparen, env.effective_scale() * 100.0, env.hours, EnvManager.WEATHER_NAMES[env.weather],
		ort.x, ort.z, tempo, "ja" if main.world.is_busy() else "nein", _lang.x, _lang.y, _lang.z, neu - _pipelines])
	_pipelines = neu
	_f.flush()
