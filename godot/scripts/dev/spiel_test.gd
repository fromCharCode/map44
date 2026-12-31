extends SceneTree
## Spieldurchlauf ohne Fenster: Spielstand beim Start laden, Route setzen, Funkauftrag annehmen, Fahrgast holen und absetzen,
## speichern, wieder laden. Aufruf: godot --headless --path godot --fixed-fps 60 --script res://scripts/dev/spiel_test.gd -- --drive=x,z
## Schreibt user://taxi.json und user://settings.cfg, deshalb nur mit eigenem HOME (Kennzeichen: MAP44_DATA ist gesetzt).

const STAND := {"money": 123.4, "trips": 3, "km": 45.6, "taxi_mode": true, "rating_sum": 13.5, "rated": 3, "fuel": 31.5}
const WALL_MAX := 395000

var step := 0
var t := 0.0
var main: Node
var good := 0
var bad := 0
var _orte := {}
var _weit := {}
var _meist := 0


func _initialize() -> void:
	if not OS.has_environment("MAP44_DATA"):
		print("SPIELTEST abgelehnt: Er würde den Spielstand überschreiben")
		quit(1)
		return
	var f := FileAccess.open("user://taxi.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(STAND))
	f.close()
	change_scene_to_file("res://scenes/main.tscn")


func check(what: String, ok: bool, info: String = "") -> void:
	good += 1 if ok else 0
	bad += 0 if ok else 1
	print("SPIELTEST %s: %s %s" % ["ok" if ok else "FEHLER", what, info])


func _next() -> void:
	step += 1
	t = 0.0


func _flat(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()


func _stop_at(p: Vector3) -> void:
	main.player.global_position = p + Vector3(0, 0.8, 0)
	main.player.linear_velocity = Vector3.ZERO


func _process(delta: float) -> bool:
	main = current_scene
	if main == null:
		return false
	if step == 0 or main.world.all_loaded():        # ohne Fenster läuft die Spielzeit dem Laden davon, dann bliebe der Ort leer
		t += delta
	if Time.get_ticks_msec() > WALL_MAX:
		check("Zeitgrenze in Schritt %d" % step, false)
		return _end()
	var tx = main.get("taxi")
	var rg = main.get("route_guide")
	match step:
		0:
			if tx == null or rg == null or not main.world.all_loaded() or main.traffic.edges.is_empty():
				return false
			print("SPIELTEST Kacheln geladen nach %.0f s" % (Time.get_ticks_msec() / 1000.0))
			check("Spielstand beim Start geladen", absf(tx.money - 123.4) < 0.01 and tx.trips == 3 and absf(tx.km_total - 45.6) < 0.1 and tx.rated == 3,
				"Kasse %.2f, Fahrten %d, Kilometer %.2f, Tank %.1f l" % [tx.money, tx.trips, tx.km_total, main.player.fuel_l])
			rg.enabled = true
			rg.fixed_target = Vector3(1150.0, 0.0, -1380.0)
			_next()
		1:
			if t < 3.0 or (rg.path.is_empty() and t < 20.0):
				return false
			var to := INF if rg.path.is_empty() else _flat(rg.path[rg.path.size() - 1], rg.fixed_target)
			check("Route zum Albertplatz", to < 60.0, "%.0f m, Ende %.0f m vor dem Ziel" % [rg.path_len, to])
			rg.fixed_target = Vector3.ZERO
			_next()
		2:
			if tx.offers.is_empty() and t < 60.0:
				return false
			check("Funkaufträge da", not tx.offers.is_empty(), "%d nach %.0f s" % [tx.offers.size(), t])
			if tx.offers.is_empty():
				return _end()
			Input.action_press("taxi_1")
			_next()
		3:
			if tx.state != TaxiGame.ANFAHRT and t < 3.0:
				return false
			Input.action_release("taxi_1")
			if t < 3.0 or (rg.path.is_empty() and t < 20.0):
				return false
			check("Auftrag angenommen", tx.state == TaxiGame.ANFAHRT, "Fahrgast: %s, Ziel: %s" % [tx.pickup_name, tx.dest_name])
			check("Route zum Fahrgast", not rg.path.is_empty() and _flat(rg.path[rg.path.size() - 1], tx.pickup) < 60.0, "%.0f m" % rg.path_len)
			_next()
		4:
			if tx.state == TaxiGame.ANFAHRT and t < 60.0:
				if _flat(main.player.global_position, tx.pickup) > 4.0:
					_stop_at(tx.pickup)
				return false
			if tx.state == TaxiGame.EINSTEIGEN or (rg.path.is_empty() and t < 80.0):
				return false
			check("Fahrgast eingestiegen", tx.state == TaxiGame.BESETZT)
			check("Route zum Fahrziel", not rg.path.is_empty() and _flat(rg.path[rg.path.size() - 1], tx.dest) < 60.0, "%.0f m" % rg.path_len)
			_next()
		5:
			if tx.state == TaxiGame.BESETZT and t < 60.0:
				if _flat(main.player.global_position, tx.dest) > 6.0:
					tx.fare_km = tx.pickup.distance_to(tx.dest) * 1.3 / 1000.0
					_stop_at(tx.dest)
				return false
			check("Fahrt abgerechnet", tx.trips == 4 and tx.money > 123.4, "Preis %.2f, Kasse %.2f, Sterne %.1f" % [tx.fare, tx.money, tx.last_rating])
			var j = JSON.parse_string(FileAccess.get_file_as_string("user://taxi.json"))
			check("Spielstand gespeichert", j is Dictionary and int(j["trips"]) == 4 and absf(float(j["money"]) - tx.money) < 0.02, str(j))
			# Laden wie beim nächsten Start: alles zurücksetzen und den Stand von der Platte holen
			var was := [tx.money, tx.trips, tx.km_total, tx.rating_sum, tx.rated]
			tx.money = 0.0
			tx.trips = 0
			tx.km_total = 0.0
			tx.rating_sum = 0.0
			tx.rated = 0
			tx._load()
			check("Spielstand geladen", absf(tx.money - was[0]) < 0.02 and tx.trips == was[1] and absf(tx.km_total - was[2]) < 0.02
				and absf(tx.rating_sum - was[3]) < 0.06 and tx.rated == was[4], "Kasse %.2f, Fahrten %d" % [tx.money, tx.trips])
			GameSettings.vehicle_volume = 0.35
			GameSettings.save_settings()
			GameSettings.vehicle_volume = 0.9
			GameSettings._loaded = false
			GameSettings.load_settings()
			check("Einstellungen gespeichert und geladen", absf(GameSettings.vehicle_volume - 0.35) < 0.001)
			_next()
		6:
			# 60 s beobachten, denn einzelne Wagen warten auch einmal eine ganze Rotphase
			for c: Node3D in main.traffic.cars:
				var id := c.get_instance_id()
				if not _orte.has(id):
					_orte[id] = c.global_position
				elif (c.global_position - (_orte[id] as Vector3)).length() > 5.0:
					_weit[id] = true
			_meist = maxi(_meist, main.traffic.cars.size())
			if t < 60.0:
				return false
			check("Verkehr fährt weiter", _weit.size() > 1, "%d Wagen gesehen, höchstens %d zugleich, %d gefahren" % [_orte.size(), _meist, _weit.size()])
			return _end()
	return false


func _end() -> bool:
	print("SPIELTEST ERGEBNIS: %s, %d ok, %d Fehler" % ["bestanden" if bad == 0 and step == 6 else "durchgefallen", good, bad])
	quit()
	return true
