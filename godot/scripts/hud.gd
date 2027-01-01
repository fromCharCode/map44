class_name Hud
extends Control
## Anzeige: Tacho, Gang, Uhrzeit, Straßenname, Minimap mit Verkehr.

var car: PlayerCar
var env_mgr: EnvManager
var traffic: Traffic
var index
var world: World
var cam_rig: CamRig
var street_name := ""
var show_map := true
var fps := 0
var info_msg := ""
var info_t := 0.0
var _name_t := 0.0
var _font: Font
var minimap: MiniMap
var show_input := false
var taxi: TaxiGame
var walker: Walker
var can_enter := false             # zu Fuß nah genug an der Tür (main.gd)


func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_font = ThemeDB.fallback_font
	minimap = MiniMap.new()
	minimap.name = "MiniMap"
	add_child(minimap)


func message(text: String, secs: float = 2.5) -> void:
	info_msg = text
	info_t = secs


var _engine_note := ""


func _process(delta: float) -> void:
	if car and car.engine_note != _engine_note:
		_engine_note = car.engine_note
		if _engine_note != "":
			message(_engine_note, 5.0)
	minimap.car = car
	minimap.walker = walker if walker and walker.active else null
	minimap.traffic = traffic
	minimap.world = world
	minimap.visible = show_map
	info_t = maxf(info_t - delta, 0.0)
	_name_t -= delta
	if _name_t <= 0.0 and car and index:
		_name_t = 0.5
		var here: Vector3 = walker.global_position if walker and walker.active else car.global_position
		var hit: Dictionary = index.nearest(here.x, here.z, 14.0)
		street_name = String(hit["road"]["name"]) if not hit.is_empty() else ""
	fps = Engine.get_frames_per_second()
	# Neu gezeichnet wird höchstens 30-mal je Sekunde und nur, wenn sich eine Angabe geändert hat: Jeder Text wird dabei gemessen
	# und gesetzt, das kostete sonst in jedem Bild so viel wie der halbe Verkehr
	_draw_t += delta
	if _draw_t < 1.0 / 30.0:
		return
	var st := _state()
	if st != _shown or _draw_t > 0.5:
		_shown = st
		_draw_t = 0.0
		queue_redraw()


var _draw_t := 1.0
var _shown: Array = []


## Alles, was sich in der Anzeige sichtbar ändern kann, so grob gerundet wie es dort steht
func _state() -> Array:
	if car == null:
		return []
	var st: Array = [get_viewport_rect().size, roundi(car.get_speed_kmh()), roundi(car.get_speed_kmh() * 4.0), int(car.rpm / 20.0), car.gear, car.manual, car.cruise_on, roundi(car.cruise_target * 3.6),
		absf(car.speed) < 0.3 and car.in_throttle < 0.05 and car.in_brake < 0.05, street_name, fps, info_msg if info_t > 0.0 else "", int(minf(info_t, 1.0) * 30.0),
		show_input, can_enter, cam_rig.mode if cam_rig else 0, int(env_mgr.hours * 60.0) if env_mgr else 0, int(car.fuel_l * 2.0)]
	if show_input or (car.damage and car.damage.total > 0.01):
		st.append(Time.get_ticks_msec())                 # Zeiger und Eingaben laufen stetig mit
	var foot := walker != null and walker.active
	if foot:
		st.append_array([(car.global_position - walker.global_position).snappedf(0.5), snappedf(cam_rig.walk_yaw, 0.01)])
		st.append_array([Erlebnisse.anzeige(), Erlebnisse.hinweis()])
	if taxi and taxi.enabled:
		st.append_array([taxi.money, taxi.rated, taxi.shift_money, taxi.state, taxi.trips, taxi.status_line(), taxi.fare, int(taxi.fare_km * 10.0), taxi.offers.size(), taxi.fueling, taxi.on_foot])
		var tg := taxi.target()
		if tg != Vector3.ZERO or not taxi.offers.is_empty():
			st.append_array([tg, car.global_position.snappedf(0.5), snappedf(car.global_rotation.y, 0.01)])
	return st


func _draw() -> void:
	if car == null:
		return
	var vp := get_viewport_rect().size
	var kmh := car.get_speed_kmh()
	# Tacho unten rechts
	var c := Vector2(vp.x - 150.0, vp.y - 140.0)
	var r := 92.0
	var a0 := deg_to_rad(135.0)
	var a1 := deg_to_rad(405.0)
	# in der Cockpit-Ansicht zeigt das Kombiinstrument Tempo, Gang und Tempomat – der Rundtacho wäre doppelt
	var foot := walker != null and walker.active
	if foot:
		# An Bord der Weißen Flotte zeichnet dampfer.gd seine eigene Anzeige
		var dampfer: Variant = cam_rig.get_parent().get("dampfer") if cam_rig else null
		if not (dampfer is Node and (dampfer as Node).call("aktiv")):
			_draw_foot(vp)
	elif not (cam_rig != null and cam_rig.mode == 2):
		draw_circle(c, r + 8.0, Color(0, 0, 0, 0.45))
		draw_arc(c, r, a0, a1, 48, Color(1, 1, 1, 0.18), 6.0, true)
		var frac := clampf(kmh / 220.0, 0.0, 1.0)
		var col := Color(0.95, 0.85, 0.3).lerp(Color(1.0, 0.3, 0.2), clampf((kmh - 130.0) / 90.0, 0.0, 1.0))
		draw_arc(c, r, a0, a0 + (a1 - a0) * frac, 48, col, 6.0, true)
		# Drehzahl innen
		var rf := clampf((car.rpm - 800.0) / 4200.0, 0.0, 1.0)
		draw_arc(c, r - 14.0, a0, a0 + (a1 - a0) * rf, 40, Color(0.5, 0.8, 1.0, 0.85), 3.0, true)
		var sp := str(int(round(kmh)))
		_text(sp, c + Vector2(0, 14), 52, Color.WHITE, true)
		_text("km/h", c + Vector2(0, 40), 16, Color(1, 1, 1, 0.7), true)
		if car.cruise_on:
			# Tempomat: grüne Marke am Tachobogen + gesetzter Wert
			var cf := clampf(car.cruise_target * 3.6 / 220.0, 0.0, 1.0)
			var ca := a0 + (a1 - a0) * cf
			var cd := Vector2(cos(ca), sin(ca))
			draw_line(c + cd * (r - 9.0), c + cd * (r + 9.0), Color(0.3, 1.0, 0.45), 4.0, true)
			_text("TEMPOMAT %d" % int(round(car.cruise_target * 3.6)), c + Vector2(0, 62), 15, Color(0.3, 1.0, 0.45), true)
		var g := "R" if car.gear == 0 else str(car.gear)
		if car.manual:
			g += "M"
		if absf(car.speed) < 0.3 and car.in_throttle < 0.05 and car.in_brake < 0.05:
			g = "N"
		_text(g, c + Vector2(0, -34), 30, Color(1, 1, 1, 0.9), true)
	if car.damage and car.damage.total > 0.01 and not foot:
		var dx := c + Vector2(-60.0, -r - 52.0)
		draw_rect(Rect2(dx, Vector2(120.0, 7.0)), Color(0, 0, 0, 0.5))
		var dcol := Color(0.4, 0.9, 0.4).lerp(Color(1.0, 0.25, 0.15), clampf(car.damage.total * 1.6, 0.0, 1.0))
		draw_rect(Rect2(dx, Vector2(120.0 * clampf(car.damage.total, 0.0, 1.0), 7.0)), dcol)
		_text("Schaden %d %%" % int(car.damage.total * 100.0), dx + Vector2(60.0, -4.0), 13, Color(1, 1, 1, 0.75), true)
		if car.damage.front > 0.4:
			_text("MOTOR", dx + Vector2(60.0, -22.0), 14, Color(1.0, 0.4, 0.3), true)
		DamageGauge.show(self, dx, car)          # SCHADEN: Motortemperatur, erst sichtbar, wenn Kühlmittel fehlt

	# Uhrzeit, Straße
	if env_mgr:
		var h := int(env_mgr.hours)
		var m := int((env_mgr.hours - h) * 60.0)
		_text("%02d:%02d" % [h, m], Vector2(vp.x - 80.0, 34.0), 24, Color(1, 1, 1, 0.9), true)
	if street_name != "":
		_text(street_name, Vector2(vp.x * 0.5, vp.y - 40.0), 26, Color(1, 1, 1, 0.92), true)
	if cam_rig:
		_text(cam_rig.mode_name(), Vector2(vp.x * 0.5, 30.0), 16, Color(1, 1, 1, 0.45), true)
	_text("%d FPS" % fps, Vector2(60.0, 28.0), 14, Color(1, 1, 1, 0.4), true)
	if taxi and taxi.enabled:
		_draw_taxi(vp)
	if show_input:
		_draw_input_test()
	if info_t > 0.0:
		_text(info_msg, Vector2(vp.x * 0.5, vp.y * 0.18), 28, Color(1, 1, 1, clampf(info_t, 0.0, 1.0)), true)



func _draw_foot(vp: Vector2) -> void:
	## Zu Fuß: Hinweis auf Tür oder Ruf, dazu Richtung und Entfernung des Taxis
	if Erlebnisse.laeuft() != &"":
		_draw_erlebnis(vp, Erlebnisse.anzeige())
		return
	var h := Erlebnisse.hinweis()
	if not h.is_empty():
		_tastenhinweis(String(h["text"]), Vector2(vp.x * 0.5, vp.y - 118.0), bool(h["taste"]))
	var to := car.global_position - walker.global_position
	var dist := Vector2(to.x, to.z).length()
	var c := Vector2(vp.x - 130.0, vp.y - 96.0)
	var f := Vector2(-sin(cam_rig.walk_yaw), -cos(cam_rig.walk_yaw))
	var ang := atan2(f.x * to.z - f.y * to.x, f.x * to.x + f.y * to.z)
	draw_rect(Rect2(c + Vector2(-100.0, -40.0), Vector2(200.0, 100.0)), Color(0, 0, 0, 0.42))
	if dist > 6.0:
		var d := Vector2(sin(ang), -cos(ang))
		var n := Vector2(-d.y, d.x)
		var o := c + Vector2(-70.0, -8.0)
		draw_colored_polygon(PackedVector2Array([o + d * 17.0, o - d * 10.0 + n * 9.0, o - d * 4.0, o - d * 10.0 - n * 9.0]), Color(1.0, 0.85, 0.2))
	_text(("Taxi  %d m" % int(dist)) if dist < 1000.0 else ("Taxi  %.1f km" % (dist / 1000.0)), c + Vector2(12.0, 0.0), 22, Color(1, 1, 1, 0.92), true)
	_text("Eingabe: einsteigen" if can_enter else "P: Taxi rufen", c + Vector2(0, 40.0), 17, Color(0.4, 1.0, 0.55) if can_enter else Color(1, 1, 1, 0.75), true)


func _tastenhinweis(text: String, mitte: Vector2, taste: bool) -> void:
	## Hinweis unten in der Bildmitte, davor die Taste als Kästchen
	var tw := _font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 19).x
	var kw := 82.0 if taste else 0.0
	var x := mitte.x - (tw + kw) * 0.5
	draw_rect(Rect2(x - 14.0, mitte.y - 25.0, tw + kw + 28.0, 37.0), Color(0, 0, 0, 0.55))
	if taste:
		draw_rect(Rect2(x, mitte.y - 18.0, 70.0, 23.0), Color(0.4, 1.0, 0.55, 0.9), false, 1.5)
		_text("Eingabe", Vector2(x + 35.0, mitte.y - 1.0), 15, Color(0.4, 1.0, 0.55), true)
	_text(text, Vector2(x + kw, mitte.y), 19, Color(1, 1, 1, 0.95))


func _draw_erlebnis(vp: Vector2, a: Dictionary) -> void:
	## Fahrgast: Linie und Ziel, nächster Halt mit Entfernung, darunter die Taste zum Aussteigen. Schlüssel siehe erlebnisse.gd, "anzeige"
	if a.is_empty():
		return
	var halt := String(a["halt"])
	var hoch := 124.0 if halt != "" or a["wunsch"] else (88.0 if String(a["linie"]) != "" else 40.0)
	var o := Vector2(vp.x - 424.0, vp.y - 30.0 - hoch)
	draw_rect(Rect2(o, Vector2(400.0, hoch)), Color(0, 0, 0, 0.55))
	if String(a["linie"]) != "":
		var lw := maxf(_font.get_string_size(String(a["linie"]), HORIZONTAL_ALIGNMENT_LEFT, -1, 22).x + 18.0, 44.0)
		draw_rect(Rect2(o + Vector2(14.0, 13.0), Vector2(lw, 31.0)), Color(0.96, 0.80, 0.08))
		draw_string(_font, o + Vector2(14.0 + (lw - _font.get_string_size(String(a["linie"]), HORIZONTAL_ALIGNMENT_LEFT, -1, 22).x) * 0.5, 36.0), String(a["linie"]), HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Color(0.08, 0.08, 0.08))
		_text(_kuerzen(String(a["ziel"]), 20, 356.0 - lw), o + Vector2(lw + 26.0, 35.0), 20, Color(1, 1, 1, 0.95))
	if halt != "":
		var rest := String(a["rest"])
		var rw := _font.get_string_size(rest, HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x
		_text(_kuerzen(halt, 19, 360.0 - rw), o + Vector2(14.0, 70.0), 19, Color(1.0, 0.9, 0.55))
		_text(rest, o + Vector2(386.0 - rw, 70.0), 17, Color(1, 1, 1, 0.8))
	if a["wunsch"]:
		draw_rect(Rect2(o + Vector2(14.0, hoch - 42.0), Vector2(372.0, 28.0)), Color(0.80, 0.10, 0.06, 0.85))
		_text("HALT IN DER STATION" if halt.ends_with("station") else "WAGEN HÄLT", o + Vector2(200.0, hoch - 21.0), 17, Color.WHITE, true)
	else:
		_text(String(a["hinweis"]), o + Vector2(14.0, hoch - 20.0 if hoch > 50.0 else 26.0), 16, Color(0.4, 1.0, 0.55) if String(a["hinweis"]).begins_with("Eingabe: au") else Color(1, 1, 1, 0.75))


func _kuerzen(s: String, gr: int, breit: float) -> String:
	if _font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, gr).x > breit:
		s = s.replace("Straße", "Str.").replace("straße", "str.").replace("Bahnhof", "Bf.").replace("bahnhof", "bf.")
	while s.length() > 4 and _font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, gr).x > breit:
		s = s.left(s.length() - 2).strip_edges() + "."
	return s


func _draw_taxi(vp: Vector2) -> void:
	## Taxi: Kasse und Status oben links, Taxameter bei besetzter Fahrt, Richtungspfeil zum Ziel oben Mitte
	var x0 := 24.0
	var y0 := 52.0
	draw_rect(Rect2(Vector2(x0 - 10.0, y0 - 6.0), Vector2(330.0, 62.0)), Color(0, 0, 0, 0.45))
	_text("TAXI  " + TaxiGame.eur(taxi.money), Vector2(x0, y0 + 16.0), 20, Color(1.0, 0.85, 0.2))
	if taxi.rated > 0:
		_text("★ %.1f" % taxi.rating(), Vector2(x0 + 150.0, y0 + 16.0), 15, Color(1.0, 0.9, 0.5))
	# Tagesziel als schmaler Balken unter der Kasse
	var gf := clampf(taxi.shift_money / TaxiGame.DAY_GOAL, 0.0, 1.0)
	draw_rect(Rect2(Vector2(x0, y0 + 22.0), Vector2(180.0, 3.0)), Color(1, 1, 1, 0.15))
	draw_rect(Rect2(Vector2(x0, y0 + 22.0), Vector2(180.0 * gf, 3.0)), Color(0.3, 1.0, 0.45) if gf >= 1.0 else Color(1.0, 0.85, 0.2))
	_text("%s   (%d Fahrten)" % [taxi.status_line(), taxi.trips], Vector2(x0, y0 + 42.0), 15, Color(1, 1, 1, 0.85))
	if taxi.state == TaxiGame.BESETZT or taxi.state == TaxiGame.AUSSTEIGEN:
		draw_rect(Rect2(Vector2(x0 - 10.0, y0 + 62.0), Vector2(330.0, 44.0)), Color(0.05, 0.05, 0.05, 0.7))
		_text("Taxameter  %s" % TaxiGame.eur(taxi.fare), Vector2(x0, y0 + 92.0), 24, Color(1.0, 0.3, 0.2))
		_text("%.1f km" % taxi.fare_km, Vector2(x0 + 250.0, y0 + 92.0), 15, Color(1, 1, 1, 0.7))
	# Funkaufträge zur Auswahl
	if taxi.mode_taxi and taxi.state == TaxiGame.FREI and not taxi.offers.is_empty() and car and not taxi.on_foot:
		var oy := y0 + 74.0
		draw_rect(Rect2(Vector2(x0 - 10.0, oy - 8.0), Vector2(470.0, 26.0 + 44.0 * float(taxi.offers.size()))), Color(0, 0, 0, 0.5))
		_text("FUNK  –  1/2/3 annehmen (LB+A/X/Y), N andere (LB+B)", Vector2(x0, oy + 8.0), 12, Color(1, 1, 1, 0.6))
		for i in taxi.offers.size():
			var of: Dictionary = taxi.offers[i]
			var dp := int(car.global_position.distance_to(of["pickup"]))
			var yy := oy + 30.0 + 44.0 * float(i)
			var pt: Array = TaxiGame.PTYPES[int(of.get("ptype", 0))]
			_text("%d  %s  →  %s" % [i + 1, String(of["pname"]), String(of["dname"])], Vector2(x0, yy), 16, Color(1.0, 0.9, 0.4))
			var sp := String(of.get("special", ""))
			var tag := String(pt[0]) + ("  ⏱" if float(pt[4]) > 0.0 or sp == "dringend" else "")
			if sp == "fern":
				tag = "FERNFAHRT · " + tag
			elif sp == "dringend":
				tag = "DRINGEND · " + tag
			_text(tag, Vector2(x0 + 330.0, yy + 18.0), 12, Color(1.0, 0.75, 0.4, 0.95) if sp != "" else Color(0.7, 0.9, 1.0, 0.9))
			_text("Anfahrt %s  ·  Fahrt ca. %.1f km  ·  ca. %s" % [("%d m" % dp) if dp < 1000 else ("%.1f km" % (dp / 1000.0)),
				float(of["trip_km"]), TaxiGame.eur(float(of["fare"]))], Vector2(x0 + 18.0, yy + 18.0), 13, Color(1, 1, 1, 0.8))
	# Tankanzeige
	if car:
		var fx := x0 + 200.0
		var ff := clampf(car.fuel_l / PlayerCar.FUEL_CAP, 0.0, 1.0)
		draw_rect(Rect2(Vector2(fx, y0 + 4.0), Vector2(110.0, 12.0)), Color(1, 1, 1, 0.18))
		draw_rect(Rect2(Vector2(fx, y0 + 4.0), Vector2(110.0 * ff, 12.0)), Color(1.0, 0.3, 0.2) if ff < 0.12 else Color(0.85, 0.85, 0.85))
		_text(("Tanken … %.0f l" % car.fuel_l) if taxi.fueling else ("%.0f l" % car.fuel_l), Vector2(fx, y0 + 30.0), 12, Color(1, 1, 1, 0.7))
	var tg := taxi.target()
	if tg != Vector3.ZERO and car:
		var to := tg - car.global_position
		var dist := Vector2(to.x, to.z).length()
		var fwd := -car.global_transform.basis.z
		var ang := atan2(fwd.x * to.z - fwd.z * to.x, fwd.x * to.x + fwd.z * to.z)   # + = Ziel rechts
		var c := Vector2(vp.x * 0.5, 78.0)
		var col := Color(1.0, 0.85, 0.1) if taxi.state != TaxiGame.BESETZT else Color(0.3, 1.0, 0.45)
		var d := Vector2(sin(ang), -cos(ang))
		var n := Vector2(-d.y, d.x)
		draw_circle(c, 30.0, Color(0, 0, 0, 0.45))
		draw_colored_polygon(PackedVector2Array([c + d * 24.0, c - d * 14.0 + n * 13.0, c - d * 6.0, c - d * 14.0 - n * 13.0]), col)
		_text(("%d m" % int(dist)) if dist < 1000.0 else ("%.1f km" % (dist / 1000.0)), c + Vector2(0, 52.0), 18, Color(1, 1, 1, 0.9), true)


func _text(s: String, pos: Vector2, size: int, color: Color, center: bool = false) -> void:
	var w := _font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	var p := pos - Vector2(w * 0.5 if center else 0.0, 0.0)
	draw_string(_font, p + Vector2(1.5, 1.5), s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, Color(0, 0, 0, color.a * 0.6))
	draw_string(_font, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, color)


func _draw_input_test() -> void:
	var pads := Input.get_connected_joypads()
	var y := 90.0
	draw_rect(Rect2(20, 70, 620, 330), Color(0, 0, 0, 0.7))
	_text("EINGABETEST (F1 schließt)  –  verbundene Controller: %d" % pads.size(), Vector2(34, y), 20, Color(1, 0.9, 0.4))
	y += 28.0
	if pads.is_empty():
		var lines := ["Kein Gamepad erkannt." + (" Steam Controller im Desktop-Modus (Steam sendet Tastatur/Maus)." if Controls.steam_controller_desktop_mode() else ""),
			"So geht's: Steam > Spiele > 'Ein Nicht-Steam-Spiel hinzufügen' > 'Dresden' wählen,",
			"dann Rechtsklick auf Dresden > Eigenschaften > Controller > Steam Input aktivieren,",
			"Controller-Layout 'Gamepad' (Vorlage) wählen und das Spiel aus Steam starten.",
			"Notbehelf ohne Steam-Start: RT = Gas, LT = Bremse (Mausklicks), rechtes Trackpad = umsehen."]
		for ln in lines:
			_text(ln, Vector2(34, y), 16, Color(1, 0.6, 0.5))
			y += 22.0
		return
	for id in pads:
		_text("[%d] %s" % [id, Input.get_joy_name(id)], Vector2(34, y), 16, Color.WHITE)
		y += 22.0
		var ax := ""
		for a in 6:
			ax += "A%d:%+.2f  " % [a, Input.get_joy_axis(id, a)]
		_text(ax, Vector2(34, y), 16, Color(0.7, 0.9, 1.0))
		y += 22.0
		var bt := "Gedrückt: "
		for b in 21:
			if Input.is_joy_button_pressed(id, b):
				bt += "%d " % b
		_text(bt, Vector2(34, y), 16, Color(0.7, 1.0, 0.7))
		y += 28.0
	_text("Gas: %.2f  Bremse: %.2f  Lenkung: %+.2f" % [Input.get_action_strength("throttle"), Input.get_action_strength("brake"), Input.get_axis("steer_left", "steer_right")], Vector2(34, y), 18, Color.WHITE)
	y += 26.0
	_text("Erwartet: RT=A5 Gas  LT=A4 Bremse  linker Stick=A0  RB=10 Handbremse  LB=9 zurückschauen  L3=7 Hupe", Vector2(34, y), 14, Color(1, 1, 1, 0.6))
