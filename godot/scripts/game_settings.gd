class_name GameSettings
extends RefCounted
## Dauerhafte Spieleinstellungen (user://settings.cfg) und Audiobusse.

const PATH := "user://settings.cfg"
const VEHICLE_BUS := "Fahrzeug"
const STAND := 2                     # Fassung der Grafikeinstellungen, siehe load_settings

static var master_volume := 0.8      # 0..1
static var vehicle_volume := 0.45    # 0..1 (Motor, Reifen, Wind, Hupe)
static var render_scale := -1.0      # 3D-Auflösung (FSR2 unter 1.0); -1 = automatisch nach Bildschirmauflösung
static var quality := 2              # Grafikstufe (EnvManager.QUALITY_NAMES)
static var sparen := 0               # Sparstufe, die bildrate.gd für diese Grafikkarte gefunden hat
static var route_lane := true        # Routenspur zum Fahrziel anzeigen
static var figure := 0               # Spielfigur zu Fuß (Walker.FIGURES)
static var _loaded := false


static func load_settings() -> void:
	if _loaded:
		return
	_loaded = true
	var cf := ConfigFile.new()
	if cf.load(PATH) == OK:
		master_volume = clampf(float(cf.get_value("audio", "master", master_volume)), 0.0, 1.0)
		vehicle_volume = clampf(float(cf.get_value("audio", "vehicle", vehicle_volume)), 0.0, 1.0)
		var rs := float(cf.get_value("graphics", "render_scale", render_scale))
		render_scale = -1.0 if rs <= 0.0 else clampf(rs, 0.5, 1.0)
		quality = clampi(int(cf.get_value("graphics", "quality", quality)), 0, 3)
		sparen = clampi(int(cf.get_value("graphics", "sparen", sparen)), 0, 5)
		if int(cf.get_value("graphics", "stand", 1)) < STAND:
			# Bis 0.7.1 legte ein Klick auf „Auflösung“ sie dauerhaft auf 100 % fest und schaltete damit unbemerkt den Ausgleich der
			# Bildrate ab (bildrate.gd). Einmal zurück auf Automatik, eine neue Wahl gilt wieder. Auf dem Mac gibt es ihn nicht
			sparen = 0
			if not EnvManager._is_metal():
				render_scale = -1.0
		route_lane = bool(cf.get_value("game", "route_lane", route_lane))
		figure = maxi(int(cf.get_value("game", "figure", figure)), 0)
	_ensure_buses()
	apply_audio()


static func save_settings() -> void:
	var cf := ConfigFile.new()
	cf.load(PATH)
	cf.set_value("audio", "master", master_volume)
	cf.set_value("audio", "vehicle", vehicle_volume)
	cf.set_value("graphics", "stand", STAND)
	cf.set_value("graphics", "render_scale", render_scale)
	cf.set_value("graphics", "quality", quality)
	cf.set_value("graphics", "sparen", sparen)
	cf.set_value("game", "route_lane", route_lane)
	cf.set_value("game", "figure", figure)
	cf.save(PATH)


static func _ensure_buses() -> void:
	if AudioServer.get_bus_index(VEHICLE_BUS) == -1:
		AudioServer.add_bus()
		var i := AudioServer.bus_count - 1
		AudioServer.set_bus_name(i, VEHICLE_BUS)
		AudioServer.set_bus_send(i, "Master")


static func apply_audio() -> void:
	_ensure_buses()
	_set_bus("Master", master_volume)
	_set_bus(VEHICLE_BUS, vehicle_volume)


static func _set_bus(name: String, v: float) -> void:
	var i := AudioServer.get_bus_index(name)
	if i < 0:
		return
	AudioServer.set_bus_mute(i, v <= 0.001)
	# quadratische Kurve: der Regler fühlt sich gleichmäßiger an als linear
	AudioServer.set_bus_volume_db(i, linear_to_db(maxf(v * v, 0.0001)))
