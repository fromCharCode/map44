class_name FacadeRelief
extends RefCounted
## Fassaden-Baukasten: plastischer Schmuck und Bauteile je Bauepoche (Recherche data/research/fassaden.json, mit
## Bildbelegen bestehender Dresdner Bauten). Die Bauteile sind kleine Module, die als MultiMesh-Instanzen an das
## Fensterraster gesetzt werden. grid() ist die einzige Quelle für Achsmaß und Fensterformat: BuildingFix legt damit den
## Fassadenplan fest, buildings.gd gibt ihn an Vertexdaten (Shader) und an edge() weiter.
##
## Epochen (tools/facade_eras.py, Feld "era"): 1 Barock, 2 Klassizismus, 3 Dresdner Schule, 4 Gründerzeit,
## 5 Würfelhaus, 6 Klinker, 7 Jugendstil/Reform, 8 Weimarer Zeit, 9 1933–45, 10 Wiederaufbau 1950er, 11 DDR,
## 12 nach 1990, 13 Villen, 14 Dorfkern, 15 Industrie/kommunal, 16 barocke Galerie, 17 Kirchen;
## nur im Spiel vergeben (BuildingFix): 18 Sandsteinbauten Neorenaissance/Neobarock, 19 Residenzschloss.
##
## Modellraum: Ursprung an der Wand, +X entlang der Wand, +Y oben, −Z nach außen (wie die Balkonmodelle).
## Töne (letzter Namensteil): m = mineralisch (Stein, Stuck, Klinker, Holz, Läden: Farbe und Oberfläche je Instanz,
## Alpha = Oberfläche/8, shaders/facade_trim.gdshader), i Eisen, z Zinkblech, sl Schiefer, cu Kupfer, gl Glas.

static var _parts := {}                  # "fr_<modell>_<ton>" -> [{"mesh", "xf"}]
static var _mutex := Mutex.new()
static var enabled := true

# Farben der festen Töne (sRGB); w, k und s kommen aus dem Fassadenplan des Hauses
const TONES := {
	"r": [Color(0.55, 0.32, 0.25), 4], "y": [Color(0.76, 0.62, 0.40), 4],        # roter und gelber Klinker
	"d": [Color(0.27, 0.20, 0.15), 1],                                              # dunkles Holz (Fachwerk, Sparrenköpfe)
	"h": [Color(0.60, 0.55, 0.46), 1],                                              # verwitterte Bretter
	"g": [Color(0.24, 0.35, 0.28), 1], "b": [Color(0.42, 0.22, 0.17), 1],          # Fensterläden
}


static func is_model(name: String) -> bool:
	return name.begins_with("fr_")


static func parts(name: String) -> Array:
	_mutex.lock()
	var known := _parts.has(name)
	var res: Array = _parts.get(name, [])
	_mutex.unlock()
	if known:
		return res
	var bits := name.split("_")              # fr, modell, ton
	var tone := bits[bits.size() - 1]
	var model := "_".join(bits.slice(1, bits.size() - 1))
	var mesh := _build(model)
	var out: Array = []
	if mesh != null:
		mesh.surface_set_material(0, _material(tone))
		out = [{"mesh": mesh, "xf": Transform3D.IDENTITY}]
	_mutex.lock()
	if _parts.has(name):
		out = _parts[name]
	else:
		_parts[name] = out
	_mutex.unlock()
	return out


static func trim_material() -> ShaderMaterial:
	## Gemeinsames Material für Gesimse, Sockel und mineralische Bauteile
	var have := TexLib.get_shared("facade_trim") as ShaderMaterial
	if have != null:
		return have
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/facade_trim.gdshader")
	m.set_shader_parameter("wall_alb", load("res://assets/textures/facade/walls_alb.jpg"))
	m.set_shader_parameter("wall_nrh", load("res://assets/textures/facade/walls_nrh.jpg"))
	return TexLib.shared_material("facade_trim", m) as ShaderMaterial


static func _material(tone: String) -> Material:
	if tone == "m":
		return trim_material()
	var key := "facade_relief_" + tone
	var have := TexLib.get_shared(key)
	if have != null:
		return have
	var m := StandardMaterial3D.new()
	m.roughness = 0.92
	match tone:
		"i":
			m.albedo_color = Color(0.13, 0.14, 0.15)         # Eisen, lackiert
			m.roughness = 0.55
		"z":
			m.albedo_color = Color(0.58, 0.60, 0.61)         # Zinkblech (Dachrinne, Fallrohr), stumpf bewittert
			m.roughness = 0.5
			m.metallic = 0.55
		"gx":
			m.albedo_color = Color(0.42, 0.47, 0.46, 0.16)   # Klarglas vor einem gebauten Raum
			m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			m.roughness = 0.06
			m.metallic_specular = 0.6
		"gl":
			m.albedo_color = Color(0.22, 0.24, 0.25)         # Türglas vor dunklem Flur; ohne eigenen Ton stand es weiß in der Tür
			m.roughness = 0.24
			m.metallic_specular = 0.8
	return TexLib.shared_material(key, m)


# --- Modulgeometrie -----------------------------------------------------------------------------------
static func _q(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3) -> void:
	var pts := [a, b, c, a, c, d] if (b - a).cross(c - a).dot(n) < 0.0 else [a, c, b, a, d, c]
	for p in pts:
		st.set_normal(n)
		st.add_vertex(p)


static func _box(st: SurfaceTool, x0: float, x1: float, y0: float, y1: float, dep: float, z0 := 0.0) -> void:
	## Quader vor der Wand (Rückseite offen): von z0 bis z0 − dep nach außen
	var zf := z0 - dep
	_q(st, Vector3(x0, y0, zf), Vector3(x1, y0, zf), Vector3(x1, y1, zf), Vector3(x0, y1, zf), Vector3(0, 0, -1))
	_q(st, Vector3(x0, y1, z0), Vector3(x1, y1, z0), Vector3(x1, y1, zf), Vector3(x0, y1, zf), Vector3.UP)
	_q(st, Vector3(x0, y0, z0), Vector3(x1, y0, z0), Vector3(x1, y0, zf), Vector3(x0, y0, zf), Vector3.DOWN)
	_q(st, Vector3(x0, y0, z0), Vector3(x0, y1, z0), Vector3(x0, y1, zf), Vector3(x0, y0, zf), Vector3(-1, 0, 0))
	_q(st, Vector3(x1, y0, z0), Vector3(x1, y1, z0), Vector3(x1, y1, zf), Vector3(x1, y0, zf), Vector3(1, 0, 0))


static func _sweep(st: SurfaceTool, x0: float, x1: float, prof: Array) -> void:
	## Gesimsprofil entlang der Wand: prof = [Vector2(Ausladung, Höhe), ...] von unten nach oben, Enden geschlossen
	for i in prof.size() - 1:
		var a: Vector2 = prof[i]
		var b: Vector2 = prof[i + 1]
		var d := (b - a).normalized()
		_q(st, Vector3(x0, a.y, -a.x), Vector3(x1, a.y, -a.x), Vector3(x1, b.y, -b.x), Vector3(x0, b.y, -b.x), Vector3(0, -d.x, -d.y))
	for i in range(1, prof.size() - 1):
		var c: Vector2 = prof[0]
		var a: Vector2 = prof[i]
		var b: Vector2 = prof[i + 1]
		for sg: float in [-1.0, 1.0]:
			var x := x0 if sg < 0.0 else x1
			_q(st, Vector3(x, c.y, -c.x), Vector3(x, a.y, -a.x), Vector3(x, b.y, -b.x), Vector3(x, b.y, -b.x), Vector3(sg, 0, 0))


static func _sweep_path(st: SurfaceTool, pts: Array, prof: Array, closed_ends := true) -> void:
	## Profil entlang eines Linienzugs in der Wandebene (Bogen, Giebelschräge); Höhe des Profils quer zum Weg nach außen
	var nrm: Array = []
	for i in pts.size():
		var t := Vector2.ZERO
		if i > 0:
			t += ((pts[i] as Vector2) - (pts[i - 1] as Vector2)).normalized()
		if i < pts.size() - 1:
			t += ((pts[i + 1] as Vector2) - (pts[i] as Vector2)).normalized()
		t = t.normalized()
		nrm.append(Vector2(-t.y, t.x))
	for i in pts.size() - 1:
		var p0: Vector2 = pts[i]
		var p1: Vector2 = pts[i + 1]
		var n0: Vector2 = nrm[i]
		var n1: Vector2 = nrm[i + 1]
		var nm := (n0 + n1).normalized()
		for k in prof.size() - 1:
			var a: Vector2 = prof[k]
			var b: Vector2 = prof[k + 1]
			var d := (b - a).normalized()
			var a0 := p0 + n0 * a.y
			var a1 := p1 + n1 * a.y
			var b0 := p0 + n0 * b.y
			var b1 := p1 + n1 * b.y
			_q(st, Vector3(a0.x, a0.y, -a.x), Vector3(a1.x, a1.y, -a.x), Vector3(b1.x, b1.y, -b.x), Vector3(b0.x, b0.y, -b.x), Vector3(nm.x * -d.x, nm.y * -d.x, -d.y))
	if closed_ends:
		for e in 2:
			var i := 0 if e == 0 else pts.size() - 1
			var j := 1 if e == 0 else pts.size() - 2
			var out := ((pts[i] as Vector2) - (pts[j] as Vector2)).normalized()
			for k in range(1, prof.size() - 1):
				var q: Array = []
				for m in [0, k, k + 1]:
					var w: Vector2 = (pts[i] as Vector2) + (nrm[i] as Vector2) * (prof[m] as Vector2).y
					q.append(Vector3(w.x, w.y, -(prof[m] as Vector2).x))
				_q(st, q[0], q[1], q[2], q[2], Vector3(out.x, out.y, 0))


static func _lathe(st: SurfaceTool, cx: float, cz: float, prof: Array, seg := 6, sx := 1.0) -> void:
	## Gedrehter Körper (Baluster, Vase, Säule): prof = [Vector2(Halbmesser, Höhe), ...]
	for i in seg:
		var a0 := TAU * float(i) / float(seg)
		var a1 := TAU * float(i + 1) / float(seg)
		var am := (a0 + a1) * 0.5
		for k in prof.size() - 1:
			var p0: Vector2 = prof[k]
			var p1: Vector2 = prof[k + 1]
			var d := (p1 - p0).normalized()
			_q(st, Vector3(cx + cos(a0) * p0.x * sx, p0.y, cz + sin(a0) * p0.x), Vector3(cx + cos(a1) * p0.x * sx, p0.y, cz + sin(a1) * p0.x),
				Vector3(cx + cos(a1) * p1.x * sx, p1.y, cz + sin(a1) * p1.x), Vector3(cx + cos(a0) * p1.x * sx, p1.y, cz + sin(a0) * p1.x),
				Vector3(cos(am) * d.y, -d.x, sin(am) * d.y))


static func _rake(st: SurfaceTool, a: Vector2, b: Vector2, th: float, dep: float) -> void:
	## schräges Gesims-/Bogenstück von a nach b (Unterkante), Stärke th, Ausladung dep
	var d := (b - a).normalized()
	var up := Vector2(-d.y, d.x)
	if up.y < 0.0:
		up = -up
	var a1 := a + up * th
	var b1 := b + up * th
	var zf := -dep
	_q(st, Vector3(a.x, a.y, zf), Vector3(b.x, b.y, zf), Vector3(b1.x, b1.y, zf), Vector3(a1.x, a1.y, zf), Vector3(0, 0, -1))
	_q(st, Vector3(a1.x, a1.y, 0), Vector3(b1.x, b1.y, 0), Vector3(b1.x, b1.y, zf), Vector3(a1.x, a1.y, zf), Vector3(up.x, up.y, 0))
	_q(st, Vector3(a.x, a.y, 0), Vector3(b.x, b.y, 0), Vector3(b.x, b.y, zf), Vector3(a.x, a.y, zf), Vector3(-up.x, -up.y, 0))


static func _prism(st: SurfaceTool, pts: Array, y0: float, y1: float, top := true) -> void:
	## senkrechtes Prisma über einem Linienzug (x, z; z negativ = außen), Enden an der Wand
	for i in pts.size() - 1:
		var a: Vector2 = pts[i]
		var b: Vector2 = pts[i + 1]
		var d := (b - a).normalized()
		var n := Vector3(d.y, 0, -d.x)
		if n.z > 0.0:
			n = -n
		_q(st, Vector3(a.x, y0, a.y), Vector3(b.x, y0, b.y), Vector3(b.x, y1, b.y), Vector3(a.x, y1, a.y), n)
	if top:
		for i in range(1, pts.size() - 2):
			var p0: Vector2 = pts[0]
			var p1: Vector2 = pts[i]
			var p2: Vector2 = pts[i + 1]
			_q(st, Vector3(p0.x, y1, p0.y), Vector3(p1.x, y1, p1.y), Vector3(p2.x, y1, p2.y), Vector3(p2.x, y1, p2.y), Vector3.UP)
			_q(st, Vector3(p0.x, y0, p0.y), Vector3(p1.x, y0, p1.y), Vector3(p2.x, y0, p2.y), Vector3(p2.x, y0, p2.y), Vector3.DOWN)


static func _build(model: String) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	match model:
		"box":
			# Einheitsquader (Breite, Höhe, Ausladung je 1): Bänder, Gesimse, Platten, Brüstungen, Läden, Quader
			_box(st, -0.5, 0.5, 0.0, 1.0, 1.0)
		"slab":
			# derselbe Quader für flache Teile bis 16 cm Ausladung: vereinfacht sich mit der Entfernung (_low)
			_box(st, -0.5, 0.5, 0.0, 1.0, 1.0)
		"sill":
			# Fensterbank mit Wassernase und Unterglied. Sandsteinbänke stehen 6 bis 8 cm vor der Wand, mehr wirft fensterhohe Schatten
			_sweep(st, -0.5, 0.5, [Vector2(0.0, -0.055), Vector2(0.03, -0.04), Vector2(0.05, 0.0), Vector2(0.075, 0.0), Vector2(0.075, 0.055), Vector2(0.0, 0.08)])
		"gate_arch":
			# Zweiflügliges Bogentor aus Brettern, Breite und Höhe je 1, Bogen über dem oberen Drittel
			for i in 12:
				var bx := -0.5 + float(i) / 12.0
				var mx := minf(absf(bx), absf(bx + 1.0 / 12.0)) if bx * (bx + 1.0 / 12.0) >= 0.0 else 0.0
				_box(st, bx + 0.004, bx + 1.0 / 12.0 - 0.004, 0.012, 0.62 + 0.38 * sqrt(maxf(1.0 - 4.0 * mx * mx, 0.0)) - 0.01, 0.04)
			for y: float in [0.08, 0.36, 0.60]:
				_box(st, -0.48, -0.012, y, y + 0.032, 0.075)
				_box(st, 0.012, 0.48, y, y + 0.032, 0.075)
		"jamb":
			# Gewände: Platte mit äußerem Rundstab
			_box(st, -0.065, 0.065, 0.0, 1.0, 0.045)
			_box(st, -0.065, -0.030, 0.0, 1.0, 0.07)
		"jambr":
			_box(st, -0.065, 0.065, 0.0, 1.0, 0.045)
			_box(st, 0.030, 0.065, 0.0, 1.0, 0.07)
		"lintel":
			_sweep(st, -0.5, 0.5, [Vector2(0.0, 0.0), Vector2(0.045, 0.0), Vector2(0.045, 0.16), Vector2(0.075, 0.18), Vector2(0.075, 0.24), Vector2(0.0, 0.24)])
		"cornice":
			_sweep(st, -0.5, 0.5, [Vector2(0.0, 0.0), Vector2(0.07, 0.0), Vector2(0.08, 0.04), Vector2(0.15, 0.065), Vector2(0.17, 0.12), Vector2(0.20, 0.13), Vector2(0.0, 0.17)])
		"band":
			# Gurtgesims, Länge 1 (skaliert), 0,22 m hoch
			_sweep(st, -0.5, 0.5, [Vector2(0.0, 0.0), Vector2(0.05, 0.0), Vector2(0.05, 0.08), Vector2(0.10, 0.12), Vector2(0.12, 0.18), Vector2(0.0, 0.22)])
		"ped_tri":
			var pr := [Vector2(0.0, 0.0), Vector2(0.10, 0.0), Vector2(0.17, 0.04), Vector2(0.17, 0.065), Vector2(0.0, 0.075)]
			_sweep(st, -0.5, 0.5, pr)
			_q(st, Vector3(-0.46, 0.06, -0.05), Vector3(0.46, 0.06, -0.05), Vector3(0.0, 0.30, -0.05), Vector3(0.0, 0.30, -0.05), Vector3(0, 0, -1))
			_sweep_path(st, [Vector2(-0.5, 0.07), Vector2(0.0, 0.30), Vector2(0.5, 0.07)], pr)
		"ped_seg":
			var pr2 := [Vector2(0.0, 0.0), Vector2(0.10, 0.0), Vector2(0.17, 0.04), Vector2(0.17, 0.065), Vector2(0.0, 0.075)]
			_sweep(st, -0.5, 0.5, pr2)
			var arc: Array = []
			for i in 11:
				var t := float(i) / 10.0
				arc.append(Vector2(-0.5 + t, 0.07 + 0.20 * sin(t * PI)))
			for i in 10:
				_q(st, Vector3(arc[i].x, 0.06, -0.05), Vector3(arc[i + 1].x, 0.06, -0.05), Vector3(arc[i + 1].x, arc[i + 1].y, -0.05), Vector3(arc[i].x, arc[i].y, -0.05), Vector3(0, 0, -1))
			_sweep_path(st, arc, pr2)
		"ped_broken":
			# gesprengter Giebel: zwei Schrägen ohne Spitze, in der Mitte ein Sockel mit Vase
			var pr3 := [Vector2(0.0, 0.0), Vector2(0.10, 0.0), Vector2(0.17, 0.04), Vector2(0.17, 0.065), Vector2(0.0, 0.075)]
			_sweep(st, -0.5, 0.5, pr3)
			_sweep_path(st, [Vector2(-0.5, 0.07), Vector2(-0.17, 0.24)], pr3)
			_sweep_path(st, [Vector2(0.17, 0.24), Vector2(0.5, 0.07)], pr3)
			_box(st, -0.07, 0.07, 0.06, 0.16, 0.12)
			_lathe(st, 0.0, -0.06, [Vector2(0.03, 0.16), Vector2(0.07, 0.24), Vector2(0.075, 0.30), Vector2(0.04, 0.34), Vector2(0.0, 0.40)])
		"arch":
			# Rundbogen (Archivolte), Breite 1 gleichmäßig skaliert: Halbkreis über der Kämpferlinie y = 0
			var pa: Array = []
			for i in 17:
				var ang := PI * (1.0 - float(i) / 16.0)
				pa.append(Vector2(0.5 * cos(ang), 0.5 * sin(ang)))
			_sweep_path(st, pa, [Vector2(0.0, 0.0), Vector2(0.03, 0.0), Vector2(0.03, 0.055), Vector2(0.05, 0.065), Vector2(0.05, 0.095), Vector2(0.0, 0.10)])
		"arch_seg":
			# Segmentbogen (Entlastungsbogen, Stich 1:6), Breite 1 gleichmäßig skaliert
			var pc: Array = []
			for i in 9:
				var t2 := float(i) / 8.0
				pc.append(Vector2(-0.5 + t2, 0.17 * sin(t2 * PI)))
			_sweep_path(st, pc, [Vector2(0.0, 0.0), Vector2(0.03, 0.0), Vector2(0.03, 0.12), Vector2(0.0, 0.12)])
		"key":
			var zf := -0.11
			_q(st, Vector3(-0.09, 0.0, zf), Vector3(0.09, 0.0, zf), Vector3(0.13, 0.34, zf), Vector3(-0.13, 0.34, zf), Vector3(0, 0, -1))
			_q(st, Vector3(-0.09, 0.0, 0), Vector3(-0.13, 0.34, 0), Vector3(-0.13, 0.34, zf), Vector3(-0.09, 0.0, zf), Vector3(-1, 0, 0))
			_q(st, Vector3(0.09, 0.0, 0), Vector3(0.13, 0.34, 0), Vector3(0.13, 0.34, zf), Vector3(0.09, 0.0, zf), Vector3(1, 0, 0))
			_q(st, Vector3(-0.13, 0.34, 0), Vector3(0.13, 0.34, 0), Vector3(0.13, 0.34, zf), Vector3(-0.13, 0.34, zf), Vector3.UP)
			_q(st, Vector3(-0.09, 0.0, 0), Vector3(0.09, 0.0, 0), Vector3(0.09, 0.0, zf), Vector3(-0.09, 0.0, zf), Vector3.DOWN)
			_box(st, -0.15, 0.15, 0.34, 0.39, 0.14)
		"console":
			# Kranzgesimskonsole mit geschwungener Unterseite
			_sweep(st, -0.075, 0.075, [Vector2(0.0, -0.34), Vector2(0.05, -0.33), Vector2(0.09, -0.27), Vector2(0.09, -0.21), Vector2(0.14, -0.17), Vector2(0.22, -0.14), Vector2(0.27, -0.09), Vector2(0.27, 0.0), Vector2(0.0, 0.0)])
		"bracket":
			# kleine Konsole unter Verdachung/Fensterbank
			_sweep(st, -0.045, 0.045, [Vector2(0.0, -0.18), Vector2(0.04, -0.16), Vector2(0.06, -0.10), Vector2(0.13, -0.06), Vector2(0.15, 0.0), Vector2(0.0, 0.0)])
		"dentil":
			# Zahnschnitt, 0,9 m langes Stück mit sechs Zähnen
			for i in 6:
				var x := -0.45 + 0.075 + float(i) * 0.15
				_box(st, x - 0.04, x + 0.04, 0.0, 0.10, 0.09)
		"pil":
			# Pilasterschaft mit vertieftem Spiegel
			_box(st, -0.22, -0.15, 0.0, 1.0, 0.09)
			_box(st, 0.15, 0.22, 0.0, 1.0, 0.09)
			_box(st, -0.15, 0.15, 0.0, 1.0, 0.065)
		"cap":
			# Kapitell: Halsring, ausladender Kelch, Deckplatte
			_sweep(st, -0.25, 0.25, [Vector2(0.0, 0.0), Vector2(0.12, 0.0), Vector2(0.12, 0.045), Vector2(0.0, 0.045)])
			_sweep(st, -0.25, 0.25, [Vector2(0.0, 0.045), Vector2(0.095, 0.045), Vector2(0.11, 0.14), Vector2(0.17, 0.25), Vector2(0.0, 0.25)])
			_sweep(st, -0.31, 0.31, [Vector2(0.0, 0.25), Vector2(0.19, 0.25), Vector2(0.19, 0.32), Vector2(0.0, 0.32)])
			for sx: float in [-0.24, 0.0, 0.24]:
				_sweep(st, sx - 0.055, sx + 0.055, [Vector2(0.10, 0.06), Vector2(0.14, 0.09), Vector2(0.17, 0.18), Vector2(0.21, 0.22), Vector2(0.10, 0.24)])
		"base":
			_sweep(st, -0.30, 0.30, [Vector2(0.0, 0.0), Vector2(0.16, 0.0), Vector2(0.16, 0.10), Vector2(0.13, 0.12), Vector2(0.15, 0.16), Vector2(0.11, 0.24), Vector2(0.0, 0.24)])
		"panel":
			# Brüstungsfeld/Putzspiegel, Breite und Höhe 1 (skaliert): Rahmen mit vertieftem Feld
			_box(st, -0.5, 0.5, 0.0, 0.10, 0.045)
			_box(st, -0.5, 0.5, 0.90, 1.0, 0.045)
			_box(st, -0.5, -0.44, 0.10, 0.90, 0.045)
			_box(st, 0.44, 0.5, 0.10, 0.90, 0.045)
			_box(st, -0.44, 0.44, 0.10, 0.90, 0.015)
		"baluster":
			# Balusterbrüstung, Breite 1 (skaliert), Höhe 0,6
			_sweep(st, -0.5, 0.5, [Vector2(0.0, 0.0), Vector2(0.11, 0.0), Vector2(0.11, 0.05), Vector2(0.09, 0.07), Vector2(0.0, 0.07)])
			_sweep(st, -0.5, 0.5, [Vector2(0.0, 0.52), Vector2(0.09, 0.52), Vector2(0.12, 0.55), Vector2(0.12, 0.60), Vector2(0.0, 0.60)])
			for i in 5:
				_lathe(st, -0.4 + float(i) * 0.2, -0.06, [Vector2(0.03, 0.07), Vector2(0.03, 0.11), Vector2(0.05, 0.20), Vector2(0.045, 0.27), Vector2(0.022, 0.40), Vector2(0.022, 0.47), Vector2(0.035, 0.52)], 6)
		"vase":
			# Vase auf der Attika (Zwinger, Barock), Höhe 1
			_lathe(st, 0.0, 0.0, [Vector2(0.16, 0.0), Vector2(0.16, 0.08), Vector2(0.07, 0.16), Vector2(0.09, 0.22), Vector2(0.24, 0.42), Vector2(0.27, 0.58), Vector2(0.16, 0.70), Vector2(0.20, 0.76), Vector2(0.10, 0.86), Vector2(0.0, 1.0)], 8)
		"cart":
			# Kartusche/Medaillon: achteckiger Buckel, gleichmäßig skaliert
			var ring: Array = []
			for i in 8:
				var a := TAU * (float(i) + 0.5) / 8.0
				ring.append(Vector2(0.5 * cos(a), 0.5 + 0.5 * sin(a) * 0.72))
			for i in 8:
				var r0: Vector2 = ring[i]
				var r1: Vector2 = ring[(i + 1) % 8]
				_q(st, Vector3(0, 0.5, -0.07), Vector3(r0.x * 0.7, 0.5 + (r0.y - 0.5) * 0.7, -0.07), Vector3(r1.x * 0.7, 0.5 + (r1.y - 0.5) * 0.7, -0.07), Vector3(r1.x * 0.7, 0.5 + (r1.y - 0.5) * 0.7, -0.07), Vector3(0, 0, -1))
				_q(st, Vector3(r0.x * 0.7, 0.5 + (r0.y - 0.5) * 0.7, -0.07), Vector3(r1.x * 0.7, 0.5 + (r1.y - 0.5) * 0.7, -0.07), Vector3(r1.x, r1.y, 0), Vector3(r0.x, r0.y, 0), Vector3(r0.x + r1.x, r0.y + r1.y - 1.0, -0.6).normalized())
		"railing":
			# Geländer (Schmiedeeisen/Stahl), Breite 1 (skaliert), Höhe 1,0, flach vor der Wand
			_box(st, -0.5, 0.5, 0.94, 1.0, 0.04)
			_box(st, -0.5, 0.5, 0.06, 0.10, 0.03)
			for i in 9:
				var rx := -0.47 + float(i) * 0.1175
				_box(st, rx - 0.008, rx + 0.008, 0.10, 0.94, 0.016, -0.01)
		"balk_gitter":
			# Schlanker Eisenbalkon, 2 m breit, 0,92 m tief, Höhe 0 = Fußboden: Stabgeländer, Winkelrahmen, zwei schräge Streben
			_box(st, -1.0, 1.0, 0.97, 1.01, 0.035, -0.885)
			_box(st, -1.0, 1.0, 0.80, 0.82, 0.02, -0.89)
			_box(st, -1.0, 1.0, 0.08, 0.105, 0.025, -0.89)
			_box(st, -1.02, 1.02, -0.13, -0.02, 0.03, -0.90)
			for i in 17:
				var bx := -0.96 + float(i) * 0.12
				_box(st, bx - 0.007, bx + 0.007, 0.105, 0.97, 0.014, -0.895)
			for sg: float in [-1.0, 1.0]:
				_box(st, sg - 0.0175, sg + 0.0175, 0.97, 1.01, 0.90)
				_box(st, sg - 0.0125, sg + 0.0125, 0.08, 0.105, 0.90)
				_box(st, sg - 0.02, sg + 0.02, -0.02, 0.97, 0.035, -0.885)
				_box(st, sg * 1.01 - 0.015, sg * 1.01 + 0.015, -0.13, -0.02, 0.92)
				for i in 7:
					_box(st, sg - 0.007, sg + 0.007, 0.105, 0.97, 0.014, -0.10 - float(i) * 0.12)
				_box(st, sg * 0.72 - 0.02, sg * 0.72 + 0.02, -0.82, -0.10, 0.03)
				_sweep(st, sg * 0.72 - 0.02, sg * 0.72 + 0.02, [Vector2(0.0, -0.80), Vector2(0.78, -0.17), Vector2(0.78, -0.13), Vector2(0.70, -0.13), Vector2(0.0, -0.72)])
		"balk_platte":
			# dünne Steinplatte dazu
			_box(st, -1.0, 1.0, -0.10, 0.0, 0.90)
		"balk_brust":
			# Balkon mit geschlossener Putzbrüstung, 2,2 m breit: Platte, Brüstung mit Abdeckung, zwei Konsolen
			_box(st, -1.10, 1.10, -0.18, 0.0, 1.08)
			_box(st, -1.10, 1.10, 0.0, 0.92, 0.11, -0.97)
			_q(st, Vector3(-0.99, 0.0, -0.97), Vector3(0.99, 0.0, -0.97), Vector3(0.99, 0.92, -0.97), Vector3(-0.99, 0.92, -0.97), Vector3(0, 0, 1))
			_box(st, -1.14, 1.14, 0.92, 0.98, 0.19, -0.93)
			for sg: float in [-1.0, 1.0]:
				_box(st, sg * 1.045 - 0.055, sg * 1.045 + 0.055, 0.0, 0.92, 0.97)
				_box(st, sg * 1.045 - 0.095, sg * 1.045 + 0.095, 0.92, 0.98, 0.93)
				_sweep(st, sg * 0.75 - 0.09, sg * 0.75 + 0.09, [Vector2(0.0, -0.58), Vector2(0.10, -0.55), Vector2(0.30, -0.38), Vector2(0.62, -0.18), Vector2(0.0, -0.18)])
		"shutter":
			# Klappladen, geöffnet an der Wand: Rahmen mit schräg gestellten Lamellen (Breite und Höhe skaliert)
			_box(st, -0.5, -0.40, 0.0, 1.0, 0.05)
			_box(st, 0.40, 0.5, 0.0, 1.0, 0.05)
			for yy: float in [0.0, 0.47, 0.94]:
				_box(st, -0.40, 0.40, yy, yy + 0.06, 0.05)
			# Die Lamellen überdecken sich, dahinter liegt eine Fläche: Von der Straße schräg nach oben sah man sonst zwischen ihnen die Wand
			_q(st, Vector3(-0.40, 0.03, -0.006), Vector3(0.40, 0.03, -0.006), Vector3(0.40, 0.97, -0.006), Vector3(-0.40, 0.97, -0.006), Vector3(0, 0, -1))
			for i in 14:
				for low: float in [0.052, 0.522]:
					var ly := low + float(i) * 0.0285
					_q(st, Vector3(-0.40, ly, -0.044), Vector3(0.40, ly, -0.044), Vector3(0.40, ly + 0.048, -0.010), Vector3(-0.40, ly + 0.048, -0.010), Vector3(0, 0.6, -0.8))
		"diag":
			# Strebe (Fachwerk), von unten links nach oben rechts im Einheitsfeld
			_rake(st, Vector2(-0.5, 0.0), Vector2(0.5, 0.86), 0.14, 0.04)
		"diagr":
			_rake(st, Vector2(-0.5, 0.86), Vector2(0.5, 0.0), 0.14, 0.04)
		"kamin":
			# Schornsteinschaft, rundum geschlossen, Grundfläche und Höhe 1 (skaliert), Ursprung in der Mitte
			_box(st, -0.5, 0.5, 0.0, 1.0, 1.0, 0.5)
			_q(st, Vector3(-0.5, 0.0, 0.5), Vector3(0.5, 0.0, 0.5), Vector3(0.5, 1.0, 0.5), Vector3(-0.5, 1.0, 0.5), Vector3(0, 0, 1))
		"kaminkopf":
			# Kopf dazu: auskragende Ziegelschichten, Deckplatte und zwei Aufsätze über den Zügen
			var tiers := [[0.54, 0.0, 0.10], [0.58, 0.10, 0.24], [0.62, 0.24, 0.32]]
			for t: Array in tiers:
				_box(st, -t[0], t[0], t[1], t[2], t[0] * 2.0, t[0])
				_q(st, Vector3(-t[0], t[1], t[0]), Vector3(t[0], t[1], t[0]), Vector3(t[0], t[2], t[0]), Vector3(-t[0], t[2], t[0]), Vector3(0, 0, 1))
			for sg: float in [-1.0, 1.0]:
				_lathe(st, sg * 0.24, 0.0, [Vector2(0.17, 0.32), Vector2(0.14, 0.62), Vector2(0.17, 0.66), Vector2(0.10, 0.66), Vector2(0.10, 0.40)], 8, 0.8)
		_:
			if not FacadeRoofs.model(model, st):
				return null
	return _with_lods(model, st)


# Vereinfachte Stufen: Die Zahl ist die Kantenlänge, die auf etwa einen Bildpunkt schrumpft. Bei 1920 Bildpunkten Breite
# wechselt Stufe 1 damit bei rund 55 m und Stufe 2 bei rund 100 m Abstand; mehr Auflösung schiebt die Grenze hinaus.
const LOD_KEYS := [0.075, 0.14]


static func _with_lods(model: String, st: SurfaceTool) -> ArrayMesh:
	## Hängt die vereinfachten Stufen als weitere Punkte an dasselbe Netz und trägt sie als LOD-Indizes ein. So bleibt es
	## bei einem Zeichenaufruf und einem Satz Instanzdaten.
	var arr := st.commit_to_arrays()
	var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var n: PackedVector3Array = arr[Mesh.ARRAY_NORMAL]
	var bb := AABB(v[0], Vector3.ZERO)
	for q in v:
		bb = bb.expand(q)
	var idx := PackedInt32Array(range(v.size()))
	var lods := {}
	for stage in 2:
		var lo := SurfaceTool.new()
		lo.begin(Mesh.PRIMITIVE_TRIANGLES)
		if not _low(lo, model, stage, bb):
			break
		var la := lo.commit_to_arrays()
		var k := v.size()
		v.append_array(la[Mesh.ARRAY_VERTEX])
		n.append_array(la[Mesh.ARRAY_NORMAL])
		lods[LOD_KEYS[stage]] = PackedInt32Array(range(k, v.size()))
	var out := []
	out.resize(Mesh.ARRAY_MAX)
	out[Mesh.ARRAY_VERTEX] = v
	out[Mesh.ARRAY_NORMAL] = n
	out[Mesh.ARRAY_INDEX] = idx
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, out, [], lods)
	Ladetakt.netz(out)
	return mesh


static func _front(st: SurfaceTool, x0: float, x1: float, y0: float, y1: float, z: float) -> void:
	_q(st, Vector3(x0, y0, z), Vector3(x1, y0, z), Vector3(x1, y1, z), Vector3(x0, y1, z), Vector3(0, 0, -1))


static func _strip(st: SurfaceTool, x0: float, x1: float, prof: Array) -> void:
	## Gesimsprofil ohne Stirnseiten
	for i in prof.size() - 1:
		var a: Vector2 = prof[i]
		var b: Vector2 = prof[i + 1]
		var d := (b - a).normalized()
		_q(st, Vector3(x0, a.y, -a.x), Vector3(x1, a.y, -a.x), Vector3(x1, b.y, -b.x), Vector3(x0, b.y, -b.x), Vector3(0, -d.x, -d.y))


static func _arc_band(st: SurfaceTool, half: float, rise: float, seg: int, th: float, z: float, y0 := 0.0) -> void:
	## Bogenband in der Wandebene (Archivolte, Segmentgiebel) als ebene Fläche
	for i in seg:
		var p: Array = []
		for k in 2:
			var ang := PI * (1.0 - float(i + k) / float(seg))
			p.append(Vector2(half * cos(ang), y0 + rise * sin(ang)))
			p.append(Vector2((half + th) * cos(ang), y0 + (rise + th) * sin(ang)))
		_q(st, Vector3(p[0].x, p[0].y, z), Vector3(p[2].x, p[2].y, z), Vector3(p[3].x, p[3].y, z), Vector3(p[1].x, p[1].y, z), Vector3(0, 0, -1))


static func _low(st: SurfaceTool, model: String, stage: int, bb: AABB) -> bool:
	## Vereinfachte Form eines Bauteils: Stufe 0 behält Ober-, Unter- oder Seitenflächen, Stufe 1 nur die Ansicht
	var x0 := bb.position.x
	var x1 := bb.end.x
	var y0 := bb.position.y
	var y1 := bb.end.y
	var zf := bb.position.z
	match model:
		"slab":
			_front(st, x0, x1, y0, y1, zf)
			if stage == 0:
				_q(st, Vector3(x0, y1, 0), Vector3(x1, y1, 0), Vector3(x1, y1, zf), Vector3(x0, y1, zf), Vector3.UP)
		"jamb", "jambr", "pil", "shutter", "cart", "panel":
			_front(st, x0, x1, y0, y1, zf * (0.8 if model != "panel" else 0.5))
			if stage == 0 and model != "panel":
				_q(st, Vector3(x0, y0, 0), Vector3(x0, y1, 0), Vector3(x0, y1, zf), Vector3(x0, y0, zf), Vector3(-1, 0, 0))
				_q(st, Vector3(x1, y0, 0), Vector3(x1, y1, 0), Vector3(x1, y1, zf), Vector3(x1, y0, zf), Vector3(1, 0, 0))
		"sill", "band", "cornice":
			var hh := y1 - y0
			if stage == 0:
				_strip(st, x0, x1, [Vector2(-zf * 0.35, y0), Vector2(-zf, y0 + hh * 0.62), Vector2(-zf, y0 + hh * 0.8), Vector2(0.0, y1)])
			else:
				_strip(st, x0, x1, [Vector2(-zf * 0.5, y0), Vector2(-zf, y0 + hh * 0.85)])
		"lintel", "cap", "base":
			if stage == 0:
				_strip(st, x0, x1, [Vector2(-zf * 0.6, y0), Vector2(-zf, y1), Vector2(0.0, y1)])
			else:
				_front(st, x0, x1, y0, y1, zf * 0.8)
		"key", "console", "bracket":
			_front(st, x0, x1, y0, y1, zf * 0.8)
			if stage == 0:
				_q(st, Vector3(x0, y0, 0), Vector3(x0, y1, 0), Vector3(x0, y1, zf), Vector3(x0, y0, zf * 0.4), Vector3(-1, 0, 0))
				_q(st, Vector3(x1, y0, 0), Vector3(x1, y1, 0), Vector3(x1, y1, zf), Vector3(x1, y0, zf * 0.4), Vector3(1, 0, 0))
		"dentil":
			if stage == 0:
				for i in 6:
					var x := -0.375 + float(i) * 0.15
					_front(st, x - 0.04, x + 0.04, y0, y1, zf)
			else:
				_front(st, x0, x1, y0, y1, zf * 0.4)
		"arch":
			_arc_band(st, 0.5, 0.5, 8 if stage == 0 else 6, 0.10, zf * 0.8)
			if stage == 0:
				for i in 8:
					var a0 := PI * float(i) / 8.0
					var a1 := PI * float(i + 1) / 8.0
					var am := (a0 + a1) * 0.5
					_q(st, Vector3(0.5 * cos(a0), 0.5 * sin(a0), 0), Vector3(0.5 * cos(a1), 0.5 * sin(a1), 0), Vector3(0.5 * cos(a1), 0.5 * sin(a1), zf * 0.8),
						Vector3(0.5 * cos(a0), 0.5 * sin(a0), zf * 0.8), Vector3(-cos(am), -sin(am), 0))
		"arch_seg":
			_arc_band(st, 0.5, 0.17, 4 if stage == 0 else 3, 0.12, zf)
		"ped_tri", "ped_broken":
			_strip(st, -0.5, 0.5, [Vector2(0.10, 0.0), Vector2(0.17, 0.065)])
			for sg: float in [-1.0, 1.0]:
				_q(st, Vector3(0.5 * sg, 0.07, -0.15), Vector3(0.0, 0.30, -0.15), Vector3(0.0, 0.375, -0.15), Vector3(0.5 * sg, 0.145, -0.15), Vector3(0, 0, -1))
				if stage == 0:
					_q(st, Vector3(0.5 * sg, 0.145, 0), Vector3(0.0, 0.375, 0), Vector3(0.0, 0.375, -0.15), Vector3(0.5 * sg, 0.145, -0.15), Vector3(0.42 * sg, 0.91, 0))
			if stage == 0:
				_q(st, Vector3(-0.46, 0.06, -0.05), Vector3(0.46, 0.06, -0.05), Vector3(0.0, 0.30, -0.05), Vector3(0.0, 0.30, -0.05), Vector3(0, 0, -1))
		"ped_seg":
			_strip(st, -0.5, 0.5, [Vector2(0.10, 0.0), Vector2(0.17, 0.065)])
			_arc_band(st, 0.5, 0.20, 5 if stage == 0 else 3, 0.07, -0.15, 0.07)
			if stage == 0:
				_front(st, -0.36, 0.36, 0.06, 0.20, -0.05)
		"baluster":
			_front(st, -0.5, 0.5, 0.0, 0.07, -0.10)
			_front(st, -0.5, 0.5, 0.52, 0.60, -0.11)
			for i in 5:
				_front(st, -0.44 + float(i) * 0.2, -0.36 + float(i) * 0.2, 0.07, 0.52, -0.07)
			if stage == 0:
				_q(st, Vector3(-0.5, 0.6, 0), Vector3(0.5, 0.6, 0), Vector3(0.5, 0.6, -0.11), Vector3(-0.5, 0.6, -0.11), Vector3.UP)
		"railing":
			_front(st, -0.5, 0.5, 0.94, 1.0, -0.04)
			_front(st, -0.5, 0.5, 0.06, 0.10, -0.03)
			for i in (9 if stage == 0 else 4):
				var rx := -0.47 + float(i) * (0.1175 if stage == 0 else 0.3133)
				var hw := 0.008 if stage == 0 else 0.013
				_front(st, rx - hw, rx + hw, 0.10, 0.94, -0.026)
		"vase":
			_lathe(st, 0.0, 0.0, [Vector2(0.16, 0.0), Vector2(0.08, 0.18), Vector2(0.26, 0.55), Vector2(0.0, 1.0)], 6 if stage == 0 else 4)
		_:
			return false
	return true


# --- Haustür: Blätter mit Rahmen, vertieften Füllungen und Oberlicht (Gewände und Beschläge kommen aus door_portal.glb) ---
const DOOR_LEAVES := 3


static func door_leaf(variant: int, glass: bool) -> ArrayMesh:
	## Türblätter im Maß der Öffnung (1,30 m breit, 0,32 bis 3,0 m): Rahmenhölzer 7 cm vor den Füllungen, abgeplattete
	## Spiegel. glass = nur die Scheiben. Texturkoordinaten in Metern wie im Vorbildmodell (Maserung senkrecht).
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	const ZF := -0.105
	const ZB := -0.032
	# Felder je Flügel von unten nach oben: [Unterkante, Oberkante, 1 = verglast]
	var fields: Array = [[[0.46, 1.02, 0], [1.16, 2.50, 0]], [[0.46, 1.10, 0], [1.40, 2.50, 1]], [[0.46, 0.86, 0], [0.98, 1.30, 0], [1.42, 2.50, 0]]][variant % DOOR_LEAVES]
	for sg: float in [-1.0, 1.0]:
		var xa := minf(sg * 0.012, sg * 0.645)
		var xb := maxf(sg * 0.012, sg * 0.645)
		var ia := xa + 0.105
		var ib := xb - 0.105
		if not glass:
			_dq(st, xa, ia, 0.32, 2.62, ZF)
			_dq(st, ib, xb, 0.32, 2.62, ZF)
		var y := 0.32
		for f: Array in fields:
			if not glass:
				_dq(st, ia, ib, y, f[0], ZF)
			_door_field(st, ia, ib, f[0], f[1], ZF, ZB, int(f[2]) == 1, glass)
			y = f[1]
		if not glass:
			_dq(st, ia, ib, y, 2.62, ZF)
	if glass:
		_dq(st, -0.60, 0.60, 2.74, 3.0, -0.035)
	else:
		_dbox(st, -0.032, 0.032, 0.34, 2.60, ZF, ZF - 0.022)          # Schlagleiste
		_dbox(st, -0.65, 0.65, 0.32, 0.45, ZF, ZF - 0.018)            # Sockelbrett
		_dbox(st, -0.65, 0.65, 2.60, 2.73, 0.0, ZF - 0.03)            # Kämpfer
		for x: float in [-0.62, 0.0, 0.62]:
			_dbox(st, x - 0.025, x + 0.025, 2.73, 3.0, 0.0, -0.075)
	st.generate_tangents()
	return st.commit()


static func _dv(st: SurfaceTool, pts: Array, n: Vector3) -> void:
	var o: Array = [0, 1, 2, 0, 2, 3] if ((pts[1] as Vector3) - pts[0]).cross((pts[2] as Vector3) - pts[0]).dot(n) < 0.0 else [0, 2, 1, 0, 3, 2]
	for i: int in o:
		var p: Vector3 = pts[i]
		st.set_normal(n)
		st.set_uv(Vector2(-p.x + p.z, 1.0 - p.y + p.z))
		st.add_vertex(p)


static func _dq(st: SurfaceTool, x0: float, x1: float, y0: float, y1: float, z: float) -> void:
	if x1 - x0 > 0.001 and y1 - y0 > 0.001:
		_dv(st, [Vector3(x0, y0, z), Vector3(x1, y0, z), Vector3(x1, y1, z), Vector3(x0, y1, z)], Vector3(0, 0, -1))


static func _dbox(st: SurfaceTool, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> void:
	_dq(st, x0, x1, y0, y1, z1)
	_dv(st, [Vector3(x0, y1, z0), Vector3(x1, y1, z0), Vector3(x1, y1, z1), Vector3(x0, y1, z1)], Vector3.UP)
	_dv(st, [Vector3(x0, y0, z0), Vector3(x1, y0, z0), Vector3(x1, y0, z1), Vector3(x0, y0, z1)], Vector3.DOWN)
	_dv(st, [Vector3(x0, y0, z0), Vector3(x0, y1, z0), Vector3(x0, y1, z1), Vector3(x0, y0, z1)], Vector3.LEFT)
	_dv(st, [Vector3(x1, y0, z0), Vector3(x1, y1, z0), Vector3(x1, y1, z1), Vector3(x1, y0, z1)], Vector3.RIGHT)


static func _dring(st: SurfaceTool, x0: float, x1: float, y0: float, y1: float, i0: float, z0: float, i1: float, z1: float) -> void:
	## Rahmen zwischen zwei ineinanderliegenden Rechtecken (Einzug i0 in Tiefe z0, Einzug i1 in Tiefe z1)
	var a := [Vector3(x0 + i0, y0 + i0, z0), Vector3(x1 - i0, y0 + i0, z0), Vector3(x1 - i0, y1 - i0, z0), Vector3(x0 + i0, y1 - i0, z0)]
	var b := [Vector3(x0 + i1, y0 + i1, z1), Vector3(x1 - i1, y0 + i1, z1), Vector3(x1 - i1, y1 - i1, z1), Vector3(x0 + i1, y1 - i1, z1)]
	var side := [Vector3.UP, Vector3.LEFT, Vector3.DOWN, Vector3.RIGHT]
	for k in 4:
		var m := (k + 1) % 4
		# Neigung: geht die Fläche nach innen zurück, schaut sie zur Mitte, sonst nach außen
		var n := (Vector3(0, 0, -1) * (i1 - i0) + (side[k] as Vector3) * (z1 - z0)).normalized()
		_dv(st, [a[k], a[m], b[m], b[k]], n)


static func _door_field(st: SurfaceTool, x0: float, x1: float, y0: float, y1: float, zf: float, zb: float, glazed: bool, glass: bool) -> void:
	if glazed:
		if glass:
			_dq(st, x0, x1, y0, y1, zb)
			return
		_dring(st, x0, x1, y0, y1, 0.0, zf, 0.015, zb)
		_dbox(st, (x0 + x1) * 0.5 - 0.012, (x0 + x1) * 0.5 + 0.012, y0, y1, zb, zb - 0.03)
		for k in [1, 2]:
			var y := lerpf(y0, y1, float(k) / 3.0)
			_dbox(st, x0, x1, y - 0.012, y + 0.012, zb, zb - 0.03)
		return
	if glass:
		return
	_dring(st, x0, x1, y0, y1, 0.0, zf, 0.022, zb)                       # Kehle vom Rahmen zur Füllung
	_dring(st, x0, x1, y0, y1, 0.022, zb, 0.060, zb)
	_dring(st, x0, x1, y0, y1, 0.060, zb, 0.095, zb - 0.030)            # abgeplatteter Spiegel
	_dq(st, x0 + 0.095, x1 - 0.095, y0 + 0.095, y1 - 0.095, zb - 0.030)


# --- Raster ---------------------------------------------------------------------------------------------
static func _h11(p: float) -> float:
	p = fposmod(p * 0.1031, 1.0)
	p *= p + 33.33
	p *= p + p
	return fposmod(p, 1.0)


static func _fr(x: float) -> float:
	return x - floor(x)


static func _h21(px: float, py: float) -> float:
	var p3 := Vector3(_fr(px * 0.1031), _fr(py * 0.1031), _fr(px * 0.1031))
	var dd := p3.dot(Vector3(p3.y, p3.z, p3.x) + Vector3(33.33, 33.33, 33.33))
	p3 += Vector3(dd, dd, dd)
	return _fr((p3.x + p3.y) * p3.z)


static func shape_code(all: int, eg := -1, row1 := -1, top := -1, mull := 1) -> int:
	## Fensterform je Reihe (0 gerade, 1 Segmentbogen, 2 Rundbogen) und Teilung der Flügel, gepackt für den Shader.
	## Teilung: 0 einteilig, 1 Kämpfer mit zwei Flügeln, 2 zweiflügelig, 3 steinernes Fensterkreuz, 4 Sprossen,
	## 5 breiter und schmaler Flügel, 6 feine Galerieverglasung, 7 Industrieverglasung
	return all + 4 * (all if eg < 0 else eg) + 16 * (all if row1 < 0 else row1) + 64 * (all if top < 0 else top) + 256 * mull


static func grid(style: int, era: int, seed: float, fh: float, h := 12.0) -> Dictionary:
	## Achsmaß (pitch), Fensterbreite, -höhe und Brüstungshöhe über dem Fußboden, Formen
	var h1 := _h11(seed * 91.7)
	var h2 := _h11(seed * 13.1)
	var g := {"pitch": 2.7, "ww": 1.15, "wh": 1.6, "wy": 0.85, "shape": shape_code(0), "plain": false}
	match style:
		2:
			# WBS 70: Plattenraster 6,0 m, zwei Achsen je Platte
			g = {"pitch": 3.0, "ww": 1.3 if h1 < 0.5 else 1.75, "wh": 1.40, "wy": 0.88, "shape": shape_code(0, -1, -1, -1, 5), "plain": true}
			return g
		4:
			var band := h2 < 0.35                                      # Fensterbänder statt raumhoher Verglasung
			g = {"pitch": lerpf(1.25, 1.6, h1), "ww": 0.0, "wh": fh - (1.45 if band else 0.75), "wy": 0.9 if band else 0.30, "shape": shape_code(0, -1, -1, -1, 0), "plain": true}
			g["ww"] = float(g["pitch"]) - 0.07
			return g
		5:
			if h < 3.6:
				return {"pitch": 2.7, "ww": 2.35, "wh": minf(2.05, h - 0.35), "wy": 0.04, "shape": shape_code(0, -1, -1, -1, 0), "plain": true}      # Garagenreihe
			var old := era <= 10
			return {"pitch": lerpf(3.4, 4.6, h1) if old else lerpf(4.5, 6.5, h1), "ww": 2.0 if old else 2.6, "wh": clampf(fh * 0.5, 1.2, 3.2), "wy": clampf(fh * 0.28, 0.9, 1.8),
				"shape": shape_code(1 if old else 0, -1, -1, -1, 7), "plain": true}
		7:
			return {"pitch": 1.25, "ww": 0.72, "wh": 1.02, "wy": 0.38, "shape": shape_code(0, -1, -1, -1, 2), "plain": true}
	if era == 0:
		era = 1 if style == 1 else (6 if style == 6 else (8 if style == 3 else 4))
	var hi := maxf(fh, 2.3)
	match era:
		1:      # Barock
			g["pitch"] = lerpf(2.5, 3.3, h1); g["ww"] = 1.18; g["wh"] = hi * 0.56; g["wy"] = hi * 0.24
			g["shape"] = shape_code(0 if h2 < 0.6 else 1, 2 if h2 < 0.45 else 1, -1, -1, 4)
		2:      # Klassizismus/Biedermeier
			g["pitch"] = lerpf(2.5, 3.0, h1); g["ww"] = 1.10; g["wh"] = hi * 0.54; g["wy"] = hi * 0.24
			g["shape"] = shape_code(0, 2 if h2 < 0.35 else 0, -1, -1, 4)
		3:      # Dresdner Schule (Semper, Nicolai): Rundbogen in der Beletage
			g["pitch"] = lerpf(2.8, 3.5, h1); g["ww"] = 1.18; g["wh"] = hi * 0.58; g["wy"] = hi * 0.23
			g["shape"] = shape_code(0, 2, 2, 0, 1)
		4, 5, 13:
			g["pitch"] = lerpf(2.4, 3.0, h1) if era == 4 else lerpf(2.7, 3.4, h1)
			g["ww"] = lerpf(1.05, 1.22, h2); g["wh"] = hi * 0.56; g["wy"] = hi * 0.225
			g["shape"] = shape_code(0, 1 if h2 < 0.4 else 0)      # Sandsteingewände haben gerade Stürze, flache Bögen gibt es im Erdgeschoss
		6:
			g["pitch"] = lerpf(2.5, 3.1, h1); g["ww"] = 1.15; g["wh"] = hi * 0.55; g["wy"] = hi * 0.23
			g["shape"] = shape_code(0)                 # gerade Stürze wie an den meisten Löbtauer Klinkerhäusern, Bögen nur nach Vorgabe (shape)
		7:      # Jugendstil/Reform: breitere Fenster
			g["pitch"] = lerpf(2.7, 3.6, h1); g["ww"] = lerpf(1.25, 1.55, h2); g["wh"] = hi * 0.53; g["wy"] = hi * 0.25
			g["shape"] = shape_code(0, 1 if h2 < 0.5 else 0)
		8:      # Weimarer Zeit: liegende Formate
			g["pitch"] = lerpf(2.8, 3.7, h1); g["ww"] = lerpf(1.35, 1.75, h2); g["wh"] = 1.38; g["wy"] = 0.90; g["plain"] = true
			g["shape"] = shape_code(0, -1, -1, -1, 2)
		9:      # 1933–45
			g["pitch"] = lerpf(2.6, 3.4, h1); g["ww"] = 1.15; g["wh"] = 1.45; g["wy"] = 0.87; g["plain"] = true
			g["shape"] = shape_code(0, -1, -1, -1, 4)
		10:     # Wiederaufbau 1950er
			g["pitch"] = lerpf(2.7, 3.4, h1); g["ww"] = 1.30; g["wh"] = 1.58; g["wy"] = 0.85; g["plain"] = true
			g["shape"] = shape_code(0, -1, -1, -1, 2)
		11:
			g["pitch"] = lerpf(2.5, 3.2, h1); g["ww"] = lerpf(1.2, 1.6, h2); g["wh"] = 1.40; g["wy"] = 0.87; g["plain"] = true
			g["shape"] = shape_code(0, -1, -1, -1, 5)
		12:     # nach 1990: bodentiefe Fenster
			g["pitch"] = lerpf(2.6, 3.8, h1); g["ww"] = lerpf(1.1, 1.5, h2); g["wh"] = 2.25; g["wy"] = 0.12; g["plain"] = true
			g["shape"] = shape_code(0, -1, -1, -1, 0 if h2 < 0.4 else 5)
		14:     # Dorfkern: kleine Fenster
			g["pitch"] = lerpf(2.2, 2.9, h1); g["ww"] = 0.92; g["wh"] = 1.22; g["wy"] = 0.88; g["plain"] = true
			g["shape"] = shape_code(0, -1, -1, -1, 4)
		16:     # barocke Galerie: Rundbogenfenster über fast die ganze Höhe
			g["pitch"] = 4.4; g["ww"] = 2.3; g["wh"] = hi * 0.74; g["wy"] = hi * 0.10; g["shape"] = shape_code(2, -1, -1, -1, 6)
		17:     # Kirchen: schlanke hohe Rundbogenfenster
			g["pitch"] = clampf(hi * 0.42, 3.2, 5.6); g["ww"] = clampf(hi * 0.15, 0.9, 2.0); g["wh"] = hi * 0.60; g["wy"] = hi * 0.20; g["shape"] = shape_code(2, -1, -1, -1, 6)
		18:     # Sandsteinbauten: hohe Säle, Rundbögen im Sockelgeschoss
			g["pitch"] = 3.9; g["ww"] = 1.55; g["wh"] = hi * 0.56; g["wy"] = hi * 0.22; g["shape"] = shape_code(0, 2, 0, 2, 1)
		19:     # Schloss: gekuppelt wirkende Kreuzstockfenster
			g["pitch"] = 3.5; g["ww"] = 1.45; g["wh"] = hi * 0.50; g["wy"] = hi * 0.24; g["shape"] = shape_code(0, 0, 0, 0, 3)
	# alles muss zwischen Fußboden und Decke passen (niedrige Geschosse, Dorfhäuser)
	g["wh"] = minf(float(g["wh"]), hi - float(g["wy"]) - 0.22)
	if float(g["wh"]) < 0.8:
		g["wy"] = maxf(hi - 1.30, 0.3)
		g["wh"] = minf(0.95, hi - float(g["wy"]) - 0.15)
	return g


# --- Verteilung an einer Wandkante -------------------------------------------------------------------
class Out:
	## Sammelt Bauteile einer Fassade: out[[modell, zelle]] = [Array[Transform3D], Array[Color]]
	var out: Dictionary
	var cell_of: Callable
	var p0: Vector2
	var e: Vector2
	var nrm: Vector3
	var basis: Basis
	var cols := {}
	var plain := false          # keine Klappläden (öffentliche Bauten)
	var doors: Array = []       # Balkontüren dieses Wandstücks: Vector2(Lauf, Fußbodenhöhe)
	var high := INF             # hier endet die Wand unter einem tiefer herabgezogenen Dach
	var low := -INF             # darunter steht ein Nachbarteil: dort keine Bauteile (sie ragten durch dessen Wand)
	var open: Array = []        # Durchfahrten: Vector3(Anfang, Ende, Oberkante)

	func put(model: String, tone: String, along: float, y: float, sx: float, sy: float, sz := 1.0, zoff := 0.0) -> void:
		if not doors.is_empty() and (model == "sill" or model == "console"):
			for d: Vector2 in doors:
				if absf(d.x - along) < 0.9 and y > d.y - 0.3 and y < d.y + 1.3:
					return                                # Balkontür statt Fenster: keine Bank davor
		if model == "box" and sz <= 0.16 and absf(zoff) < 0.05:
			model = "slab"
		if y < low:
			if sy < 1.5 or y + sy < low + 0.6:
				return
			sy -= low - y
			y = low
		if y + sy > high:
			if y > high - 0.4 or model != "slab" and model != "box":
				return
			sy = high - y
		for op: Vector3 in open:
			# Nichts darf in einer Durchfahrt stehen: Gesimse enden am Gewände, senkrechte Glieder setzen erst über dem Sturz an
			var half := absf(sx) * 0.5 if model != "jamb" and model != "jambr" else 0.065
			if y > op.z - 0.02 or along + half < op.x + 0.02 or along - half > op.y - 0.02:
				continue
			if model != "box" and model != "slab" and model != "band":
				return
			if model != "band" and sy > 1.5 and half < 0.6:
				sy -= op.z + 0.2 - y
				y = op.z + 0.2
				if sy < 0.3:
					return
				continue
			for r: Vector2 in [Vector2(along - half, op.x - 0.2), Vector2(op.y + 0.2, along + half)]:
				if r.y - r.x > 0.15:
					put(model, tone, (r.x + r.y) * 0.5, y, r.y - r.x, sy, sz, zoff)
			return
		var wp := p0 + e * along
		var key := ["fr_%s_%s" % [model, "m" if cols.has(tone) else tone], cell_of.call(wp)]
		var rec: Array = out.get(key, [])
		if rec.is_empty():
			rec = [[], []]
			out[key] = rec
		(rec[0] as Array).append(Transform3D(basis.scaled_local(Vector3(sx, sy, sz)), Vector3(wp.x, y, wp.y) + nrm * (0.01 + zoff)))
		(rec[1] as Array).append(cols.get(tone, Color.WHITE))


static func _tones(p: Dictionary) -> Dictionary:
	## Farben und Oberflächen der mineralischen Töne für dieses Haus (Alpha = Oberfläche / 8)
	var stone: bool = (int(p["flags"]) & BuildingFix.F_STONE) != 0
	var t: Color = p["trim"]
	# Nachkommateil 0,85 statt 0,5: nachts angestrahlt (Monumentalbauten, Kirchen, Schloss)
	var lit := 0.35 if int(p["era"]) >= 16 and (int(p["flags"]) & BuildingFix.F_CLEAN) != 0 else 0.0
	t.a = ((7.5 if stone else 1.5) + lit) / 8.0
	var s := t if stone else Color(0.70, 0.64, 0.54, (7.5 + lit) / 8.0)
	var c: Color = (p["wall"] as Color).lerp(Color(0.80, 0.79, 0.76), 0.6)
	c.a = 5.5 / 8.0
	var v := (p["wall"] as Color).darkened(0.10)      # Formsteine aus demselben Klinker wie die Wand
	v.a = 4.5 / 8.0
	var res := {"w": t, "k": t, "s": s, "c": c, "v": v}
	for k in TONES:
		var q: Color = TONES[k][0]
		q.a = (float(TONES[k][1]) + 0.5) / 8.0
		res[k] = q
	return res


static func raised(p: Dictionary, ground: float) -> float:
	## Um so viel rückt die Brüstung im Erdgeschoss nach oben, wenn der Gehweg (absolute Höhe) höher liegt als der Fußboden.
	## Gleiche Regel wie im Fassaden-Shader
	if int(p["era"]) >= 16 or int(p["style"]) == 5 and float(p["h"]) < 3.6:
		return 0.0
	var up := ground + 0.30 - (float(p["gref"]) + float(p["y0"]) + float(p["wy"]))
	return up if up > 0.0 and up < 1.15 and float(p["wh"]) - up > 1.1 else 0.0


static func _in_opening(seg: Dictionary, along: float, half: float) -> bool:
	## Liegt ein Teil dieser halben Breite ganz oder teilweise in einer Durchfahrt des Wandstücks?
	for op: Vector3 in seg.get("open", []):
		if along + half > op.x and along - half < op.y:
			return true
	return false


static func _axes_of(p: Dictionary, run: Dictionary, seg: Dictionary) -> Array:
	## Ganz auf dem Wandstück liegende Fensterachsen: [Lauf, Spalte im Raster]
	var cols: Array = []
	var pitch: float = run["pitch"]
	var acc: float = seg["acc"]
	var ln: float = seg["ln"]
	var hw := float(p["ww"]) * 0.5 + 0.1
	for col in range(maxi(int(floor(acc / pitch)), 0), mini(int(floor((acc + ln) / pitch)), int(run["n"]) - 1) + 1):
		var along := (float(col) + 0.5) * pitch - acc
		if along - hw >= 0.0 and along + hw <= ln:
			cols.append([along, col])
	return cols


static func erkers(p: Dictionary, run: Dictionary, seg: Dictionary, main: bool) -> Array:
	## Erker dieses Wandstücks: [[Nummer der Achse auf dem Wandstück, Bauform, unterstes, oberstes Geschoss, Lauf], ...]. Auch die Balkone
	## (buildings.gd) richten sich danach, sonst hingen sie im Erker. Gebaut werden nur belegte Erker (FacadeVorgaben).
	var res: Array = []
	var top_row := int(p["rows"]) - 1
	var era: int = p["era"]
	if not enabled or not FacadeVorgaben.on(p, "erker") or top_row < 1 or not (int(p["style"]) in [0, 1, 3, 6]) or seg["nowin"] or seg["hid"]:
		return res
	var ground := float(p["gref"]) + minf(seg["ga"], seg["gb"])
	if float(seg["bot"]) >= ground + 0.1 or float(seg["wmin"]) >= float(p["gref"]) - 0.2:
		return res
	var cols := _axes_of(p, run, seg)
	var seed: float = p["seed"]
	var kind := "erker_box" if era == 10 or era == 7 and _h11(seed * 5.3) >= 0.5 else "erker"
	if FacadeVorgaben.listed(p, "erker"):
		var given: Dictionary = run.get("v_erker", {})
		for i in cols.size():
			if given.has(cols[i][1]):
				var q: Array = given[cols[i][1]]
				var r0 := maxi(int(q[2]), 1) if q.size() > 2 else 1
				var r1 := mini(int(q[3]), top_row) if q.size() > 3 else mini(2, top_row)
				if r1 >= r0:
					res.append([i, kind, r0, r1, cols[i][0]])
		return res
	var ncol := cols.size()
	if not main or ncol < 4 or top_row < 2 or not (era in [4, 5, 7, 10, 13]) or p.get("shopfront", false):
		return res
	# belegt, Lage unbekannt: Jugendstil und 1950er in der Mitte, Gründerzeit in der zweiten Achse von außen
	var c := ncol / 2 if era in [7, 10] else (1 if _h11(seed * 7.7) < 0.5 else ncol - 2)
	res.append([c, kind, 1, mini(3 if era == 7 else 2, top_row), cols[c][0]])
	return res


static func _plain_wall(p: Dictionary) -> bool:
	## Wände ohne plastischen Schmuck: andere Bauweisen und zu niedrige Häuser
	var era: int = p["era"]
	if not enabled or not (int(p["style"]) in [0, 1, 3, 6]) or era == 11 or era == 15:
		return true
	return float(p["h"]) < (4.6 if era >= 7 else 6.5)         # Siedlungs-, Dorf- und Reformbauten sind oft nur zweigeschossig


static func gutter(out: Dictionary, cell_of: Callable, p: Dictionary, seg: Dictionary) -> void:
	## Dachrinne (Zinkblech) vor der Traufe eines Steildachs, an fast jedem Haus vorhanden und von der Straße aus gut zu sehen. Sie läuft
	## an Hausecken und Vorsprüngen um: seg.mitre (Buildings._cornice) nennt die Längung an beiden Enden, seg.sc den Maßstab des
	## Gesimses.
	var ln: float = seg["ln"]
	if not seg.has("mitre") or seg.has("on") or _plain_wall(p) or int(p["era"]) >= 16:
		return
	var mi: Vector3 = seg["mitre"]
	if ln < 1.6 and mi.z < 0.5:
		return
	var y := minf(float(p["gref"]) + float(p["h"]), seg.get("top", INF)) + 0.02
	if y < float(seg["wmin"]):
		return                                           # davor steht ein höherer Nachbarteil
	var off := cornice_out(p["style"], 10 if p.get("bare", false) else int(p["era"])) * float(seg["sc"])
	# Außenecke: beide Rinnen bis zur äußeren Kante. Innenecke: nur bis zur inneren, sonst bliebe dort ein Spalt
	var x0 := -mi.x * (off + (0.14 if mi.x > 0.0 else 0.0))
	var x1 := ln + mi.y * (off + (0.14 if mi.y > 0.0 else 0.0))
	if x1 - x0 < 0.04:
		return
	var nrm: Vector3 = seg["nrm"]
	var a: Vector2 = seg["a"]
	var c := a + ((seg["b"] as Vector2) - a) / ln * ((x0 + x1) * 0.5)
	var key := ["fr_box_z", cell_of.call(c)]
	var rec: Array = out.get(key, [])
	if rec.is_empty():
		rec = [[], []]
		out[key] = rec
	var basis := Basis(Vector3.UP.cross(-nrm).normalized(), Vector3.UP, -nrm)
	(rec[0] as Array).append(Transform3D(basis.scaled_local(Vector3(x1 - x0, 0.11, 0.13)), Vector3(c.x, y, c.y) + nrm * (0.01 + off)))
	(rec[1] as Array).append(Color.WHITE)


static func edge(out: Dictionary, cell_of: Callable, p: Dictionary, run: Dictionary, seg: Dictionary, pitched: bool, has_shop: bool, main: bool) -> void:
	## Trägt die Bauteile eines Wandstücks in out ein. p = Fassadenplan (BuildingFix), run = Fensterraster des
	## Wandzugs, seg = Teilstück davon. main = Straßenseite mit Haustür.
	var style: int = p["style"]
	var era: int = p["era"]
	var ln: float = seg["ln"]
	if ln < 2.6 or seg["hid"] or _plain_wall(p):
		return
	var height: float = p["h"]
	var seed: float = p["seed"]
	var fh: float = p["fh"]
	var gref: float = p["gref"]
	var f0: float = gref + float(p["y0"])        # Fußboden des Erdgeschosses
	var rows: int = p["rows"]
	var pitch: float = run["pitch"]
	var ww: float = p["ww"]
	var wh: float = p["wh"]
	var wy: float = p["wy"]
	var acc: float = seg["acc"]
	var h3 := _h11(seed * 7.7)
	var h4 := _h11(seed * 5.3)                  # Rezept
	if era == 10 and style == 1:
		h4 = 0.2                                  # Sandsteinbauten der 1950er (Altmarkt): immer Nationale Tradition
	var o := Out.new()
	o.out = out
	o.cell_of = cell_of
	o.p0 = seg["a"]
	o.plain = p.get("plain", false)
	o.e = ((seg["b"] as Vector2) - (seg["a"] as Vector2)) / ln
	o.nrm = seg["nrm"]
	o.basis = Basis(Vector3.UP.cross(-o.nrm).normalized(), Vector3.UP, -o.nrm)
	o.cols = _tones(p)
	var top := gref + height
	if not seg.has("on"):
		top = minf(top, seg.get("top", top))          # Traufe dieser Seite
	var att: float = p["att"]
	var wmin: float = seg["wmin"]
	o.low = wmin
	o.high = float(seg.get("top", INF)) + (0.0 if seg.has("on") else 0.6)          # Rinne und Schneefang sitzen knapp über der Traufe
	var wmax: float = seg.get("wmax", INF)
	o.doors = seg.get("doors", [])
	o.open = seg.get("open", [])
	var ga: float = seg["ga"]
	var gb: float = seg["gb"]
	var ground := gref + minf(ga, gb)
	var on_ground: bool = seg["bot"] < ground + 0.1
	var first: bool = seg["first"]
	var last: bool = seg["last"]
	# Fallrohr (Zinkblech) an Steildächern, an einem Ende der Fassade bis zum Boden. Die Rinne setzt gutter()
	var eaves: bool = pitched and not seg.has("on")          # sonst geht die Wand nach oben weiter (FacadeGables.mark)
	if eaves and era < 16 and ln >= 3.0:
		var hp := _h11(seed * 17.3 + 0.37)
		if hp > 0.25 and on_ground and not seg["nowin"] and ln >= 5.0:
			var pa := 0.16 if hp > 0.62 else ln - 0.16
			if ((hp > 0.62 and first) or (hp <= 0.62 and last)) and not _in_opening(seg, pa, 0.1):
				o.put("box", "z", pa, ground + 0.25, 0.10, top - ground - att - 0.25, 0.10, 0.03)
				o.put("box", "z", pa, top - att - 0.05, 0.13, 0.22, 0.14, 0.02)          # Einlaufkasten
				o.put("box", "i", pa, ground, 0.12, 0.26, 0.12, 0.03)                     # Standrohr (Guss)
		elif seg.get("lot1", false) and on_ground and not _in_opening(seg, ln, 0.1):
			# Grenze zweier Häuser im Block: das Fallrohr steht in der Fuge
			o.put("box", "z", ln, ground + 0.25, 0.10, top - ground - att - 0.25, 0.10, 0.03)
			o.put("box", "z", ln, top - att - 0.05, 0.13, 0.22, 0.14, 0.02)
			o.put("box", "i", ln, ground, 0.12, 0.26, 0.12, 0.03)
	if seg["nowin"]:
		return
	# Fensterachsen dieses Stücks: Mitte entlang der Kante, Spalte im Raster
	var cols := _axes_of(p, run, seg)
	if cols.is_empty() or rows < 1:
		return
	var ncol := cols.size()
	var top_row := rows - 1
	var mid := ncol / 2
	var door: float = run["door"]
	var door_col := int(floor(door / pitch)) if door >= 0.0 else -1
	var y_eave := top - att
	var full := on_ground and rows >= 2 and wmin < gref - 0.2           # volle Fassade ohne Anbau davor
	var g_at := func(along: float) -> float: return gref + lerpf(ga, gb, clampf(along / ln, 0.0, 1.0))
	# Fenster sichtbar? Gleiche Regel wie im Shader: ganz über Gelände und Nachbardach
	var gap: Vector2 = seg.get("gap", Vector2.ZERO)
	var vis := func(along: float, r: int) -> bool:
		if r == 0 and gap.y > 0.0 and absf(acc + along - gap.x) <= gap.y + ww * 0.5:
			return false                                  # Durchfahrt: hier hat auch der Shader kein Fenster
		var yb := f0 + float(r) * fh + wy + (raised(p, float(g_at.call(along))) if r == 0 else 0.0)
		return yb > float(g_at.call(along)) + 0.25 and yb > wmin + 0.15 and yb < wmax
	# Kellerfenster im Sockel (liegend, vergittert) unter jeder zweiten Achse: an fast allen unterkellerten Häusern
	if era <= 10 and era != 1 and not has_shop and full and height >= 6.0 and not p.has("cellar"):
		var koff := int(seed * 97.0) % 2
		for cc in cols:
			var ka: float = cc[0]
			var kg: float = g_at.call(ka)
			if (int(cc[1]) + koff) % 2 != 0 or int(cc[1]) == door_col or f0 + wy - kg < 1.05 or _in_opening(seg, ka, 0.7):
				continue
			o.put("box", "s", ka, kg + 0.10, 0.90, 0.44, 0.085)
			o.put("box", "i", ka, kg + 0.15, 0.74, 0.34, 0.095)
			for gi in 4:
				o.put("box", "z", ka - 0.27 + 0.18 * float(gi), kg + 0.15, 0.02, 0.34, 0.11)
	# Schneefanggitter über der Traufe steiler Dächer zur Straße
	if eaves and era <= 10 and ln >= 6.0 and _h11(seed * 31.7) > 0.4:
		o.put("box", "i", ln * 0.5, top + 0.26, ln - 0.6, 0.025, 0.025, -0.34)
		o.put("box", "i", ln * 0.5, top + 0.38, ln - 0.6, 0.025, 0.025, -0.38)
		var nst := maxi(2, int(ln / 1.6))
		for si in nst + 1:
			o.put("box", "i", 0.3 + (ln - 0.6) * float(si) / float(nst), top + 0.10, 0.03, 0.30, 0.03, -0.36)
	if era == 16 or era == 17:
		_gallery(o, p, cols, ncol, rows, pitch, ln, era == 16)
		return
	if era == 18:
		_monument(o, p, cols, ncol, pitch, ln, seed, door_col, on_ground, first, last, vis, h4)
		return
	if era == 19:
		_castle(o, p, cols, ncol, ln, door_col, on_ground, first, last, vis)
		return

	# --- Erker (ersetzt die Fenster seiner Achse) ---
	var bayed := {}
	for ek: Array in erkers(p, run, seg, main):
		bayed[ek[0]] = Vector2i(ek[2], ek[3])
		# gebaut wird er mit seinen Fenstern in FacadeBays; Sandstein- oder Putzgewand, je nach Haus
		var etone := "s" if era in [3, 10] else "w"
		_bay(seg, {"art": "erker", "kind": ek[1], "along": ek[4], "r0": ek[2], "r1": ek[3], "tone": etone, "trim": o.cols[etone],
			"light": _h11(seed * 19.7) > 0.45, "rid": int(run["id"]) + 40 + int(ek[0]) * 7})

	# --- Fenster je Achse und Geschoss ---
	var sc := int(p["shape"])
	# Verdachungen und Klappläden nur mit Beleg (FacadeVorgaben)
	var hood := int(float((p["vor"] as Dictionary).get("verdachung", 0)))
	var shut := FacadeVorgaben.on(p, "laeden") and ww < 1.7
	var clinker := FacadeVorgaben.on(p, "klinker")
	# Loggien der 1920er und Balkone der 1950er: ohne Beleg, deshalb nur auf der Rückseite und nur an Wohnhäusern, dort regelmäßig in
	# jeder dritten Achse von den Hausecken aus
	var own_balc: bool = not FacadeVorgaben.listed(p, "balkon") and int(p["balcony"]) != 0 and not p.get("plain", false) and not seg.get("street", false)
	var yard := func(col: int) -> bool: return mini(col, int(run["n"]) - 1 - col) % 3 == (1 if int(run["n"]) >= 4 else 0)
	var shut_tone := "g" if h3 < 0.5 else ("b" if h3 < 0.8 else "d")
	for ci in ncol:
		var along: float = cols[ci][0]
		var col: int = cols[ci][1]
		for r in range(0, rows):
			if not vis.call(along, r) or (r == 0 and (has_shop or col == door_col)):
				continue
			if bayed.has(ci) and r >= bayed[ci].x and r <= bayed[ci].y:
				continue
			var up := raised(p, float(g_at.call(along))) if r == 0 else 0.0
			wh = float(p["wh"]) - up
			var y0 := f0 + float(r) * fh + wy + up
			var yl := y0 + wh + 0.02
			var wfull := ww + 0.26
			var shp := (sc / 4) % 4 if r == 0 else ((sc / 16) % 4 if r == 1 else (sc % 4))
			if p.get("bare", false):
				# Epoche unsicher (Feld schlicht): nur die Fensterbank und was ausdrücklich belegt ist
				o.put("box", "w", along, y0 - 0.06, ww + 0.12, 0.06, 0.055)
				if r == 1:
					_hood(o, "w", hood, along, yl + 0.06, ww)
				if shut:
					_shutters(o, shut_tone, along, y0, ww, wh, pitch)
				continue
			if r == 0:
				# Erdgeschoss: Fensterbank und bei Bögen die Archivolte, der übrige Schmuck sitzt ab der Beletage
				if era <= 7 or era == 13:
					o.put("sill", "w", along, y0 - 0.02, wfull, 1.0)
					if shp == 2:
						o.put("arch", "w", along, y0 + wh - ww * 0.5, ww + 0.02, ww + 0.02)
						if h4 > 0.5:
							o.put("key", "w", along, y0 + wh - 0.03, 0.9, 0.9)
					elif era != 7:
						o.put("jamb", "w", along - ww * 0.5 - 0.065, y0, 1.0, wh)
						o.put("jambr", "w", along + ww * 0.5 + 0.065, y0, 1.0, wh)
						o.put("lintel", "w", along, yl, wfull, 0.8)
					continue
			match era:
				1:      # Barock: Gewände mit Ohren, Schlussstein, in der Beletage Verdachung
					o.put("sill", "w", along, y0 - 0.02, wfull, 1.0)
					o.put("jamb", "w", along - ww * 0.5 - 0.065, y0, 1.0, wh)
					o.put("jambr", "w", along + ww * 0.5 + 0.065, y0, 1.0, wh)
					o.put("lintel", "w", along, yl, wfull, 0.75)
					if h3 > 0.4 or r == 1:
						o.put("key", "w", along, yl - 0.04, 0.85, 0.8)
					if r == 1 and rows >= 3 and (h4 < 0.35 or (ci == mid and h4 < 0.75)):
						o.put("ped_seg", "w", along, yl + 0.2, ww + 0.36, ww + 0.36)
					elif r == 1 and rows >= 3 and h4 > 0.75:
						o.put("cornice", "w", along, yl + 0.2, ww + 0.36, 1.0)
					o.put("box", "w", along - ww * 0.5 - 0.16, yl - 0.02, 0.19, 0.2, 0.05)      # Ohren am Gewände
					o.put("box", "w", along + ww * 0.5 + 0.16, yl - 0.02, 0.19, 0.2, 0.05)
				2:      # Klassizismus: sparsam, gerade Verdachung nur in der Beletage
					o.put("sill", "w", along, y0 - 0.02, wfull, 1.0)
					o.put("jamb", "w", along - ww * 0.5 - 0.05, y0, 0.8, wh)
					o.put("jambr", "w", along + ww * 0.5 + 0.05, y0, 0.8, wh)
					o.put("box", "w", along, yl, ww + 0.2, 0.12, 0.05)
					if r == 1:
						o.put("cornice", "w", along, yl + 0.16, ww + 0.4, 1.0)
				3:      # Dresdner Schule: Sandstein, Rundbogenfenster in der Beletage mit Archivolte und Schlussstein
					o.put("sill", "s", along, y0 - 0.02, wfull, 1.0)
					o.put("jamb", "s", along - ww * 0.5 - 0.065, y0, 1.0, wh - (ww * 0.5 if shp == 2 else 0.0))
					o.put("jambr", "s", along + ww * 0.5 + 0.065, y0, 1.0, wh - (ww * 0.5 if shp == 2 else 0.0))
					if shp == 2:
						o.put("arch", "s", along, y0 + wh - ww * 0.5, ww + 0.02, ww + 0.02)
						o.put("key", "s", along, y0 + wh - 0.02, 1.0, 1.0)
						if wy > 0.7:
							o.put("baluster", "s", along, y0 - 0.10 - 0.60, ww + 0.2, 1.0)
					else:
						o.put("lintel", "s", along, yl, wfull, 1.0)
						if r == 2:
							o.put("cornice", "s", along, yl + 0.26, ww + 0.36, 1.0)
				4, 5, 13:
					var t := "w"
					o.put("sill", t, along, y0 - 0.02, wfull, 1.0)
					o.put("jamb", t, along - ww * 0.5 - 0.065, y0, 1.0, wh)
					o.put("jamb", t, along + ww * 0.5 + 0.065, y0, -1.0, wh)
					o.put("lintel", t, along, yl, wfull, 1.0)
					if hood > 0 and r == 1:
						_hood(o, t, hood, along, yl + 0.26, ww)
						if hood == 1:
							o.put("bracket", t, along - ww * 0.5 - 0.06, yl + 0.26, 1.0, 1.0)
							o.put("bracket", t, along + ww * 0.5 + 0.06, yl + 0.26, 1.0, 1.0)
						if wy > 0.5:
							o.put("panel", t, along, y0 - 0.10 - (wy - 0.26), ww, wy - 0.32)
					elif hood > 0 and r == 2 and rows >= 4:
						o.put("cornice", t, along, yl + 0.24, ww + 0.36, 1.0)
					elif hood > 0 and r == top_row and rows >= 4:
						# oberstes Geschoss: Fensterbank auf Konsölchen
						o.put("bracket", t, along - ww * 0.5 + 0.1, y0 - 0.09, 1.0, 1.0)
						o.put("bracket", t, along + ww * 0.5 - 0.1, y0 - 0.09, 1.0, 1.0)
				6:      # Klinker: helle Gliederung auf dem Verblender, Entlastungsbögen aus Formsteinen
					o.put("sill", "k", along, y0 - 0.02, wfull, 1.0)
					o.put("jamb", "k", along - ww * 0.5 - 0.065, y0, 1.0, wh)
					o.put("jambr", "k", along + ww * 0.5 + 0.065, y0, 1.0, wh)
					if r == 1:
						o.put("lintel", "k", along, yl, wfull, 1.0)
						_hood(o, "k", hood, along, yl + 0.26, ww)
					elif r == 2 and hood > 0:
						o.put("lintel", "k", along, yl, wfull, 1.0)
						o.put("cornice", "k", along, yl + 0.26, ww + 0.36, 1.0)
					elif shp == 0:
						o.put("lintel", "k", along, yl, wfull, 1.0)
					else:
						o.put("arch_seg", "v", along, yl - 0.02, ww + 0.3, ww + 0.3)
						o.put("key", "k", along, yl - 0.02, 0.8, 0.7)
				7:      # Jugendstil/Reform
					if p.has("simple"):
						continue
					o.put("sill", "k", along, y0 - 0.02, wfull, 1.0)
					if h4 < 0.5:
						# Jugendstil: flache Putzrahmen, geschwungene Verdachung, Ornamentfeld
						o.put("jamb", "k", along - ww * 0.5 - 0.05, y0, 0.8, wh)
						o.put("jambr", "k", along + ww * 0.5 + 0.05, y0, 0.8, wh)
						if r == 1 and hood > 0:
							o.put("ped_seg", "k", along, yl + 0.05, ww + 0.3, (ww + 0.3) * 0.7)
						if r == 2 and wy > 0.5 and hood > 0:
							o.put("cart", "k", along, y0 - 0.12 - (wy - 0.2) * 0.9, (wy - 0.3) * 1.2, (wy - 0.3) * 1.2)
				8:      # Weimarer Zeit
					if pitched:
						# traditionalistische Siedlung: Klinkerfaschen nur mit Beleg, sonst eine schmale, glatt geputzte Fasche
						if clinker:
							o.put("box", "r", along, y0 - 0.12, ww + 0.36, 0.12, 0.05)
							o.put("box", "r", along, y0 + wh, ww + 0.36, 0.16, 0.03)
							o.put("box", "r", along - ww * 0.5 - 0.09, y0, 0.18, wh, 0.03)
							o.put("box", "r", along + ww * 0.5 + 0.09, y0, 0.18, wh, 0.03)
						else:
							o.put("box", "c", along, y0 - 0.06, ww + 0.24, 0.06, 0.055)
							o.put("box", "w", along, y0 + wh, ww + 0.24, 0.12, 0.015)
							o.put("box", "w", along - ww * 0.5 - 0.06, y0, 0.12, wh, 0.015)
							o.put("box", "w", along + ww * 0.5 + 0.06, y0, 0.12, wh, 0.015)
					else:
						# Neues Bauen: bündige Fenster, nur schmale Bank; Loggien mit massiver Brüstung
						o.put("box", "c", along, y0 - 0.05, ww + 0.06, 0.05, 0.045)
						if r >= 1 and own_balc and yard.call(col):
							var fy := f0 + float(r) * fh
							o.put("box", "c", along, fy - 0.14, ww + 0.9, 0.14, 1.15)
							o.put("box", "c", along, fy, ww + 0.9, 0.95, 0.12, 1.03)
							o.put("box", "c", along - (ww + 0.9) * 0.5 + 0.06, fy, 0.12, 0.95, 1.03)
							o.put("box", "c", along + (ww + 0.9) * 0.5 - 0.06, fy, 0.12, 0.95, 1.03)
				9:      # 1933–45: Werksteinbank, Klappläden
					o.put("box", "s", along, y0 - 0.07, ww + 0.16, 0.07, 0.065)
				10:     # Wiederaufbau 1950er
					if h4 < 0.5:
						# Nationale Tradition: Sandsteinrahmung, Brüstungsgitter, Bekrönung in der Beletage
						o.put("sill", "s", along, y0 - 0.02, ww + 0.3, 1.0)
						o.put("box", "s", along, y0 + wh, ww + 0.3, 0.14, 0.05)
						o.put("box", "s", along - ww * 0.5 - 0.07, y0, 0.14, wh, 0.05)
						o.put("box", "s", along + ww * 0.5 + 0.07, y0, 0.14, wh, 0.05)
						if r == 1:
							o.put("cornice", "s", along, y0 + wh + 0.16, ww + 0.4, 1.0)
							o.put("railing", "i", along, y0 + 0.07, ww, 0.45)
					else:
						# Zeilenbau: Fensterbank; Balkone mit Stabgeländer
						o.put("box", "c", along, y0 - 0.06, ww + 0.1, 0.06, 0.055)
						if r >= 1 and own_balc and yard.call(col):
							var fy2 := f0 + float(r) * fh
							var bw := minf(ww + 1.2, pitch - 0.1)
							o.put("box", "c", along, fy2 - 0.13, bw, 0.13, 1.1)
							o.put("railing", "i", along, fy2, bw, 1.0, 1.0, 1.05)
							for sg: float in [-1.0, 1.0]:
								o.put("box", "i", along + sg * (bw * 0.5 - 0.02), fy2 + 0.94, 0.04, 0.04, 1.08)
								for k in 5:
									o.put("box", "i", along + sg * (bw * 0.5 - 0.02), fy2, 0.016, 0.94, 0.016, 0.15 + 0.2 * float(k))
				12:     # nach 1990: bodentiefe Fenster mit Absturzsicherung
					if r >= 1 and not p.get("quiet", false):
						o.put("railing", "i", along, y0 + 0.02, ww, 0.92)
					o.put("box", "z", along, y0 - 0.03, ww + 0.04, 0.03, 0.045)
				14:     # Dorfkern: Klappläden, schlichte Bank
					o.put("box", "c", along, y0 - 0.06, ww + 0.1, 0.06, 0.055)
			if shut and era != 12:
				_shutters(o, shut_tone, along, y0, ww, wh, pitch)

	if not full:
		return
	if p.get("bare", false):
		if ln >= 7.0 and FacadeVorgaben.on(p, "quader"):
			for q in [[0.0, first], [ln, last]]:
				if q[1]:
					_quoins(o, "w", q[0], 1.0 if float(q[0]) < 1.0 else -1.0, f0 + fh + 0.12 if has_shop else f0, y_eave, 0.62, 0.40)
		return
	# --- waagerechte Gliederung ---
	if era in [1, 2, 3, 4, 5, 6, 13]:
		# Gurtgesims über dem Erdgeschoss, Sohlbankgesimse in den Obergeschossen (nie über Fensterflächen)
		if rows >= 2:
			o.put("band", "w", ln * 0.5, f0 + fh - 0.12, ln, 1.0)
		if era in [4, 5, 6, 13] and top_row >= 2:
			for r in range(1, top_row + 1):
				o.put("box", "w", ln * 0.5, f0 + float(r) * fh + wy - 0.12, ln, 0.07, 0.045)
		# Konsolen und Zahnschnitt unter dem Kranzgesims
		if era not in [1, 2] and not seg.has("on"):
			var nc := int(floor(ln / 0.95))
			if nc >= 2 and (h4 < 0.7 or era == 3):
				var step := ln / float(nc)
				for i in nc:
					o.put("console", "w", (float(i) + 0.5) * step, top - 0.30, 1.0, minf(1.0, att))
		var nd := int(floor(ln / 0.9))
		if nd >= 1 and (era in [2, 3] or (h4 > 0.7 and era != 1)) and not seg.has("on"):
			var dstep := ln / float(nd)
			for i in nd:
				o.put("dentil", "w", (float(i) + 0.5) * dstep, top - 0.42, dstep / 0.9, 1.0, 1.2)

	# --- senkrechte Gliederung ---
	var y_p0 := f0 + fh + 0.12
	var y_p1 := y_eave - 0.32
	var y_c := y_p0 if has_shop else f0          # Eckquader und Lisenen enden über Schaufenstern, sonst lagen sie auf dem Glas
	if y_p1 - y_p0 > 3.0:
		match era:
			1:
				# Barock: Lisenen an den Hausecken
				if ln >= 7.0:
					var quoin := h4 > 0.45 if not (p["vor"] as Dictionary).has("quader") else FacadeVorgaben.on(p, "quader")      # Eckquader statt glatter Lisene
					for q in [[0.0, first or seg.get("lot0", false)], [ln, last or seg.get("lot1", false)]]:
						if not q[1]:
							continue
						var sg := 1.0 if float(q[0]) < 1.0 else -1.0
						if quoin:
							_quoins(o, "w", q[0], sg, y_c, y_eave, 0.62, 0.42)
						else:
							o.put("box", "w", float(q[0]) + sg * 0.28, y_c, 0.5, y_eave - y_c, 0.05)
			2:
				if ln >= 8.0:
					for q in [[0.32, first or seg.get("lot0", false)], [ln - 0.32, last or seg.get("lot1", false)]]:
						if q[1]:
							_pilaster(o, "w", q[0], y_p0, y_p1, 1.0)
			3, 4, 5, 13:
				if ln >= 7.0:
					for q in [[0.0, first], [ln, last]]:
						if not q[1]:
							continue
						if FacadeVorgaben.on(p, "quader"):
							_quoins(o, "w", q[0], 1.0 if float(q[0]) < 1.0 else -1.0, y_c, y_eave, 0.62, 0.40)
						elif era == 3:
							_pilaster(o, "w", absf(float(q[0]) - 0.3), y_p0, y_p1, 1.0)
			6:
				if ln >= 7.0 and FacadeVorgaben.on(p, "quader"):
					for q in [[0.0, first], [ln, last]]:
						if q[1]:
							_quoins(o, "k", q[0], 1.0 if float(q[0]) < 1.0 else -1.0, y_c, y_eave, 0.62, 0.40)
	# --- Zwerchhaus auf dem Mittelrisalit, nur wo es belegt ist ---
	var cross: Array = []
	if FacadeVorgaben.listed(p, "zwerch"):
		for cc in cols:
			if run.get("v_zwerch", {}).has(cc[1]):
				cross.append(cc[0])
	elif FacadeVorgaben.on(p, "zwerch") and main and ncol >= 3 and not bayed.has(mid):
		cross.append(cols[mid][0])
	for za: float in cross:
		if y_p1 - y_p0 > 3.0 and era in [1, 4, 5, 13]:
			for x: float in [za - pitch * 0.5, za + pitch * 0.5]:
				if era == 1:
					o.put("box", "w", x, y_p0, 0.42, y_p1 + 0.3 - y_p0, 0.07)
				else:
					_pilaster(o, "w", x, y_p0, y_p1, 0.9)
		var zt := "k" if era in [6, 7] else "w"
		_bay(seg, {"art": "zwerch", "schweif": era == 7, "along": za, "w": clampf(pitch * 1.7, 4.0, 5.4) if era == 7 else pitch + 0.6, "tone": zt, "trim": o.cols[zt],
			"light": false, "rid": int(run["id"]) + 41 + int(za)})

	# --- Epochen ab 1900: Treppenhaus, Vordach, Traufe ---
	var door_a: float = door - acc
	var has_door := main and door >= 0.0 and door_a > 0.8 and door_a < ln - 0.8
	var dg: float = g_at.call(door_a) if has_door else ground
	match era:
		7:
			o.put("box", "k", ln * 0.5, f0 + fh - 0.06, ln, 0.12, 0.05)
		8:
			if pitched:
				if clinker and has_door and not seg.has("on"):      # endet sonst mitten in der höheren Wand
					# Klinker-Treppenhausachse bis unter die Traufe, mit stehendem Treppenhausfenster
					o.put("box", "r", door_a, dg + 2.6, 1.9, y_eave - dg - 2.6, 0.07)
					if top_row >= 1:
						_bay(seg, {"art": "band", "along": door_a, "y": f0 + fh + 0.9, "w": 0.9, "h": float(top_row) * fh - 0.6, "off": 0.09, "rid": int(run["id"]) + 42})
						for r in range(1, top_row + 1):
							o.put("box", "r", door_a, f0 + float(r) * fh + fh * 0.5 + 0.8, 0.9, 0.08, 0.10)
			else:
				# Neues Bauen: Attikaband, Treppenhaus-Fensterband
				o.put("box", "c", ln * 0.5, top - 0.22, ln, 0.26, 0.05)
				if top_row >= 1 and has_door:
					_bay(seg, {"art": "band", "along": door_a, "y": f0 + fh + 0.6, "w": 1.0, "h": float(top_row) * fh - 0.4, "off": 0.04, "rid": int(run["id"]) + 42})
					for r in range(1, top_row + 2):
						o.put("box", "c", door_a, f0 + float(r) * fh + 0.3, 1.1, 0.07, 0.06)
			if has_door:
				o.put("box", "c", door_a, dg + 2.60, 2.0, 0.12, 1.0)               # Vordach als Kragplatte
		9:
			if has_door:
				# Werksteinrahmung des Eingangs
				o.put("box", "s", door_a - 0.78, dg, 0.24, 2.6, 0.08)
				o.put("box", "s", door_a + 0.78, dg, 0.24, 2.6, 0.08)
				o.put("box", "s", door_a, dg + 2.6, 1.9, 0.26, 0.10)
			# Sparrenköpfe am Dachüberstand
			var ns := int(floor(ln / 0.8))
			for i in ns:
				o.put("box", "d", (float(i) + 0.5) * ln / float(ns), top - 0.16, 0.10, 0.14, 0.42)
		10:
			if h4 < 0.5 and has_shop and (int(p["flags"]) & BuildingFix.F_SGRAF) != 0:
				# Arkaden (Altmarkt): Den Laubengang dahinter rechnet der Shader mit denselben Maßen (Abschnitt "Loggien und
				# Arkaden"), hier stehen Archivolte, Schlussstein, Kämpfer und Pfeilersockel davor.
				var rad := pitch * 0.5 - 0.42
				for cc in cols:
					if int(cc[1]) == door_col:
						continue
					var ax: float = cc[0]
					var ag: float = g_at.call(ax)
					var at := ag + minf(f0 + fh - ag - 0.55, 4.7)
					o.put("arch", "s", ax, at - rad, rad * 2.0, rad * 2.0, 1.4)
					o.put("key", "s", ax, at - 0.03, 1.2, 1.0, 1.1)
					for sg: float in [-1.0, 1.0]:
						o.put("box", "s", ax + sg * (rad + 0.21), at - rad - 0.16, 0.46, 0.16, 0.11)
						o.put("box", "s", ax + sg * (rad + 0.21), ag - 0.1, 0.46, 0.62, 0.09)
			elif has_shop and p.get("shopfront", false):
				# durchgehende Ladenzone: Sandsteinpfeiler zwischen den Schaufenstern
				for col in range(maxi(int(floor(acc / pitch)), 0), mini(int(floor((acc + ln) / pitch)), int(run["n"]) - 1) + 2):
					var x := float(col) * pitch - acc
					if x > -0.1 and x < ln + 0.1:
						var xg: float = g_at.call(x)
						o.put("box", "s", clampf(x, 0.2, ln - 0.2), xg - 0.1, 0.40, f0 + fh - 0.12 - xg + 0.1, 0.09)
				o.put("box", "s", ln * 0.5, f0 + fh - 0.75, ln, 0.30, 0.10)
			if p.get("shopfront", false) and rows >= 4:
				# Gesims unter dem obersten Geschoss und Sohlbankgesims der Beletage
				o.put("band", "s", ln * 0.5, f0 + float(top_row) * fh - 0.10, ln, 0.9, 1.1)
				o.put("box", "s", ln * 0.5, f0 + fh + wy - 0.13, ln, 0.08, 0.06)
				for q in [[0.0, first], [ln, last]]:
					if q[1]:
						_quoins(o, "s", q[0], 1.0 if float(q[0]) < 1.0 else -1.0, f0 + fh + 0.12, y_eave, 0.70, 0.46)
			if h4 < 0.5:
				o.put("band", "s", ln * 0.5, f0 + fh - 0.12, ln, 1.0)               # Gurtgesims über dem Erdgeschoss
				var nk := int(floor(ln / 1.1))
				for i in nk:
					o.put("bracket", "s", (float(i) + 0.5) * ln / float(nk), top - 0.24, 1.4, 1.3)
			elif has_door:
				o.put("box", "c", door_a, dg + 2.60, 1.8, 0.10, 0.8)
		14:
			# Fachwerk-Obergeschoss (ein Teil der Dorfhäuser): Schwelle, Rähm, Ständer, Streben
			if FacadeVorgaben.on(p, "fachwerk") and rows == 2:
				_fachwerk(o, ln, f0 + fh, y_eave, f0 + fh + wy, 1.3)
		13:
			# Villen: Zierfachwerk im obersten Geschoss bei einem Teil der Häuser
			if FacadeVorgaben.on(p, "fachwerk") and top_row >= 2:
				_fachwerk(o, ln, f0 + float(top_row) * fh, y_eave, f0 + float(top_row) * fh + wy, 1.4)


static func cornice_out(style: int, era: int) -> float:
	## Ausladung des Kranzgesimses (gleiche Werte wie buildings.gd, _cornice)
	if style == 2 or style == 4 or style == 5 or era in [11, 12, 15]:
		return 0.06                                  # nur ein Blechabschluss, die Rinne sitzt dicht davor
	if era in [16, 17, 18, 19]:
		return 0.55
	if era in [1, 2, 3, 4, 5, 6, 13] or era == 0:
		return 0.42
	return 0.28


static func _shutters(o: Out, tone: String, along: float, y0: float, ww: float, wh: float, pitch: float) -> void:
	var w := minf(ww * 0.5, (pitch - ww) * 0.5 - 0.04)
	if w < 0.25 or o.plain:
		return
	for sg: float in [-1.0, 1.0]:
		var x := along + sg * (ww * 0.5 + w * 0.5 + 0.02)
		o.put("shutter", tone, x, y0, w, wh)


static func _hood(o: Out, tone: String, kind: int, along: float, y: float, ww: float) -> void:
	## Verdachung über einem Fenster: 1 gerade, 2 Dreiecksgiebel, 3 Segmentbogen
	match kind:
		1: o.put("cornice", tone, along, y, ww + 0.36, 1.0)
		2: o.put("ped_tri", tone, along, y, ww + 0.36, ww + 0.36)
		3: o.put("ped_seg", tone, along, y, ww + 0.36, ww + 0.36)


static func _quoins(o: Out, tone: String, x: float, sg: float, y0: float, y1: float, wl: float, ws: float, dep := 0.045) -> void:
	## Eckquaderung: abwechselnd lange und kurze Quader von der Ecke x aus in Richtung sg
	var n := maxi(int(roundf((y1 - y0) / 0.46)), 1)
	var hq := (y1 - y0) / float(n)
	for j in n:
		var w := wl if j % 2 == 0 else ws
		o.put("box", tone, x + sg * w * 0.5, y0 + float(j) * hq + 0.012, w, hq - 0.024, dep)


static func _pilaster(o: Out, tone: String, x: float, y0: float, y1: float, s: float) -> void:
	o.put("base", tone, x, y0, s, s)
	o.put("pil", tone, x, y0 + 0.24 * s, s, y1 - y0 - 0.24 * s, minf(s, 1.3))
	o.put("cap", tone, x, y1, s, s)


static func _fachwerk(o: Out, ln: float, y0: float, y1: float, ysill: float, field: float) -> void:
	o.put("box", "d", ln * 0.5, y0 - 0.08, ln, 0.18, 0.05)
	o.put("box", "d", ln * 0.5, y1 - 0.16, ln, 0.16, 0.05)
	var np := maxi(2, int(round(ln / field)))
	for i in np + 1:
		o.put("box", "d", clampf(float(i) * ln / float(np), 0.08, ln - 0.08), y0, 0.15, y1 - y0, 0.045)
	o.put("box", "d", ln * 0.5, ysill - 0.14, ln, 0.13, 0.045)
	var fw := ln / float(np)
	o.put("diag", "d", fw * 0.5, y0 + 0.1, fw - 0.2, maxf(ysill - y0 - 0.3, 0.3))
	o.put("diagr", "d", ln - fw * 0.5, y0 + 0.1, fw - 0.2, maxf(ysill - y0 - 0.3, 0.3))


static func _gallery(o: Out, p: Dictionary, cols: Array, ncol: int, rows: int, pitch: float, ln: float, gal: bool) -> void:
	## Barocke Galerie (Zwinger): je Achse ein großes Rundbogenfenster mit Archivolte und Schlussstein, dazwischen Pilaster,
	## über dem Gebälk eine Balusterbrüstung mit Vasen. Kirchen (gal = false): dieselbe Gliederung schlanker, ohne Brüstung.
	var psc := 1.7 if gal else 1.25
	var ww: float = p["ww"]
	var wh: float = p["wh"]
	var wy: float = p["wy"]
	var fh: float = p["fh"]
	var f0: float = float(p["gref"]) + float(p["y0"])
	var top: float = float(p["gref"]) + float(p["h"])
	var att: float = p["att"]
	for r in rows:
		var yb := f0 + float(r) * fh
		for cc in cols:
			var al: float = cc[0]
			var y0g := yb + wy
			o.put("arch", "s", al, y0g + wh - ww * 0.5, ww + 0.02, ww + 0.02, 1.6)
			o.put("key", "s", al, y0g + wh - 0.05, psc, psc)
			o.put("sill", "s", al, y0g - 0.04, ww + 0.36, 1.4, 1.2)
			o.put("jamb", "s", al - ww * 0.5 - 0.10, y0g, 1.5, wh - ww * 0.5, 1.4)
			o.put("jambr", "s", al + ww * 0.5 + 0.10, y0g, 1.5, wh - ww * 0.5, 1.4)
			o.put("box", "s", al - ww * 0.5 - 0.14, y0g + wh - ww * 0.5 - 0.16, 0.34, 0.16, 0.12)     # Kämpfer
			o.put("box", "s", al + ww * 0.5 + 0.14, y0g + wh - ww * 0.5 - 0.16, 0.34, 0.16, 0.12)
			if wy > 0.7:
				o.put("panel", "s", al, yb + 0.12, ww * 0.8, wy - 0.34)
		var yp0 := yb + 0.05
		var yp1 := yb + fh - 0.40 * psc
		for ci in ncol + 1:
			var px: float = (float(cols[0][0]) - pitch * 0.5) if ci == 0 else (float(cols[ci - 1][0]) + pitch * 0.5)
			if px < 0.35 or px > ln - 0.35:
				continue
			_pilaster(o, "s", px, yp0, yp1, psc)
			if r == rows - 1 and gal:
				o.put("box", "s", px, top + 0.04, 0.42, 1.0, 0.42, -0.30)                          # Postament
				o.put("vase", "s", px, top + 1.04, 0.95, 0.95, 0.95, -0.52)
		if r < rows - 1:
			o.put("band", "s", ln * 0.5, yb + fh - 0.30, ln, 1.4, 1.4)
	if gal:
		for cc in cols:
			o.put("baluster", "s", float(cc[0]), top + 0.04, pitch - 0.44, 1.55, 1.0, -0.28)
	elif att > 0.5:
		var nd := maxi(int(floor(ln / 0.9)), 1)
		for i in nd:
			o.put("dentil", "s", (float(i) + 0.5) * ln / float(nd), top - 0.55, ln / float(nd) / 0.9, 1.2, 1.3)


static func _monument(o: Out, p: Dictionary, cols: Array, ncol: int, pitch: float, ln: float, seed: float, door_col: int,
		on_ground: bool, first: bool, last: bool, vis: Callable, h4: float) -> void:
	## Sandsteinbauten in Neorenaissance und Neobarock: rustiziertes Sockelgeschoss mit Rundbögen (Fugen im Shader),
	## Beletage mit Giebelverdachungen und Balustern, große Ordnung über die Obergeschosse, Attika mit Balustrade.
	var ww: float = p["ww"]
	var wh: float = p["wh"]
	var wy: float = p["wy"]
	var fh: float = p["fh"]
	var rows: int = p["rows"]
	var f0: float = float(p["gref"]) + float(p["y0"])
	var top: float = float(p["gref"]) + float(p["h"])
	var ytop := f0 + float(rows) * fh                      # Oberkante der Fensterzone
	for cc in cols:
		var al: float = cc[0]
		var col: int = cc[1]
		for r in rows:
			if not vis.call(al, r) or (r == 0 and col == door_col):
				continue
			var y0 := f0 + float(r) * fh + wy
			var yl := y0 + wh + 0.02
			if r == 0:
				o.put("arch", "s", al, y0 + wh - ww * 0.5, ww + 0.02, ww + 0.02, 1.8)
				o.put("key", "s", al, y0 + wh - 0.04, 1.6, 1.5, 1.4)
				o.put("sill", "s", al, y0 - 0.03, ww + 0.30, 1.4, 1.2)
				continue
			o.put("sill", "s", al, y0 - 0.03, ww + 0.36, 1.4, 1.2)
			var round_top := r == rows - 1 and rows > 2
			var jh := wh - (ww * 0.5 if round_top else 0.0)
			o.put("jamb", "s", al - ww * 0.5 - 0.09, y0, 1.4, jh, 1.4)
			o.put("jambr", "s", al + ww * 0.5 + 0.09, y0, 1.4, jh, 1.4)
			if round_top:
				o.put("arch", "s", al, y0 + wh - ww * 0.5, ww + 0.02, ww + 0.02, 1.5)
				o.put("key", "s", al, y0 + wh - 0.02, 1.2, 1.1, 1.2)
				continue
			o.put("lintel", "s", al, yl, ww + 0.36, 1.2, 1.3)
			if r == 1:
				o.put("bracket", "s", al - ww * 0.5 - 0.10, yl + 0.34, 1.6, 1.6, 1.3)
				o.put("bracket", "s", al + ww * 0.5 + 0.10, yl + 0.34, 1.6, 1.6, 1.3)
				o.put("ped_seg" if (col + int(h4 * 10.0)) % 2 == 0 else "ped_tri", "s", al, yl + 0.32, ww + 0.6, ww + 0.6, 1.6)
				if wy > 0.85:
					o.put("baluster", "s", al, y0 - 0.80, ww + 0.30, 1.2, 1.2)
			else:
				o.put("cornice", "s", al, yl + 0.30, ww + 0.5, 1.2, 1.2)
				if wy > 0.8:
					o.put("panel", "s", al, y0 - 0.12 - (wy - 0.35), ww, wy - 0.42)
	if not on_ground or rows < 2:
		return
	o.put("band", "s", ln * 0.5, f0 + fh - 0.30, ln, 1.6, 1.8)
	o.put("band", "s", ln * 0.5, ytop + 0.02, ln, 1.5, 1.6)
	# große Ordnung zwischen den Achsen, Doppelpilaster an den Enden
	var y_p0 := f0 + fh + 0.06
	var y_p1 := ytop - 0.50
	if y_p1 - y_p0 > 3.0 and pitch - ww > 1.9:
		var c0: int = cols[0][1]
		var a0: float = cols[0][0]
		for k in ncol + 1:
			var px := a0 + (float(k) - 0.5) * pitch
			if px < 0.45 or px > ln - 0.45:
				continue
			_pilaster(o, "s", px, y_p0, y_p1, 1.5)
		if first and float(cols[0][0]) - ww * 0.5 > 0.95 and c0 == 0:
			_pilaster(o, "s", 0.42, y_p0, y_p1, 1.5)
		if last and ln - float(cols[ncol - 1][0]) - ww * 0.5 > 0.95:
			_pilaster(o, "s", ln - 0.42, y_p0, y_p1, 1.5)
	# Kranzgesims: Konsolen und Zahnschnitt, darüber Balustrade
	var nc := maxi(int(floor(ln / 1.05)), 1)
	for i in nc:
		o.put("console", "s", (float(i) + 0.5) * ln / float(nc), top - 0.42, 1.6, 1.5, 1.4)
	if ln >= 6.0:
		var nb := maxi(int(round(ln / 3.2)), 1)
		var bl := ln / float(nb)
		for i in nb:
			o.put("baluster", "s", (float(i) + 0.5) * bl, top + 0.06, bl - 0.5, 1.6, 1.3, -0.22)
		for i in nb + 1:
			o.put("box", "s", clampf(float(i) * bl, 0.28, ln - 0.28), top + 0.06, 0.52, 1.06, 0.46, -0.32)


static func _castle(o: Out, p: Dictionary, cols: Array, _ncol: int, ln: float, door_col: int, on_ground: bool, first: bool, last: bool, vis: Callable) -> void:
	## Residenzschloss: heller Putz, profilierte Sandsteingewände mit gerader Verdachung, schlanke Gurtgesimse, Eckquader
	var ww: float = p["ww"]
	var wh: float = p["wh"]
	var wy: float = p["wy"]
	var fh: float = p["fh"]
	var rows: int = p["rows"]
	var f0: float = float(p["gref"]) + float(p["y0"])
	var top: float = float(p["gref"]) + float(p["h"])
	for cc in cols:
		var al: float = cc[0]
		for r in rows:
			if not vis.call(al, r) or (r == 0 and int(cc[1]) == door_col):
				continue
			var y0 := f0 + float(r) * fh + wy
			var yl := y0 + wh + 0.02
			o.put("sill", "s", al, y0 - 0.03, ww + 0.44, 1.3, 1.1)
			o.put("jamb", "s", al - ww * 0.5 - 0.09, y0, 1.4, wh, 1.4)
			o.put("jambr", "s", al + ww * 0.5 + 0.09, y0, 1.4, wh, 1.4)
			o.put("lintel", "s", al, yl, ww + 0.36, 0.9, 1.2)
			if r >= 1:
				o.put("cornice", "s", al, yl + 0.24, ww + 0.62, 1.2, 1.2)
	if not on_ground:
		return
	for r in range(1, rows):
		o.put("band", "s", ln * 0.5, f0 + float(r) * fh - 0.10, ln, 0.9, 0.9)
	# Eckquaderung in Sandstein, im Wechsel lang und kurz: am hellen Putz das kräftigste Gliederungsmittel
	if ln >= 2.4:
		var y1 := top - float(p["att"])
		var wl := minf(1.05, ln * 0.24)              # an den Treppentürmen schmaler
		if first:
			_quoins(o, "s", 0.0, 1.0, f0 - 0.05, y1, wl, wl * 0.62, 0.07)
		if last:
			_quoins(o, "s", ln, -1.0, f0 - 0.05, y1, wl, wl * 0.62, 0.07)


static func loggias(out: Dictionary, cell_of: Callable, p: Dictionary, run: Dictionary, seg: Dictionary) -> void:
	## Brüstungen, Decken- und Seitenrahmen der Plattenbau-Loggien. Der Raum dahinter liegt hinter der Wandebene und wird
	## im Fassaden-Shader gerechnet; beide wählen die Achsen mit derselben Hashfunktion.
	if not enabled:
		return
	var seed: float = p["seed"]
	var pitch: float = run["pitch"]
	var fh: float = p["fh"]
	var rows: int = p["rows"]
	var o := Out.new()
	o.out = out
	o.cell_of = cell_of
	o.p0 = seg["a"]
	o.e = seg["e"]
	o.nrm = seg["nrm"]
	o.basis = Basis(Vector3.UP.cross(-o.nrm).normalized(), Vector3.UP, -o.nrm)
	o.cols = _tones(p)
	# Brüstung: meist heller Beton, sonst farbiges Wellblech, je Haus einheitlich
	var hb := _h11(seed * 5.0)
	var bc: Color = (p["wall"] as Color).lerp(Color(0.86, 0.85, 0.81), 0.6)
	if hb > 0.55:
		bc = [Color("c98a4b"), Color("6f8f86"), Color("b9b04e"), Color("8c9fb4"), Color("a65b48")][int(_h11(seed * 9.1) * 4.999)]
	bc.a = 5.5 / 8.0
	o.cols["w"] = bc
	var f0: float = float(p["gref"]) + float(p["y0"])
	var w := pitch - 0.34
	var stair := int(float(run["door"]) / pitch) if float(run["door"]) >= 0.0 else -1      # Treppenhaus über der Haustür, wie im Shader
	for c in int(run["n"]):
		if c == stair or _h21(float(c) * 1.37 + float(run["id"]) * 3.1, seed * 57.0) > 0.4:
			continue
		var x := (float(c) + 0.5) * pitch - float(seg["acc"])
		for sg: float in [-1.0, 1.0]:
			o.put("box", "c", x + sg * (w * 0.5 + 0.02), f0 + fh - 0.1, 0.14, float(rows - 1) * fh, 0.10)
		for r in range(1, rows):
			var y := f0 + float(r) * fh
			o.put("box", "w", x, y + 0.06, w, 0.96, 0.07)
			o.put("box", "z", x, y + 1.05, w, 0.05, 0.07, 0.01)
			o.put("box", "c", x, y - 0.20, w, 0.22, 0.10)
		o.put("box", "c", x, f0 + float(rows) * fh - 0.20, w, 0.16, 0.10)


static func chimneys(out: Dictionary, cell_of: Callable, rf: Array, ref: float, seed: float, era: int, style: int) -> void:
	## Schornsteine auf Steildächern (Altbauten bis in die 1950er, Villen, Dorfkerne): gemauerte Köpfe im oberen
	## Dachdrittel, je nach Hausgröße ein bis drei Stück. rf = Dachdreiecke (x, y relativ ref, z).
	if not enabled or not (style in [0, 1, 3, 6]) or era in [11, 12, 15, 16, 17]:
		return
	var nv := rf.size() / 3
	if nv < 6:
		return
	var ymin := INF
	var ymax := -INF
	var lo := Vector2(INF, INF)
	var hi := Vector2(-INF, -INF)
	for q in nv:
		var y := float(rf[q * 3 + 1])
		ymin = minf(ymin, y)
		ymax = maxf(ymax, y)
		lo = lo.min(Vector2(rf[q * 3], rf[q * 3 + 2]))
		hi = hi.max(Vector2(rf[q * 3], rf[q * 3 + 2]))
	var dy := ymax - ymin
	if dy < 1.8 or dy > 14.0:
		return
	var want := clampi(int((hi - lo).length() / 11.0), 1, 3)
	var cands: Array = []
	for t in range(0, nv - 2, 3):
		var a := Vector3(rf[t * 3], rf[t * 3 + 1], rf[t * 3 + 2])
		var b := Vector3(rf[t * 3 + 3], rf[t * 3 + 4], rf[t * 3 + 5])
		var c := Vector3(rf[t * 3 + 6], rf[t * 3 + 7], rf[t * 3 + 8])
		var n := (b - a).cross(c - a)
		if n.length() < 2.0:
			continue                                    # nur größere Dachflächen
		n = n.normalized()
		if absf(n.y) > 0.93 or absf(n.y) < 0.35:
			continue                                    # flach oder fast senkrecht (Giebel, Gauben)
		var m := (a + b + c) / 3.0
		# Punkt im oberen Dachdrittel: vom Schwerpunkt zum höchsten Eckpunkt hin
		var top := a if a.y >= b.y and a.y >= c.y else (b if b.y >= c.y else c)
		var p := m.lerp(top, 0.45)
		if p.y < ymin + dy * 0.5:
			continue
		cands.append([_h11(seed * 53.1 + float(t) * 0.37), p, Vector3(n.x, 0.0, n.z).normalized()])
	cands.sort_custom(func(x, y): return float(x[0]) < float(y[0]))
	var placed: Array = []
	var tone := Color(0.50, 0.33, 0.27, 4.5 / 8.0) if era <= 10 or era >= 13 else Color(0.66, 0.64, 0.60, 5.5 / 8.0)
	var add := func(model: String, xf: Transform3D, c: Color) -> void:
		var key := ["fr_%s_m" % model, cell_of.call(Vector2(xf.origin.x, xf.origin.z))]
		var rec: Array = out.get(key, [])
		if rec.is_empty():
			rec = [[], []]
			out[key] = rec
		(rec[0] as Array).append(xf)
		(rec[1] as Array).append(c)
	for cd in cands:
		if placed.size() >= want:
			break
		var p: Vector3 = cd[1]
		var ok := true
		for q: Vector3 in placed:
			if Vector2(q.x - p.x, q.z - p.z).length() < 4.5:
				ok = false
		if not ok:
			continue
		placed.append(p)
		var nh: Vector3 = cd[2]
		var basis := Basis(Vector3.UP.cross(-nh).normalized(), Vector3.UP, -nh)
		var hgt := (ymax + 0.55) - (p.y - 0.5)
		var w := 0.62 + 0.3 * _h11(seed * 9.7 + p.x)
		var foot := Vector3(p.x, ref + p.y - 0.5, p.z)
		add.call("kamin", Transform3D(basis.scaled_local(Vector3(w, hgt, 0.5)), foot), tone)
		add.call("kaminkopf", Transform3D(basis.scaled_local(Vector3(w, 1.0, 0.5)), foot + Vector3(0.0, hgt, 0.0)), tone.darkened(0.12))


static func corner(p: Dictionary, r0: Dictionary, r1: Dictionary, pc: Vector2, bis: Vector2) -> Dictionary:
	## Ecktürmchen an freien Hausecken (Gründerzeit, Jugendstil, Villen): Lage und Aussehen, gebaut in FacadeBays.turret.
	## r0 endet, r1 beginnt an der Ecke pc; bis = Winkelhalbierende nach außen. Leer, wenn die Ecke keinen Turm bekommt.
	var era: int = p["era"]
	var seed: float = p["seed"]
	if not enabled or bool(p["mono"]) or p.has("simple") or not (int(p["style"]) in [0, 1, 6]) or not (era in [4, 5, 7, 13]) or float(p["h"]) < 10.0 or int(p["rows"]) < 3:
		return {}
	if not FacadeVorgaben.on(p, "turm"):
		return {}
	# Halbmesser nach dem Platz bis zu den Eckfenstern, sonst steckte der Turm in deren Öffnung
	var ww: float = p["ww"]
	var free := minf(float(r0["len"]) - (float(r0["n"]) - 0.5) * float(r0["pitch"]), 0.5 * float(r1["pitch"])) - ww * 0.5 - 0.14
	const OUT := 0.55
	var ra := minf(free + OUT * 0.707, 1.40)
	if ra < 0.86:
		return {}
	var cols := _tones(p)
	var onion := _h11(seed * 67.9) > 0.6 or era == 7
	# Schiefer oder patiniertes Kupfer (Deckung im Alphakanal wie in buildings.gd, _roof_code)
	var roof := Color(0.40, 0.58, 0.51, 8.5 / 16.0) if onion and _h11(seed * 3.1) > 0.5 else Color(0.31, 0.32, 0.34, 2.5 / 16.0)
	return {"art": "turm", "c": pc + bis * OUT, "home": pc, "bis": bis, "ra": ra, "onion": onion, "roof": roof, "tone": "w", "trim": cols["w"],
		"light": _h11(seed * 19.7) > 0.45, "rid": int(r0["id"]) + 43}


static func _bay(seg: Dictionary, x: Dictionary) -> void:
	if not seg.has("bays"):
		seg["bays"] = []
	(seg["bays"] as Array).append(x)


static func _frame(o: Out, tone: String, along: float, y0: float, ww: float, wh: float) -> void:
	## Fensterbank, Gewände und Sturz um eine Öffnung
	o.put("sill", tone, along, y0 - 0.02, ww + 0.24, 1.0)
	o.put("jamb", tone, along - ww * 0.5 - 0.055, y0, 0.85, wh)
	o.put("jambr", tone, along + ww * 0.5 + 0.055, y0, 0.85, wh)
	o.put("lintel", tone, along, y0 + wh + 0.02, ww + 0.22, 0.8)


static func bay_windows(out: Dictionary, cell_of: Callable, p: Dictionary, a: Vector2, b: Vector2, ww: float, r0: int, r1: int, tone: String) -> void:
	## Rahmen der Fenster an einer Erker- oder Turmseite, Geschosse r0 bis r1
	var o := _out_at(out, cell_of, p, a, b)
	for r in range(r0, r1 + 1):
		_frame(o, tone, a.distance_to(b) * 0.5, float(p["gref"]) + float(p["y0"]) + float(r) * float(p["fh"]) + float(p["wy"]), ww, p["wh"])


static func gable_window(out: Dictionary, cell_of: Callable, p: Dictionary, at: Vector2, e: Vector2, along: float, y0: float, ww: float, wh: float,
		tone: String, cart_y: float) -> void:
	## Rahmen eines Giebelfensters; cart_y > 0 = Ornamentfeld im Giebel darüber
	var o := _out_at(out, cell_of, p, at, at + e)
	_frame(o, tone, along, y0, ww, wh)
	if cart_y > 0.0:
		o.put("cart", tone, 0.0, cart_y, 0.75, 0.75)


static func _out_at(out: Dictionary, cell_of: Callable, p: Dictionary, a: Vector2, b: Vector2) -> Out:
	var o := Out.new()
	o.out = out
	o.cell_of = cell_of
	o.p0 = a
	o.e = (b - a).normalized()
	o.nrm = Vector3(o.e.y, 0.0, -o.e.x)
	o.basis = Basis(Vector3.UP.cross(-o.nrm).normalized(), Vector3.UP, -o.nrm)
	o.cols = _tones(p)
	return o
