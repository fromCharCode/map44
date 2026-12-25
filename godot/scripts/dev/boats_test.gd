extends SceneTree
## Entwicklertest ohne Fenster: prüft einen Tag Fahrplan auf Überschneidungen der Schiffe, Tempo und Brückendurchfahrten.
##   godot --headless --path . -s res://scripts/dev/boats_test.gd -- [carola]     carola: mit der Brücke von 1895 rechnen


func _initialize() -> void:
	var b := Boats.new()
	b.carola = b.carola or OS.get_cmdline_user_args().has("carola")
	b.setup(11)
	var pfeiler: Array = []
	if b.carola:
		var c := Boats.CAROLA_ORT
		var u: Vector2 = c["laengs"]
		var q := Vector2(-u.y, u.x)
		for x: float in c["pfeiler"]:
			var m: Vector2 = (c["mitte"] as Vector2) + u * x
			var hx: Vector2 = u * (c["halb"] as Vector2).x
			var hy: Vector2 = q * (c["halb"] as Vector2).y
			pfeiler.append(PackedVector2Array([m + hx + hy, m + hx - hy, m - hx - hy, m - hx + hy]))
	var stoss := {}
	print("Schiffe ", b.boats.size())
	var eng := {}
	var vmax := {}
	var schief := 0
	for q: Dictionary in b.boats:
		for z: Dictionary in q["zuege"]:
			if z.has("v"):
				print("%-9s %s bis %s  %5.1f km/h" % [q["key"], _uhr(z["a"]), _uhr(z["b"]), float(z["v"]) * 3.6])
	for t in range(5 * 3600, 24 * 3600, 6):
		var ps: Array = []
		for q: Dictionary in b.boats:
			var l := b.lage(q, float(t))
			var m := b.lage(q, float(t) + 0.5)
			var p := b.punkt(l["s"], l["n"])
			var ac := b._richtung(l["s"])
			var bug := ac * cos(l["w"]) + Vector2(-ac.y, ac.x) * sin(l["w"])
			ps.append([q, p, bug, l])
			var v := p.distance_to(b.punkt(m["s"], m["n"])) * 2.0
			vmax[q["key"]] = maxf(vmax.get(q["key"], 0.0), v)
			var lm := b.lage(q, float(t) + 6.0)
			var sichtbar := float(l["s"]) > b.karte.x and float(l["s"]) < b.karte.y      # dahinter wendet das Schiff ungesehen
			if sichtbar and (absf(float(lm["s"]) - float(l["s"])) > 45.0 or absf(float(lm["n"]) - float(l["n"])) > 12.0 or absf(angle_difference(l["w"], lm["w"])) > 0.25):
				print("SPRUNG ", q["key"], " ", _uhr(t), " ", l, " ", lm)
			for br: Dictionary in b.bruecken:
				if absf(float(l["s"]) - float(br["s"])) < (20.0 if absf(float(q["heim"]["s"]) - float(br["s"])) < 115.0 else 30.0):
					if float(q["d"]["hoehe"]) > float(br["hoehe"]) and b.klapp(q, l["s"]) < 0.99:
						schief += 1
		for i in ps.size():
			for pf: PackedVector2Array in pfeiler:
				if (ps[i][1] as Vector2).distance_to(pf[0]) < 90.0:
					var a := _abstand(_ecken(ps[i]), pf)
					var k: String = ps[i][0]["key"]
					if not stoss.has(k) or a < float(stoss[k][0]):
						stoss[k] = [a, _uhr(t), ps[i][3]["fest"]]
			for j in range(i + 1, ps.size()):
				if (ps[i][1] as Vector2).distance_to(ps[j][1]) > 90.0:
					continue
				var a := _luft(ps[i], ps[j])
				var k := "%s/%s" % [ps[i][0]["key"], ps[j][0]["key"]]
				var fest: bool = ps[i][3]["fest"] and ps[j][3]["fest"]
				if not eng.has(k) or a < float(eng[k][0]):
					eng[k] = [a, _uhr(t), fest, Vector2(ps[i][3]["s"], ps[i][3]["n"]), Vector2(ps[j][3]["s"], ps[j][3]["n"])]
	for k: String in eng:
		if float(eng[k][0]) < 12.0:
			print("engste Begegnung %-18s %5.1f m um %s%s  %s %s" % [k, eng[k][0], eng[k][1], " (beide fest)" if eng[k][2] else "", eng[k][3], eng[k][4]])
	for k: String in stoss:
		if float(stoss[k][0]) < 15.0:
			print("Brückenpfeiler %-9s %5.1f m um %s%s" % [k, stoss[k][0], stoss[k][1], " (liegt)" if stoss[k][2] else ""])
	print("Schornstein nicht umgelegt: ", schief, "  Höchstfahrt m/s ", vmax)
	b.free()
	quit()


static func _uhr(t: float) -> String:
	return "%02d:%02d:%02d" % [int(t / 3600.0), int(t / 60.0) % 60, int(t) % 60]


static func _ecken(p: Array) -> PackedVector2Array:
	var d: Dictionary = p[0]["d"]
	var l := float(d["laenge"]) * 0.5
	var h := float(d["rumpfbreite"]) * 0.5
	var q := Vector2(-(p[2] as Vector2).y, (p[2] as Vector2).x)
	var c: Vector2 = p[1]
	var v: Vector2 = p[2]
	var o := PackedVector2Array([c + v * l, c + v * (l - 9.0) + q * h, c - v * l + q * h * 0.7, c - v * l - q * h * 0.7, c + v * (l - 9.0) - q * h])
	if d["rad"] != null:
		var r := l - float(d["rad"][0])
		var w := float(d["breite"]) * 0.5
		o = PackedVector2Array([c + v * l, c + v * (r + 5.0) + q * w, c + v * (r - 5.0) + q * w, c - v * l, c + v * (r - 5.0) - q * w, c + v * (r + 5.0) - q * w])
	return o


static func _luft(a: Array, b: Array) -> float:
	return _abstand(_ecken(a), _ecken(b))


static func _abstand(p: PackedVector2Array, q: PackedVector2Array) -> float:
	if not Geometry2D.intersect_polygons(p, q).is_empty():
		return -1.0
	var m := 1e9
	for i in p.size():
		for j in q.size():
			var r := Geometry2D.get_closest_points_between_segments(p[i], p[(i + 1) % p.size()], q[j], q[(j + 1) % q.size()])
			m = minf(m, r[0].distance_to(r[1]))
	return m
