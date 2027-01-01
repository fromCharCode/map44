class_name FacadeTowers
extends RefCounted
## Hochhäuser mit eigener Fassadengliederung nach Fotos: Loggien als echte Nischen in der Wand, Betonraster, Bürobänder.
## Das allgemeine Fensterraster gab ihnen gleichmäßige Lochfassaden, an 45 m hohen Häusern fällt das über die halbe Stadt auf.

## sides: Fassaden von a nach b in Laufrichtung der Hauswand (außen liegt rechts der Kartenrichtung wie bei allen Wänden)
## axes: Achsen von a nach b als [Art, Breite]; der Rest der Länge verteilt sich als Wandpfeiler dazwischen
##   L Loggia, W Fenster, F Farbfeld zwischen den Fenstern, G Treppenhausverglasung über die ganze Höhe,
##   R Rasterfeld mit Brüstung und farbigem Lüftungsflügel, B Bürofeld zwischen Lisenen, . geschlossene Wand
## fh Geschosshöhe, y0 erster Fußboden über der Bezugshöhe, rows Geschosse, panel Farben der Brüstungen, entry [Seite, Achse] des Eingangs
## eaves: Ausladung der Traufplatte, crown: ihre Oberkante über dem Kartennull. Nicht aus p["h"]: Der Aufzugskopf wird zuerst gebaut, die
##   Platte schwebte dann 3,5 m über der Wand
## split: Brüstungen aus zwei verschiedenfarbigen Tafeln; rest: übrige Seiten behalten das allgemeine Fensterraster (kein Foto)
const PH := [["L", 3.0], ["W", 1.45], ["W", 1.45], ["W", 1.45], ["L", 3.0]]
const TOWERS := {
	# Studentenwohnheim Gret-Palucca-Straße 11: Betonraster aus acht Feldern, dunkle Brüstungen, grüne Lüftungsflügel, Giebel geschlossen
	"DESNATPU1000JLh0": {"fh": 2.82, "y0": 0.9, "rows": 17, "frame": Color(0.80, 0.80, 0.77), "panel": [Color(0.25, 0.26, 0.29)],
		"accent": [Color(0.55, 0.64, 0.16), Color(0.36, 0.45, 0.18), Color(0.20, 0.30, 0.18), Color(0.62, 0.68, 0.62)], "entry": [0, 4],
		"sides": [
			{"a": Vector2(1011.93, 1388.49), "b": Vector2(1001.92, 1415.38), "axes": [["R", 3.42], ["R", 3.42], ["R", 3.42], ["R", 3.42], ["R", 3.42], ["R", 3.42], ["R", 3.42], ["R", 3.42]]},
			{"a": Vector2(983.91, 1408.67), "b": Vector2(993.93, 1381.78), "axes": [["R", 3.42], ["R", 3.42], ["R", 3.42], ["R", 3.42], ["R", 3.42], ["R", 3.42], ["R", 3.42], ["R", 3.42]]}]},
	# Punkthochhaus Holbeinstraße 58: weiß, Brüstungen aus gelbgrünen und grauen Tafeln, Südseite mit Doppelloggia in der Mitte
	"DESNATPU1000CmvG": {"fh": 2.8, "y0": 0.7, "rows": 15, "frame": Color(0.84, 0.84, 0.81), "split": true,
		"panel": [Color(0.64, 0.71, 0.29), Color(0.60, 0.60, 0.62), Color(0.64, 0.71, 0.29), Color(0.55, 0.72, 0.38)], "entry": [0, 2],
		"sides": [
			{"a": Vector2(2735.30, 181.69), "b": Vector2(2730.01, 199.71), "axes": PH},
			{"a": Vector2(2711.82, 194.37), "b": Vector2(2717.10, 176.35), "axes": PH},
			{"a": Vector2(2727.22, 209.20), "b": Vector2(2709.03, 203.86), "axes": [["L", 3.3], ["W", 1.45], ["L", 3.3], ["L", 3.3], ["W", 1.45], ["L", 3.3]]}]},
	# Elfgeschosser Cranachstraße: weiße Bänder, orangefarbene Felder zwischen den Fenstern, verglaster Treppenturm zur Straße
	"DESNATPU1000G8xG": {"fh": 2.68, "y0": 0.6, "rows": 11, "frame": Color(0.84, 0.84, 0.81), "panel": [Color(0.83, 0.55, 0.20)], "entry": [2, 1], "rest": true,
		"sides": [
			{"a": Vector2(2628.99, 186.96), "b": Vector2(2626.23, 196.16), "axes": [[".", 0.9], ["F", 0.9], ["W", 2.4], ["F", 1.7], ["W", 2.4], ["F", 0.5], [".", 0.8]]},
			{"a": Vector2(2624.61, 201.58), "b": Vector2(2621.97, 210.38), "axes": [[".", 0.5], ["F", 0.5], ["W", 2.4], ["F", 1.7], ["W", 2.4], ["F", 0.9], [".", 0.79]]},
			{"a": Vector2(2631.08, 198.07), "b": Vector2(2629.73, 202.68), "axes": [[".", 0.5], ["G", 3.7], [".", 0.6]], "extra": 1}]},
	# Punkthochhaus Rottwerndorfer Straße 3: blassgrüne Brüstungen, an der Zugangsseite altrosa
	"DESNATPU1000EIaQ": {"fh": 2.8, "y0": 0.7, "rows": 15, "frame": Color(0.86, 0.86, 0.82), "panel": [Color(0.70, 0.76, 0.66)], "entry": [0, 2],
		"sides": [
			{"a": Vector2(6133.26, 4177.66), "b": Vector2(6124.73, 4194.00), "axes": PH, "panel": [Color(0.66, 0.47, 0.45)]},
			{"a": Vector2(6108.07, 4185.24), "b": Vector2(6116.56, 4168.97), "axes": PH},
			{"a": Vector2(6120.08, 4202.92), "b": Vector2(6103.43, 4194.23), "axes": PH}]},
	# Bürohochhaus Breitscheidstraße 48 (1963, 2019 saniert): zwölf Geschosse, schmale helle Lisenen, dunkelbraune Brüstungen
	"DESNATPU1000HDa1": {"fh": 3.36, "y0": 0.6, "rows": 12, "frame": Color(0.80, 0.80, 0.78), "panel": [Color(0.27, 0.24, 0.22)], "eaves": 0.55, "crown": 45.84, "entry": [1, 5],
		"sides": [
			{"a": Vector2(5562.64, 4172.17), "b": Vector2(5535.99, 4199.23), "axes": [["B", 2.34], ["B", 2.34], ["B", 2.34], ["B", 2.34], ["B", 2.34], ["B", 2.34],
				["B", 2.34], ["B", 2.34], ["B", 2.34], ["B", 2.34], ["B", 2.34], ["B", 2.34], ["B", 2.34], ["B", 2.34], ["B", 2.34], ["B", 2.34]]},
			{"a": Vector2(5539.64, 4177.45), "b": Vector2(5553.62, 4163.30), "axes": [["B", 2.32], ["B", 2.32], ["B", 2.32], ["B", 2.32], ["B", 2.32], ["B", 2.32], ["B", 2.32], ["B", 2.32]]},
			{"a": Vector2(5526.96, 4190.28), "b": Vector2(5533.40, 4183.76), "axes": [["B", 2.2], ["B", 2.2], ["B", 2.2], ["B", 2.2]]}]},
}
const DEEP := 1.30                       # m, Tiefe der Loggien
const LOW := 28.0                        # niedrigere Teile desselben Hauses (Sockelbauten) behalten die gewöhnliche Fassade


static func of(b: Dictionary) -> Dictionary:
	return TOWERS.get(str(b.get("gid", "")), PostplatzFreiberger.TUERME.get(str(b.get("gid", "")), {})) if float(b["eave"]) > LOW else {}


static func mark(b: Dictionary, p: Dictionary, runs: Array) -> void:
	## Das allgemeine Raster abschalten, alle Fenster kommen von hier
	if of(b).is_empty():
		return
	var t := of(b)
	p["nodoor"] = true
	for run: Dictionary in runs:
		for s: Dictionary in run["segs"]:
			if t.get("rest", false) and float(b["eave"]) < 32.0 and not _near(t, s):
				continue
			s["nowin"] = true


static func _near(t: Dictionary, s: Dictionary) -> bool:
	## Liegt dieses Wandstück auf einer der beschriebenen Seiten?
	var mid := ((s["a"] as Vector2) + (s["b"] as Vector2)) * 0.5
	for side: Dictionary in t["sides"]:
		if Geometry2D.get_closest_point_to_segment(mid, side["a"], side["b"]).distance_to(mid) < 0.5:
			return true
	return false


static func _line(side: Dictionary) -> Array:
	## [Laufrichtung, Außennormale, Länge]
	var a: Vector2 = side["a"]
	var d: Vector2 = (side["b"] as Vector2) - a
	var e := d.normalized()
	return [e, Vector2(e.y, -e.x), d.length()]


static func _axes(side: Dictionary) -> Array:
	## Achsen mit Lage: [Art, linke Kante, Breite]
	var ln: float = _line(side)[2]
	var sum := 0.0
	for x: Array in side["axes"]:
		sum += float(x[1])
	var gap := maxf((ln - sum) / float((side["axes"] as Array).size() + 1), 0.0)
	var res: Array = []
	var at := gap
	for x: Array in side["axes"]:
		res.append([x[0], at, x[1]])
		at += float(x[1]) + gap
	return res


static func holes(bld: Buildings, b: Dictionary, p: Dictionary, s: Dictionary) -> Array:
	## Öffnungen der Loggien in diesem Wandstück, Form wie Buildings._openings: [Anfang, Ende, Oberkante]; das vierte Feld
	## heißt: ohne Gewände
	var t := of(b)
	var res: Array = []
	if t.is_empty() or s["hid"]:
		return res
	var a: Vector2 = s["a"]
	var ln: float = s["ln"]
	for side: Dictionary in t["sides"]:
		var l := _line(side)
		var rel := a - (side["a"] as Vector2)
		var dir := (s["e"] as Vector2).dot(l[0])
		if absf(dir) < 0.99 or absf(rel.dot(l[1])) > 0.45:
			continue
		var off := rel.dot(l[0])
		for x: Array in _axes(side):
			if x[0] != "L":
				continue
			var q0 := clampf((float(x[1]) - off) * dir / ln, 0.0, 1.0)
			var q1 := clampf((float(x[1]) + float(x[2]) - off) * dir / ln, 0.0, 1.0)
			if absf(q1 - q0) * ln > 0.05:
				res.append([minf(q0, q1), maxf(q0, q1), _floor(bld, b, p) + float(t["y0"]) + float(t["fh"]) * float(t["rows"]) - 0.12, true])
	return res


static func build(bld: Buildings, walls: Buildings.Surf, b: Dictionary, p: Dictionary, keys: Array) -> void:
	## Einmal je Haus, beim ersten hohen Teil
	var t := of(b)
	if t.is_empty() or bld._towers.has(b["gid"]):
		return
	bld._towers[b["gid"]] = true
	var net := FacadeSigns.Net.new()
	var y0 := _floor(bld, b, p) + float(t["y0"])
	for si in (t["sides"] as Array).size():
		var side: Dictionary = t["sides"][si]
		var l := _line(side)
		var e: Vector2 = l[0]
		var nrm := Vector3((l[1] as Vector2).x, 0.0, (l[1] as Vector2).y)
		var f := Face.new()
		f.net = net
		f.o = Vector3((side["a"] as Vector2).x, 0.0, (side["a"] as Vector2).y)
		f.b = Basis(Vector3(e.x, 0.0, e.y), Vector3.UP, nrm)
		f.seg = {"a": side["a"], "b": side["b"], "e": e, "nrm": nrm, "ln": l[2], "opp": 0.35}
		var panels: Array = side.get("panel", t["panel"])
		var axes := _axes(side)
		for ai in axes.size():
			var x: Array = axes[ai]
			var entry: bool = (t["entry"] as Array)[0] == si and (t["entry"] as Array)[1] == ai
			match String(x[0]):
				"L":
					_loggia(bld, walls, p, keys, f, t, panels, x, y0, ai)
				"W":
					_windows(bld, walls, p, keys, f, t, x, y0, ai, entry)
				"F":
					for r in int(t["rows"]):
						var y := y0 + float(t["fh"]) * float(r) + 0.86
						f.net.quad(f.at(x[1], y, 0.03), f.at(float(x[1]) + float(x[2]), y, 0.03), f.at(float(x[1]) + float(x[2]), y + 1.38, 0.03), f.at(x[1], y + 1.38, 0.03),
							f.b.z, _solid(panels[(r + ai) % panels.size()]), Vector2(0.55, 0.0))
				"G":
					_stairs(bld, walls, p, keys, f, t, x, y0, int(side.get("extra", 0)), entry)
				"R":
					_raster(bld, walls, p, keys, f, t, panels, x, y0, ai, entry)
				"B":
					_office(bld, walls, p, keys, f, t, panels, x, y0, ai, entry)
		if String(axes[0][0]) == "R" or String(axes[0][0]) == "B":
			_grid(f, t, axes, y0, String(axes[0][0]) == "B")
		if t.has("eaves"):
			f.block(-0.2, float(l[2]) + 0.2, float(t["crown"]) - 0.28, float(t["crown"]) + 0.05, float(t["eaves"]), t["frame"])
	# Eigenes Netz ohne Sichtweite und mit Schatten: Loggien und Raster prägen das Haus auch aus 1 km
	var mi := MeshInstance3D.new()
	mi.mesh = FacadeSigns.mesh_of(net)
	bld.add_child(mi)


static func _floor(bld: Buildings, b: Dictionary, p: Dictionary) -> float:
	## Eine Bezugshöhe für alle Bauteile, die Teile der Vermessung weichen um bis zu 20 cm voneinander ab
	var key := str(b["gid"]) + "/y"
	if not bld._towers.has(key):
		bld._towers[key] = float(p["gref"])
	return bld._towers[key]


class Face:
	## Eine Fassadenseite: x entlang der Wand, y absolute Höhe, z nach außen
	var net: FacadeSigns.Net
	var o: Vector3
	var b: Basis
	var seg: Dictionary

	func at(x: float, y: float, z: float) -> Vector3:
		return o + b * Vector3(x, y, z)

	func block(x0: float, x1: float, y0: float, y1: float, z1: float, c: Color, z0 := 0.0) -> void:
		## Körper vor der Wand, die Rückseite bleibt offen
		var m := Vector2(0.85, 0.0)
		net.quad(at(x0, y0, z1), at(x1, y0, z1), at(x1, y1, z1), at(x0, y1, z1), b.z, c, m)
		net.quad(at(x0, y1, z0), at(x1, y1, z0), at(x1, y1, z1), at(x0, y1, z1), Vector3.UP, c, m)
		net.quad(at(x0, y0, z0), at(x1, y0, z0), at(x1, y0, z1), at(x0, y0, z1), Vector3.DOWN, c, m)
		net.quad(at(x0, y0, z0), at(x0, y1, z0), at(x0, y1, z1), at(x0, y0, z1), -b.x, c, m)
		net.quad(at(x1, y0, z0), at(x1, y1, z0), at(x1, y1, z1), at(x1, y0, z1), b.x, c, m)

	func back(depth: float) -> Dictionary:
		## Wandstück für Fenster an der Rückwand einer Nische
		var q := seg.duplicate()
		var d := Vector2(b.z.x, b.z.z) * depth
		q["a"] = (seg["a"] as Vector2) - d
		q["b"] = (seg["b"] as Vector2) - d
		return q


static func _solid(c: Color) -> Color:
	return Color(c.r, c.g, c.b, 0.0)          # Alpha = Leuchtkraft bei Nacht (facade_sign.gdshader)


static func _glass(bld: Buildings, walls: Buildings.Surf, p: Dictionary, keys: Array, s: Dictionary, x: float, y: float, w: float, h: float, wings: int, room: int) -> void:
	var k3: Vector4 = keys[3]
	k3.w = float(FacadeRelief.shape_code(0, -1, -1, -1, wings))
	bld._window_quad(walls, keys[0], p, keys[2], k3, s, x, y, w, h, 0.02, room)


static func _loggia(bld: Buildings, walls: Buildings.Surf, p: Dictionary, keys: Array, f: Face, t: Dictionary, panels: Array, x: Array, y0: float, ai: int) -> void:
	var x0: float = x[1]
	var x1 := x0 + float(x[2])
	var fh: float = t["fh"]
	var rows: int = t["rows"]
	var top := y0 + fh * float(rows) - 0.12
	var wall := _solid((p["wall"] as Color))
	var inner := _solid((p["wall"] as Color).darkened(0.06))
	var m := Vector2(0.9, 0.0)
	# Nische über alle Geschosse: Rückwand und Seiten in einem Stück
	f.net.quad(f.at(x0, y0, -DEEP), f.at(x1, y0, -DEEP), f.at(x1, top, -DEEP), f.at(x0, top, -DEEP), f.b.z, inner, m)
	f.net.quad(f.at(x0, y0, 0.0), f.at(x0, y0, -DEEP), f.at(x0, top, -DEEP), f.at(x0, top, 0.0), f.b.x, inner, m)
	f.net.quad(f.at(x1, y0, 0.0), f.at(x1, y0, -DEEP), f.at(x1, top, -DEEP), f.at(x1, top, 0.0), -f.b.x, inner, m)
	f.net.quad(f.at(x0, top, 0.0), f.at(x1, top, 0.0), f.at(x1, top, -DEEP), f.at(x0, top, -DEEP), Vector3.DOWN, inner, m)
	# Niemand läuft durch die Öffnung ins Haus
	if walls.collide:
		walls.faces.append_array([f.at(x0, y0 - 2.5, 0.0), f.at(x1, y0 - 2.5, 0.0), f.at(x1, top, 0.0), f.at(x0, y0 - 2.5, 0.0), f.at(x1, top, 0.0), f.at(x0, top, 0.0)])
	# Unter der ersten Loggia ist die Wand wieder geschlossen
	f.net.quad(f.at(x0, y0 - 2.5, 0.0), f.at(x1, y0 - 2.5, 0.0), f.at(x1, y0, 0.0), f.at(x0, y0, 0.0), f.b.z, wall, m)
	var s := f.back(DEEP)
	var mid := (x0 + x1) * 0.5
	var side := 1.0 if ai == 0 else -1.0
	for r in rows:
		var y := y0 + fh * float(r)
		f.block(x0, x1, y - 0.16, y, 0.0, _solid(t["frame"]), -DEEP)
		var c: Color = panels[(r + ai) % panels.size()]
		if t.get("split", false):
			# Zwei Tafeln je Brüstung, breite Tafel wechselt die Seite und meist die Farbe
			var lot := Buildings._h11(float(r) * 5.3 + float(ai) * 17.9 + float(f.seg["ln"]))
			var cut := lerpf(x0, x1, 0.62 if ai % 2 == 0 else 0.38)
			c = panels[int(lot * float(panels.size())) % panels.size()]
			f.block(x0 - 0.04, cut, y - 0.10, y + 0.94, 0.07, _solid(c), -0.02)
			f.block(cut, x1 + 0.04, y - 0.10, y + 0.94, 0.07, _solid(panels[(int(lot * float(panels.size())) + (1 if lot * 7.0 - floorf(lot * 7.0) < 0.75 else 0)) % panels.size()]), -0.02)
		else:
			f.block(x0 - 0.04, x1 + 0.04, y - 0.10, y + 0.94, 0.07, _solid(c), -0.02)
		f.net.quad(f.at(x0, y, -0.02), f.at(x1, y, -0.02), f.at(x1, y + 0.94, -0.02), f.at(x0, y + 0.94, -0.02), -f.b.z, _solid(c), m)
		# Balkontür und Wohnzimmerfenster nebeneinander
		_glass(bld, walls, p, keys, s, mid - side * float(x[2]) * 0.28, y + 0.06, 0.82, 2.12, 0, r * 5 + ai)
		_glass(bld, walls, p, keys, s, mid + side * float(x[2]) * 0.17, y + 0.82, 1.62, 1.36, 2, r * 5 + ai)


static func _windows(bld: Buildings, walls: Buildings.Surf, p: Dictionary, keys: Array, f: Face, t: Dictionary, x: Array, y0: float, ai: int, entry: bool) -> void:
	var mid := float(x[1]) + float(x[2]) * 0.5
	for r in int(t["rows"]):
		var y := y0 + float(t["fh"]) * float(r)
		if entry and r == 0:
			_entrance(bld, walls, p, keys, f, t, mid, y0)
			continue
		_glass(bld, walls, p, keys, f.seg, mid, y + 0.86, x[2], 1.38, 5, r * 7 + ai * 3)
		f.block(mid - float(x[2]) * 0.5 - 0.05, mid + float(x[2]) * 0.5 + 0.05, y + 0.80, y + 0.85, 0.09, _solid(t["frame"]))


static func _stairs(bld: Buildings, walls: Buildings.Surf, p: Dictionary, keys: Array, f: Face, t: Dictionary, x: Array, y0: float, extra: int, entry: bool) -> void:
	## Glashaut vor dem Treppenhaus: je Geschoss eine Scheibenreihe, Pfosten und Riegel davor
	var x0: float = x[1]
	var w: float = x[2]
	var fh: float = t["fh"]
	var rows := int(t["rows"]) + extra
	var c := _solid(Color(0.66, 0.69, 0.72))
	for r in rows:
		var y := y0 + fh * float(r)
		if entry and r == 0:
			_entrance(bld, walls, p, keys, f, t, x0 + w * 0.5, y0)
			continue
		_glass(bld, walls, p, keys, f.seg, x0 + w * 0.5, y + 0.04, w - 0.06, fh - 0.08, 0, 11)
		f.block(x0, x0 + w, y - 0.04, y + 0.04, 0.10, c)
		f.block(x0, x0 + w, y + fh * 0.5 - 0.025, y + fh * 0.5 + 0.025, 0.08, c)
	for k in 5:
		var at := x0 + w * float(k) / 4.0
		f.block(at - 0.035, at + 0.035, y0 + fh, y0 + fh * float(rows), 0.10, c)


static func _raster(bld: Buildings, walls: Buildings.Surf, p: Dictionary, keys: Array, f: Face, t: Dictionary, panels: Array, x: Array, y0: float, ai: int, entry: bool) -> void:
	var x0: float = x[1]
	var w: float = x[2]
	var fh: float = t["fh"]
	var acc: Array = t["accent"]
	for r in int(t["rows"]):
		var y := y0 + fh * float(r)
		if entry and r == 0:
			_entrance(bld, walls, p, keys, f, t, x0 + w * 0.5, y0)
			continue
		f.net.quad(f.at(x0, y, 0.03), f.at(x0 + w, y, 0.03), f.at(x0 + w, y + fh, 0.03), f.at(x0, y + fh, 0.03), f.b.z, _solid(panels[(ai + r) % panels.size()]), Vector2(0.5, 0.0))
		# Der schmale Flügel sitzt je Geschoss versetzt, links und rechts davon Glas
		var lot := Buildings._h11(float(r) * 3.7 + float(ai) * 11.3 + float(f.seg["ln"]))
		var vx := x0 + w * (0.30 if ai % 2 == 0 else 0.52)
		_glass(bld, walls, p, keys, f.seg, (x0 + 0.08 + vx - 0.34) * 0.5, y + 0.92, vx - 0.34 - x0 - 0.10, 1.40, 0, r * 5 + ai * 3)
		_glass(bld, walls, p, keys, f.seg, (vx + 0.34 + x0 + w - 0.08) * 0.5, y + 0.92, x0 + w - 0.10 - vx - 0.34, 1.40, 0, r * 5 + ai * 3 + 1)
		f.block(vx - 0.32, vx + 0.32, y + 0.52, y + 2.42, 0.10, _solid(Color(0.84, 0.84, 0.82)), 0.03)
		f.block(vx - 0.24, vx + 0.24, y + 0.60, y + 2.34, 0.12, _solid(acc[int(lot * float(acc.size())) % acc.size()]), 0.09)


static func _office(bld: Buildings, walls: Buildings.Surf, p: Dictionary, keys: Array, f: Face, t: Dictionary, panels: Array, x: Array, y0: float, ai: int, entry: bool) -> void:
	var x0: float = x[1]
	var w: float = x[2]
	var fh: float = t["fh"]
	for r in int(t["rows"]):
		var y := y0 + fh * float(r)
		if entry and r == 0:
			_entrance(bld, walls, p, keys, f, t, x0 + w * 0.5, y0)
			continue
		var sill := 0.10 if r == 0 else 1.02
		if r > 0:
			f.net.quad(f.at(x0, y, 0.05), f.at(x0 + w, y, 0.05), f.at(x0 + w, y + sill - 0.05, 0.05), f.at(x0, y + sill - 0.05, 0.05), f.b.z, _solid(panels[r % panels.size()]), Vector2(0.45, 0.0))
		_glass(bld, walls, p, keys, f.seg, x0 + w * 0.5, y + sill, w - 0.16, fh - sill - 0.22, 2, r * 5 + int(float(ai) * 0.5))


static func _grid(f: Face, t: Dictionary, axes: Array, y0: float, office: bool) -> void:
	## Tragraster vor den Feldern: Pfeiler über die ganze Höhe, Geschossbänder dazwischen
	var c := _solid(t["frame"])
	var fh: float = t["fh"]
	var rows: int = t["rows"]
	var top := y0 + fh * float(rows)
	var out := 0.24 if office else 0.20
	var wide := 0.18 if office else 0.24
	for i in axes.size() + 1:
		var x := float(axes[i][1]) if i < axes.size() else float(axes[-1][1]) + float(axes[-1][2])
		f.block(x - wide * 0.5, x + wide * 0.5, y0 - 0.3, top, out, c)
	var x0 := float(axes[0][1])
	var x1 := float(axes[-1][1]) + float(axes[-1][2])
	for r in rows + 1:
		var y := y0 + fh * float(r)
		f.block(x0, x1, y - 0.13, y + 0.07, 0.10 if office else 0.17, c)


static func _entrance(bld: Buildings, walls: Buildings.Surf, p: Dictionary, keys: Array, f: Face, t: Dictionary, mid: float, y0: float) -> void:
	## Hauseingang: verglaste Doppeltür, Stufen bis unter das Gelände, Vordach
	var c := _solid(t["frame"])
	_glass(bld, walls, p, keys, f.seg, mid, y0 + 0.04, 2.0, 2.25, 2, 7)
	for k in 4:
		f.block(mid - 1.5, mid + 1.5, y0 - 1.6, y0 - 0.17 * float(k), 1.2 + 0.30 * float(k), _solid(Color(0.52, 0.51, 0.49)))
	f.block(mid - 1.9, mid + 1.9, y0 + 2.45, y0 + 2.62, 1.7, c)
	for sg: float in [-1.0, 1.0]:
		f.block(mid + sg * 1.06 - 0.05, mid + sg * 1.06 + 0.05, y0, y0 + 2.4, 0.08, _solid(Color(0.30, 0.31, 0.33)))
