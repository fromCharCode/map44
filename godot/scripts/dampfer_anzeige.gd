class_name DampferAnzeige
extends Control
## Anzeige an Bord, unten in der Mitte: Name, nächster Halt und Ankunft, am Ruder Maschinentelegraf, Ruderlage und Fahrt.
## Darüber, was die Eingabetaste gerade tut. Gezeichnet wird nur, wenn sich ein Wert ändert.

const HELL := Color(1, 1, 1, 0.92)
const MATT := Color(1, 1, 1, 0.62)
const GRUEN := Color(0.4, 1.0, 0.55)
const GELB := Color(1.0, 0.85, 0.2)

var dampfer: Dampfer
var _stand: Array = []
var _schrift: Font


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_schrift = ThemeDB.fallback_font


func _process(_delta: float) -> void:
	var s := _werte()
	if s != _stand:
		_stand = s
		visible = not s.is_empty()
		queue_redraw()


## [Titel, Zeile, Hinweis, Taste möglich, Telegraf Befehl, Antwort, Ruder in %, Fahrt in 0,1 km/h, Warnung]
func _werte() -> Array:
	var d := dampfer
	if d.main.paused_menu:
		return []
	if d.zustand == Dampfer.LAND:
		var a: Dictionary = d._angebot
		return ["", "", String(a["text"]), true] if a.has("text") and not d.main.hud.can_enter else []
	var titel := String(d.b["d"]["name"])
	var hin := String(d.aktion.get("text", ""))
	var kann := d.aktion.has("tun")
	if d.zustand == Dampfer.STEUER:
		var f := d.fahrt
		var warn := ""
		if d._anker.has("grund"):
			warn = d._anker["grund"]
		else:
			var br := f.bruecke_voraus()
			if not br.is_empty() and float(br["weit"]) < 500.0:
				warn = "%s in %d m" % [br["name"], maxi(int(float(br["weit"]) / 10.0) * 10, 0)]
				if DampferFahrt.zu_hoch(d.b["d"], br):
					warn += ": zu niedrig für dieses Schiff, wenden"
				elif float(br["weit"]) < 260.0:
					var ab := f.n - float(br["mitte"])
					if absf(ab) > float(br["halb"]) * 0.55:
						# n wächst zum linken Ufer; stromauf gefahren liegt das links
						var links := (ab < 0.0) == (cos(float(d.b["jetzt"]["w"])) > 0.0)
						warn += ": weiter nach %s halten" % ("Backbord" if links else "Steuerbord")
		return [titel, "", hin, kann, f.stufe, f.antwort, int(round(f.ruder * 20.0)) * 5, int(round(f.grund.length() * 36.0)) if not d.b["jetzt"]["fest"] else 0, warn]
	var h := d.naechster()
	var z := "Unterwegs"
	if bool(d.b["jetzt"]["fest"]):
		z = "Am Anleger, heute keine Fahrt mehr nach Plan"
		if d.b.has("eigen"):
			z = "Am Anleger"
		elif h.has("ab"):
			z = "Abfahrt %s nach %s, Ankunft %s" % [Dampfer.uhr(h["ab"]), Dampfer.halt_name(h["halt"]), Dampfer.uhr(h["an"])]
	elif not h.is_empty():
		var rest := maxf(float(h["an"]) - d.boats.tageszeit(), 0.0)
		z = "Nächster Halt %s, Ankunft %s (in %d min)" % [Dampfer.halt_name(h["halt"]), Dampfer.uhr(h["an"]), int(ceil(rest / 60.0))]
	return [titel, z, hin, kann]


func _draw() -> void:
	if _stand.is_empty():
		return
	var m := Vector2(size.x * 0.5, size.y - 92.0)      # darunter blendet das HUD Straßen- und Brückennamen ein
	var hinweis := String(_stand[2])
	if String(_stand[0]) == "":
		_taste(hinweis, m - Vector2(0, 60.0), true)
		return
	if _stand.size() == 4:
		var b := maxf(_breite(String(_stand[1]), 18), _breite(String(_stand[0]), 22)) + 44.0
		draw_rect(Rect2(m + Vector2(-b * 0.5, -50.0), Vector2(b, 66.0)), Color(0, 0, 0, 0.45))
		_text(String(_stand[0]), m + Vector2(0, -24.0), 22, GELB)
		_text(String(_stand[1]), m + Vector2(0, 4.0), 18, HELL)
		if hinweis != "":
			_taste(hinweis, m - Vector2(0, 74.0), _stand[3])
		return
	# Am Ruder: Telegraf links, Ruderlage in der Mitte, Fahrt rechts
	draw_rect(Rect2(m + Vector2(-330.0, -86.0), Vector2(660.0, 102.0)), Color(0, 0, 0, 0.48))
	_text(String(_stand[0]), m + Vector2(0, -62.0), 18, GELB)
	var o := m + Vector2(-312.0, -44.0)
	for i in DampferFahrt.STUFEN.size():
		var r := Rect2(o + Vector2(i * 30.0, 0.0), Vector2(27.0, 24.0))
		var farbe := Color(1, 1, 1, 0.12)
		if i == int(_stand[4]):
			farbe = GELB
		draw_rect(r, farbe)
		if i == int(_stand[5]):
			draw_rect(r.grow(2.0), GRUEN, false, 2.0)
		draw_string(_schrift, r.position + Vector2(0, 17.0), ["V", "H", "L", "0", "L", "H", "V"][i], HORIZONTAL_ALIGNMENT_CENTER, 27.0, 15, Color(0, 0, 0, 0.9) if i == int(_stand[4]) else HELL)
	_text("Zurück", o + Vector2(28.0, 42.0), 13, MATT)
	_text("Voraus", o + Vector2(180.0, 42.0), 13, MATT)
	_text(DampferFahrt.STUFEN[int(_stand[4])], o + Vector2(104.0, -8.0), 15, HELL)
	var c := m + Vector2(30.0, -32.0)
	draw_rect(Rect2(c + Vector2(-90.0, -3.0), Vector2(180.0, 6.0)), Color(1, 1, 1, 0.2))
	draw_rect(Rect2(c + Vector2(-1.0, -9.0), Vector2(2.0, 18.0)), MATT)
	draw_rect(Rect2(c + Vector2(float(_stand[6]) * 0.9 - 4.0, -10.0), Vector2(8.0, 20.0)), GELB)
	_text("Ruder", c + Vector2(0, 30.0), 13, MATT)
	_text("%.1f km/h" % (float(_stand[7]) * 0.1), m + Vector2(240.0, -24.0), 26, HELL)
	_text("über Grund", m + Vector2(240.0, -2.0), 13, MATT)
	if hinweis != "":
		_taste(hinweis, m - Vector2(0, 110.0), _stand[3])
	if String(_stand[8]) != "":
		var w := _breite(String(_stand[8]), 18) + 28.0
		draw_rect(Rect2(m + Vector2(-w * 0.5, -172.0), Vector2(w, 28.0)), Color(0, 0, 0, 0.45))
		_text(String(_stand[8]), m + Vector2(0, -152.0), 18, GELB)


func _taste(t: String, p: Vector2, kann: bool) -> void:
	var s := ("Eingabe: " + t) if kann else t
	var w := _breite(s, 19) + 32.0
	draw_rect(Rect2(p + Vector2(-w * 0.5, -20.0), Vector2(w, 30.0)), Color(0, 0, 0, 0.5))
	_text(s, p + Vector2(0, 2.0), 19, GRUEN if kann else MATT)


func _breite(t: String, g: int) -> float:
	return _schrift.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, g).x


func _text(t: String, p: Vector2, g: int, f: Color) -> void:
	var q := p - Vector2(_breite(t, g) * 0.5, 0.0)
	draw_string(_schrift, q + Vector2(1.5, 1.5), t, HORIZONTAL_ALIGNMENT_LEFT, -1, g, Color(0, 0, 0, f.a * 0.6))
	draw_string(_schrift, q, t, HORIZONTAL_ALIGNMENT_LEFT, -1, g, f)
