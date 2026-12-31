class_name FacadeSigns
extends RefCounted
## Ladenschilder, Ausleger, Markisen und Praxisschilder. Früher hingen über jedem Laden dieselben hellen Buchstaben mit schwarzem Rand,
## auf hellem Putz kaum zu lesen. Jetzt hat jeder Laden seine Bauart, und der Ton richtet sich nach der Wand dahinter.
## Praxen und Kanzleien bekommen statt eines Schaufensters ein kleines Schild neben der Haustür.
##
## Alles entsteht im Kachel-Thread. Schriften darf nur der Hauptthread anfassen, deshalb steht in den Beschriftungen "font" als Nummer
## und "_fit" als größte Breite in Metern; Buildings._process ruft dafür finish() auf.

const PX := 64                          # Schriftgröße der Beschriftungen in Bildpunkten
const CAP := 0.71 * 64.0                 # Höhe eines Großbuchstabens darin

const DARK := [Color(0.07, 0.07, 0.075), Color(0.12, 0.09, 0.07), Color(0.30, 0.06, 0.06), Color(0.05, 0.19, 0.13), Color(0.06, 0.12, 0.27), Color(0.33, 0.23, 0.11)]
const LIGHT := [Color(0.93, 0.91, 0.86), Color(0.90, 0.83, 0.66), Color(0.86, 0.87, 0.88), Color(0.78, 0.62, 0.30)]
# Grundton je Art des Ladens, für Tafeln und Leuchtkästen
const BRAND := {
	"food": Color(0.45, 0.25, 0.12), "super": Color(0.72, 0.10, 0.08), "fashion": Color(0.10, 0.10, 0.11), "service": Color(0.16, 0.24, 0.32),
	"home": Color(0.18, 0.32, 0.25), "gastro": Color(0.27, 0.12, 0.09), "bank": Color(0.10, 0.19, 0.40), "health": Color(0.62, 0.08, 0.08),
	"culture": Color(0.42, 0.09, 0.12), "hotel": Color(0.13, 0.13, 0.20), "other": Color(0.25, 0.26, 0.28),
}
const AWNING := [Color(0.50, 0.11, 0.09), Color(0.13, 0.28, 0.19), Color(0.78, 0.73, 0.60), Color(0.13, 0.19, 0.34), Color(0.68, 0.38, 0.12), Color(0.30, 0.30, 0.31)]
const PRACTICE := ["praxis", "dr.", "dipl.", "zahn", "arzt", "ärzt", "therap", "kanzlei", "rechtsanw", "anwält", "anwalt", "steuer", "notar", "physio",
	"chirurg", "orthop", "psych", "kieferorth", "ingenieur", "architekt", "hebamme", "logop", "medizin", "hausverwaltung", "gutachter"]
const NO_PRACTICE := ["apothek", "optik", "sanität", "hörger", "hörakust", "augenoptik", "drogerie", "phone"]
const TYPES := "res://assets/models/facade/ladenart.json"

static var _fonts: Array = []
static var _types := {}                   # Lage des Ladens in cm -> Schrift, siehe sign_text()
static var _types_mutex := Mutex.new()


class Net:
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var c := PackedColorArray()
	var uv := PackedVector2Array()

	func quad(a: Vector3, b: Vector3, d: Vector3, e: Vector3, nrm: Vector3, col: Color, mat := Vector2(0.6, 0.0)) -> void:
		var order := [a, d, b, a, e, d] if (b - a).cross(d - a).dot(nrm) > 0.0 else [a, b, d, a, d, e]
		for p: Vector3 in order:
			v.append(p)
			n.append(nrm)
			c.append(col)
			uv.append(mat)

	func box(o: Vector3, b: Basis, size: Vector3, col: Color, mat := Vector2(0.6, 0.0), sides_dark := false) -> void:
		## Quader um o. sides_dark: Kanten leuchten nicht mit (Gehäuse des Leuchtkastens)
		var h := size * 0.5
		var edge := Color(col.r * 0.35, col.g * 0.35, col.b * 0.35, 0.0) if sides_dark else col
		for ax in 3:
			var u: Vector3 = [b.y, b.z, b.x][ax] * [h.y, h.z, h.x][ax]
			var w: Vector3 = [b.z, b.x, b.y][ax] * [h.z, h.x, h.y][ax]
			var m: Vector3 = [b.x, b.y, b.z][ax]
			var r: float = [h.x, h.y, h.z][ax]
			for sg: float in [-1.0, 1.0]:
				var q := o + m * (sg * r)
				quad(q - u - w, q + u - w, q + u + w, q - u + w, m * sg, col if ax == 2 else edge, mat)


static func is_practice(name: String, cat: String) -> bool:
	if not cat in ["health", "service", "other"]:
		return false
	var s := name.to_lower()
	for w: String in NO_PRACTICE:
		if s.contains(w):
			return false
	for w: String in PRACTICE:
		if s.contains(w):
			return true
	return false


static func sign_text(sh: Array) -> String:
	## Schrift auf dem Schild eines Ladens der Karte. Praxen, Kanzleien, Handwerker und Läden mit dem Namen einer Privatperson zeigen nur
	## ihre Gattung (tools/ladenart.py). Ohne die Tabelle bleiben alle Praxisschilder leer, der Name aus der Karte steht nie dort.
	_types_mutex.lock()
	if _types.is_empty():
		var t = JSON.parse_string(FileAccess.get_file_as_string(TYPES)) if FileAccess.file_exists(TYPES) else null
		if t is Dictionary:
			for r: Array in t["schilder"]:
				_types[Vector2i(int(r[0]), int(r[1]))] = String(t["arten"][int(r[2])])
		else:
			_types[Vector2i.MAX] = ""
	var known := not _types.has(Vector2i.MAX)
	var res: String = _types.get(Vector2i(roundi(float(sh[1]) * 100.0), roundi(float(sh[2]) * 100.0)), String(sh[8]))
	_types_mutex.unlock()
	return res if known or not is_practice(res, String(sh[9])) else ""


static func _h(x: float) -> float:
	return Buildings._h11(x)


static func _short(name: String) -> String:
	## Zusätze weglassen, die auf keinem Schild stehen
	var s := name.strip_edges()
	for sep: String in [" - ", " – ", " | ", " (", ", ", " / "]:
		var at := s.find(sep)
		if at > 3 and s.length() > 22:
			s = s.left(at)
	return s


static func _wrap(s: String, width: int) -> String:
	var out := ""
	var line := 0
	for w: String in s.split(" ", false):
		if line > 0 and line + w.length() + 1 > width:
			out += "\n"
			line = 0
		elif line > 0:
			out += " "
			line += 1
		out += w
		line += w.length()
	return out


static func _label(bld: Buildings, text: String, at: Vector3, b: Basis, cap: float, fit: float, font: int, col: Color, lit: bool, reach: float) -> Dictionary:
	var lb := {"text": text, "font": font, "font_size": PX, "pixel_size": cap / CAP, "modulate": col, "shaded": not lit, "double_sided": false,
		"outline_size": 0, "visibility_range_end": reach, "transform": Transform3D(b, at), "_fit": fit}
	bld._label_specs.append(lb)
	return lb


static func finish(lb: Label3D, fit: float) -> void:
	## Hauptthread: Schrift auf die verfügbare Breite bringen
	var w := lb.font.get_multiline_string_size(lb.text, HORIZONTAL_ALIGNMENT_CENTER, -1, lb.font_size).x * lb.pixel_size
	if w > fit:
		lb.pixel_size *= fit / w


static func font(i: int) -> Font:
	## 0 Grotesk, 1 fette Grotesk, 2 Antiqua, 3 Grotesk gesperrt, 4 Antiqua gesperrt, 5 Antiqua geneigt. Nur im Hauptthread.
	if _fonts.is_empty():
		var a := load("res://assets/fonts/NotoSans-CondensedSemiBold.ttf") as Font
		var b := load("res://assets/fonts/NotoSans-CondensedBold.ttf") as Font
		var s := load("res://assets/fonts/NotoSerif-SemiBold.ttf") as Font
		_fonts = [a, b, s]
		for q: Array in [[a, 9, 0.0], [s, 8, 0.0], [s, 0, 0.22]]:
			var f := FontVariation.new()
			f.base_font = q[0]
			f.spacing_glyph = q[1]
			if float(q[2]) != 0.0:
				f.variation_transform = Transform2D(Vector2(1.0, 0.0), Vector2(float(q[2]), 1.0), Vector2.ZERO)
			_fonts.append(f)
	return _fonts[clampi(i, 0, _fonts.size() - 1)]


static func _net(bld: Buildings, at: Vector3) -> Net:
	var key := bld._cell_of(Vector2(at.x, at.z))
	if not bld._signs.has(key):
		bld._signs[key] = Net.new()
	return bld._signs[key]


static func shop(bld: Buildings, name: String, cat: String, o: Vector3, e: Vector2, width: float, zone: float, wall: Color, old: bool, awning: float) -> void:
	## Schild eines Ladens. o = Mitte des Schriftfelds auf der Wand, e = Laufrichtung der Wand, width = Breite der Front, zone = Höhe
	## zwischen Schaufenster und Gesims, old = Altstadt mit Gestaltungssatzung (keine Leuchtkästen), awning = Höhe der Markise oder NAN.
	var nrm := Vector3(e.y, 0.0, -e.x)
	var b := Basis(Vector3(-e.x, 0.0, -e.y), Vector3.UP, nrm)              # x = rechts vom Betrachter, z = nach außen
	var net := _net(bld, o)
	var sd := absf(o.x * 0.731 + o.z * 1.377) + float(name.length()) * 3.1
	var h1 := _h(sd + 1.7)
	var h2 := _h(sd * 1.9 + 5.3)
	var h3 := _h(sd * 2.7 + 9.1)
	if not is_nan(awning):
		_awning(net, Vector3(o.x, awning, o.z), b, clampf(width * 0.94, 1.5, 9.0), h2, h3)
	var hb := clampf(zone - 0.08, 0.34, 0.64)
	var bw := clampf(width * 0.90, 1.4, 7.5)
	var text := _short(name)
	if cat == "vacant":
		# Laden zu vermieten: Banner des Maklers
		net.box(o + nrm * 0.012, b, Vector3(minf(bw, 2.4), 0.46, 0.012), Color(0.86, 0.86, 0.83, 0.0), Vector2(0.5, 0.0))
		_label(bld, "ZU VERMIETEN", o + nrm * 0.024, b, 0.20, minf(bw, 2.4) * 0.88, 1, Color(0.55, 0.09, 0.07), false, 80.0)
		return
	if text.is_empty():
		return
	if h3 > 0.62 and text.length() < 20:
		text = text.to_upper()
	if text.length() > 26 and hb > 0.46:
		text = _wrap(text, int(ceilf(text.length() * 0.6)))
	var two := text.contains("\n")
	var cap := hb * (0.26 if two else 0.46)
	var dark_wall := wall.get_luminance() < 0.42
	var ink: Color = LIGHT[int(h2 * 3.999)] if dark_wall else DARK[int(h2 * 5.999)]
	var brand: Color = BRAND.get(cat, BRAND["other"])
	brand = brand.lerp(DARK[int(h3 * 5.999)], 0.45 * h2)
	var font := [0, 1, 2, 3, 4, 5][int(_h(sd * 3.3 + 2.1) * 5.999)] as int
	var kind := h1
	if old:
		kind = h1 * 0.62 if h1 < 0.75 else 0.95                        # Buchstaben, Schriftfeld oder schlichte Tafel
	if kind < 0.36:
		# Einzelbuchstaben mit Abstand vor der Wand, der Schatten liegt auf dem Putz
		var sh := _label(bld, text, o + nrm * 0.010 + b.x * 0.022 - Vector3(0.0, 0.034, 0.0), b, cap * 1.12, bw, font, Color(0.03, 0.03, 0.035, 0.42), false, 45.0)
		sh["outline_size"] = 5
		sh["outline_modulate"] = Color(0.03, 0.03, 0.035, 0.16)
		_label(bld, text, o + nrm * 0.045, b, cap * 1.12, bw, font, ink, false, 100.0)
	elif kind < 0.56:
		# lackierte Tafel mit Rahmen
		var flip := h2 > 0.68
		var field: Color = LIGHT[int(h3 * 2.999)] if flip else brand
		field.a = 0.0
		net.box(o + nrm * 0.030, b, Vector3(bw, hb, 0.036), field, Vector2(0.42, 0.0))
		var rim := brand if flip else field.lightened(0.18)
		rim.a = 0.0
		for sg: float in [-1.0, 1.0]:
			net.box(o + nrm * 0.036 + Vector3(0.0, sg * (hb * 0.5 - 0.014), 0.0), b, Vector3(bw, 0.028, 0.052), rim, Vector2(0.45, 0.0))
			net.box(o + nrm * 0.036 + b.x * (sg * (bw * 0.5 - 0.014)), b, Vector3(0.028, hb, 0.052), rim, Vector2(0.45, 0.0))
		_label(bld, text, o + nrm * 0.052, b, cap, bw * 0.88, font, brand if flip else LIGHT[int(h2 * 5.0) % 4], false, 100.0)
	elif kind < 0.62 or kind > 0.9:
		# Schriftfeld: auf die Wand gemalt oder als dünne Platte im Ton des Hauses
		var f := wall.lightened(0.30) if wall.get_luminance() < 0.55 else wall.darkened(0.42)
		f = f.lerp(brand, 0.25)
		f.a = 0.0
		net.box(o + nrm * 0.008, b, Vector3(bw, hb * 0.92, 0.012), f, Vector2(0.85, 0.0))
		_label(bld, text, o + nrm * 0.018, b, cap, bw * 0.90, font, LIGHT[0] if f.get_luminance() < 0.45 else DARK[int(h2 * 4.999)], false, 90.0)
	elif kind < 0.76:
		# Leuchtkasten: helle Scheibe in dunklem Gehäuse, abends durchleuchtet
		var face := Color(0.88, 0.87, 0.82, 0.85) if h2 < 0.6 else Color(brand.r, brand.g, brand.b, 1.0)
		var w := minf(bw, 4.5)
		net.box(o + nrm * 0.075, b, Vector3(w, hb, 0.13), face, Vector2(0.30, 0.0), true)
		_label(bld, text, o + nrm * 0.144, b, cap, w * 0.90, font % 3, brand if h2 < 0.6 else LIGHT[0], h2 >= 0.6, 100.0)
	else:
		# dunkle Blende mit Leuchtbuchstaben
		var back: Color = [Color(0.055, 0.055, 0.06, 0.0), Color(0.10, 0.085, 0.07, 0.0), Color(0.07, 0.09, 0.12, 0.0)][int(h2 * 2.999)]
		net.box(o + nrm * 0.035, b, Vector3(bw, hb, 0.06), back, Vector2(0.38, 0.0))
		var glow: Color = [Color(0.66, 0.62, 0.52), Color(0.70, 0.55, 0.30), Color(0.60, 0.64, 0.66)][int(h3 * 2.999)]
		_label(bld, text, o + nrm * 0.069, b, cap, bw * 0.88, font % 4, glow, true, 100.0)
	_arm(bld, net, name, cat, o, b, width, h2)


static func _arm(bld: Buildings, net: Net, name: String, cat: String, o: Vector3, b: Basis, width: float, h: float) -> void:
	## Ausleger quer zur Wand, von beiden Seiten zu lesen
	var s := name.to_lower()
	var word := ""
	if s.contains("apothek"):
		word = "A"
	elif cat == "hotel" and h < 0.7:
		word = "Hotel"
	elif cat == "gastro" and h < 0.45:
		for w: String in ["Café", "Bar", "Pizzeria", "Bistro", "Restaurant", "Eis"]:
			if s.contains(w.to_lower()) or w == "Café" and s.contains("cafe"):
				word = w
				break
	elif h < 0.16 and s.length() < 10:
		word = name
	if word.is_empty():
		return
	var side := 1.0 if h < 0.3 else -1.0
	var sz := Vector2(0.62, 0.62) if word == "A" else Vector2(0.74, 0.50)
	var at := o + b.x * (side * (width * 0.5 - 0.12)) + b.z * (0.16 + sz.x * 0.5) + Vector3(0.0, 0.30, 0.0)
	var face := Color(0.90, 0.89, 0.85, 0.9) if word == "A" else Color(0.12, 0.10, 0.09, 0.0)
	var q := Basis(b.z, Vector3.UP, -b.x)                                 # Tafel steht quer: x von der Wand weg
	net.box(at, q, Vector3(sz.x, sz.y, 0.09), face, Vector2(0.4, 0.0), true)
	net.box(o + b.x * (side * (width * 0.5 - 0.12)) + b.z * 0.09 + Vector3(0.0, 0.30 + sz.y * 0.5 - 0.06, 0.0), q, Vector3(0.20, 0.035, 0.035), Color(0.12, 0.12, 0.13, 0.0), Vector2(0.45, 0.6))
	for sg: float in [-1.0, 1.0]:
		var fb := Basis(b.z * -sg, Vector3.UP, b.x * sg)
		_label(bld, word, at + b.x * (sg * 0.048), fb, 0.40 if word == "A" else 0.15, sz.x * 0.86, 2, Color(0.66, 0.05, 0.05) if word == "A" else LIGHT[1], false, 70.0)


static func _awning(net: Net, top: Vector3, b: Basis, w: float, h2: float, h3: float) -> void:
	## Markise mit Kasten, Tuch, Volant und Gelenkarmen; ein Teil gestreift
	var col: Color = AWNING[int(h2 * 5.999)]
	var alt := Color(0.80, 0.77, 0.68) if h3 < 0.45 and col.get_luminance() < 0.6 else col
	var out := 1.05 + 0.5 * h3
	var fall := 0.42 + 0.22 * h2
	var cloth := Vector2(0.95, 0.0)
	var nrm := (b.z * fall + Vector3.UP * out).normalized()
	var strips := maxi(int(w / 0.24), 4) if alt != col else 1
	var sw := w / float(strips)
	for i in strips:
		var c := col if i % 2 == 0 else alt
		c.a = 0.0
		var x0 := b.x * (-w * 0.5 + sw * float(i))
		var x1 := x0 + b.x * sw
		var o0 := top + b.z * 0.09
		var o1 := top + b.z * out - Vector3(0.0, fall, 0.0)
		net.quad(o0 + x0, o0 + x1, o1 + x1, o1 + x0, nrm, c, cloth)
		net.quad(o1 + x0, o1 + x1, o1 + x1 - Vector3(0.0, 0.20, 0.0), o1 + x0 - Vector3(0.0, 0.20, 0.0), b.z, c, cloth)
	var metal := Color(0.62, 0.62, 0.60, 0.0)
	net.box(top + b.z * 0.07, b, Vector3(w + 0.06, 0.13, 0.13), metal, Vector2(0.45, 0.2))
	net.box(top + b.z * out - Vector3(0.0, fall + 0.01, 0.0), b, Vector3(w, 0.04, 0.04), metal, Vector2(0.45, 0.2))
	for sg: float in [-1.0, 1.0]:
		var a0 := top + b.x * (sg * (w * 0.5 - 0.15)) + b.z * 0.10 - Vector3(0.0, 0.07, 0.0)
		var a1 := top + b.x * (sg * (w * 0.5 - 0.15)) + b.z * (out - 0.03) - Vector3(0.0, fall + 0.05, 0.0)
		var d := (a1 - a0).normalized()
		net.box((a0 + a1) * 0.5, Basis(d, b.x.cross(d).normalized(), b.x), Vector3(a0.distance_to(a1), 0.045, 0.03), metal, Vector2(0.45, 0.2))


static func plates(bld: Buildings, names: Array, o: Vector3, b: Basis) -> void:
	## Praxis- und Kanzleischilder untereinander neben der Haustür. o = Mitte des obersten Schilds, b.x = rechts vom Betrachter, b.z = nach außen
	var net := _net(bld, o)
	for i in mini(names.size(), 4):
		var name: String = names[i]
		var h := _h(float(name.length()) * 7.3 + absf(o.x) + float(i))
		var at := o - Vector3(0.0, 0.27 * float(i), 0.0)
		var col := Color(0.70, 0.55, 0.28, 0.0)                              # Messing
		var mat := Vector2(0.32, 0.85)
		var ink := Color(0.07, 0.05, 0.03)
		if h > 0.75:
			col = Color(0.86, 0.86, 0.83, 0.0)                               # Emaille
			mat = Vector2(0.24, 0.0)
		elif h > 0.5:
			col = Color(0.62, 0.63, 0.64, 0.0)                               # Edelstahl
			mat = Vector2(0.38, 0.8)
		net.box(at + b.z * 0.006, b, Vector3(0.34, 0.23, 0.008), col, mat)
		for sx: float in [-1.0, 1.0]:
			for sy: float in [-1.0, 1.0]:
				net.box(at + b.x * (sx * 0.152) + Vector3(0.0, sy * 0.097, 0.0) + b.z * 0.012, b, Vector3(0.012, 0.012, 0.005), col.darkened(0.45), mat)
		var text := _wrap(name, 16)
		var lines := text.count("\n") + 1
		_label(bld, text, at + b.z * 0.0125, b, minf(0.028, 0.115 / float(lines)), 0.29, 2 if h < 0.5 else 0, ink, false, 16.0)


static func material() -> ShaderMaterial:
	var have := TexLib.get_shared("facade_sign") as ShaderMaterial
	if have != null:
		return have
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/facade_sign.gdshader")
	return TexLib.shared_material("facade_sign", m) as ShaderMaterial


static func mesh_of(net: Net) -> ArrayMesh:
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = net.v
	arr[Mesh.ARRAY_NORMAL] = net.n
	arr[Mesh.ARRAY_COLOR] = net.c
	arr[Mesh.ARRAY_TEX_UV] = net.uv
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	Ladetakt.netz(arr)
	mesh.surface_set_material(0, material())
	return mesh


static func flush(bld: Buildings) -> void:
	for key in bld._signs:
		var net: Net = bld._signs[key]
		if net.v.is_empty():
			continue
		var mi := MeshInstance3D.new()
		mi.mesh = mesh_of(net)
		mi.set_meta("range", 260.0)
		mi.visibility_range_end = 260.0 * Buildings.detail
		mi.add_to_group(Buildings.DECO_GROUP)
		bld.add_child(mi)
	bld._signs.clear()
