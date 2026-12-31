class_name Water
extends Node3D
## Wasserflächen (Elbe, Bäche, Teiche) auf Pegelhöhe. Spiegelung und Durchsicht rechnet shaders/water.gdshader selbst.
## Das Netz wird zum Ufer hin verfeinert und trägt je Punkt:
##   UV    = (Abstand zum Ufer in m, örtliche Breite in m)
##   UV2   = Strömung (m/s, x und z)
##   COLOR = (Richtung zum nächsten Ufer * 0,5 + 0,5 in r und g, Art in b: 0 Teich, 0,5 Bach, 1 Elbe, 1 - Weißwasser in a)
## Bäche entstehen erst mit den Mauern (stream_level.gd): Ihr Spiegel folgt der Sohle, dafür muss das Gelände fertig sein.

const ELBE := [0.00028535, 0.00010877, -8.4254]     # Gefälleebene, siehe data/elbe.json "plane"
const SINK := 0.05                                  # gezeichnet wird so viel unter dem Pegel der Karte
const ELBE_REACH := 110.0                           # größter Abstand der Fahrwassermitte zum Ufer

var material: ShaderMaterial

static var _line := PackedVector2Array()
static var _lock := Mutex.new()


func build(waters: Array, noise: ImageTexture) -> void:
	material = _material(noise)
	_mark_strip()
	var later := StreamLevel.candidates(waters)
	for i in waters.size():
		var w: Dictionary = waters[i]
		if (w["tris"] as Array).size() < 3 or later.has(i):
			continue
		_surface(waters, i)


func build_flat(waters: Array, which: Array) -> void:
	## Bachstücke ohne Gefälle: waagerecht nach dem Umriss der Karte
	material = _material(null)              # liegt nach build() der Kachel schon im gemeinsamen Vorrat
	for i: int in which:
		_surface(waters, i)


static func _material(noise: ImageTexture) -> ShaderMaterial:
	var m := TexLib.get_shared("river_water") as ShaderMaterial
	if m != null:
		return m
	m = ShaderMaterial.new()
	m.shader = load("res://shaders/water.gdshader")
	m.set_shader_parameter("noise_tex", noise)
	m.set_shader_parameter("ripple_tex", load("res://assets/water/waves_ripple.png"))
	m.set_shader_parameter("chop_tex", load("res://assets/water/waves_chop.png"))
	return TexLib.shared_material("river_water", m) as ShaderMaterial


# --- Laternen am Fluss -------------------------------------------------------------------------------------------------

const LAMPS := 64                                   # wie im Shader
const LAMP_COUNT := [0, 24, 48, 64]                 # Spiegelbilder je Grafikstufe
const LAMP_REACH := 900.0                           # vom Neustädter Ufer liegen Terrassenufer und Brücken 300 bis 900 m weit weg
const LAMP_CELL := 32.0
## Farbe und Stärke je Leuchtentyp (street_lights.gd KIND). LED-Köpfe strahlen nach unten, von der Seite sieht man wenig
const LAMP_KIND := [[Color(1.0, 0.91, 0.79), 0.45], [Color(1.0, 0.82, 0.60), 1.0], [Color(1.0, 0.84, 0.61), 0.35], [Color(1.0, 0.62, 0.27), 0.7]]

static var _all: Array[Water] = []
static var _lamp_ms := 0
static var _strip := {}                             # Zellen am Fluss, deren Laternen sich im Wasser spiegeln können
var _lamps := PackedVector3Array()
var _lamp_kinds := PackedByteArray()
var _lamp_rank := PackedFloat32Array()              # fester Rang 0,02 bis 1, kleine Werte bleiben auch von weitem in der Auswahl
var _seen := -1


func _enter_tree() -> void:
	_all.append(self)


func _exit_tree() -> void:
	_all.erase(self)


static func _mark_strip() -> void:
	## Zellen bis 118 m neben der Fahrwassermitte, einmal für die ganze Karte: Brücken, Kais und Uferwege, nicht die Stadt
	## dahinter. Läuft beim Bau der ersten Kachel im Hintergrund.
	var line := center_line()
	_lock.lock()
	for i in (line.size() - 1 if _strip.is_empty() else 0):
		var a := line[i]
		var b := line[i + 1]
		var n := maxi(ceili(a.distance_to(b) / 24.0), 1)
		for k in n:
			var c := Vector2i((a.lerp(b, float(k) / n) / LAMP_CELL).floor())
			for x in range(-4, 5):
				for z in range(-4, 5):
					if x * x + z * z <= 14:
						_strip[c + Vector2i(x, z)] = true
	_lock.unlock()


func _read_lamps() -> void:
	var t: Node = get_parent()
	while t != null and not t is Tile:
		t = t.get_parent()
	if t == null or (t as Tile).water != self:          # Bachstücke (stream_level.gd) sind eigene Knoten derselben Kachel
		return
	var d: Dressing = (t as Tile).dressing
	if d == null or d.lamp_heads.size() == _seen:
		return
	_seen = d.lamp_heads.size()
	_lamps.clear()
	_lamp_kinds.clear()
	_lamp_rank.clear()
	for i in _seen:
		var h := d.lamp_heads[i]
		if _strip.has(Vector2i((Vector2(h.x, h.z) / LAMP_CELL).floor())):
			# Goldener Schnitt: Nachbarn einer Reihe bekommen weit auseinanderliegende Ränge, die Auswahl bleibt gleichmäßig
			_lamp_rank.append(1.0 - 0.98 * fposmod(_lamps.size() * 0.61803399, 1.0))
			_lamps.append(h)
			_lamp_kinds.append(int(d.lamp_kinds[i]))


func _show_lamps() -> void:
	## Auswahl der Laternen am Fluss an den Shader geben. Zählt nur die Entfernung, verdrängen die Lampen der nächsten Brücke die
	## ganze Altstadt am anderen Ufer. Deshalb entscheidet Entfernung mal Rang: Mit der Entfernung bleiben immer weniger Lampen
	## übrig, dafür entsprechend hellere. Der Rang ist fest, beim Fahren blenden einzelne Lampen am Rand der Auswahl ein und aus.
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	var main := get_tree().current_scene
	var env: Variant = main.get("env_mgr") if main != null else null
	var count: int = LAMP_COUNT[clampi((env as EnvManager).quality, 0, 3)] if env is EnvManager else 48
	if count == 0 or (env is EnvManager and (env as EnvManager).night_value < 0.02):
		material.set_shader_parameter("lamp_n", 0)
		return
	var eye := cam.global_position
	var near: Array = []                                # [Entfernung mal Rang, Entfernung, Lage, Leuchtentyp]
	var keys := PackedFloat32Array()
	for w in _all:
		w._read_lamps()
		for i in w._lamps.size():
			var dist := eye.distance_to(w._lamps[i])
			if dist < LAMP_REACH:
				near.append([dist * w._lamp_rank[i], dist, w._lamps[i], w._lamp_kinds[i]])
				keys.append(dist * w._lamp_rank[i])
	var end := INF
	if keys.size() > count:
		keys.sort()
		end = keys[count]
	var pos := PackedVector4Array()
	var col := PackedVector3Array()
	for e: Array in near:
		if float(e[0]) >= end or pos.size() == count:
			continue
		var p: Vector3 = e[2]
		var k: Array = LAMP_KIND[clampi(e[3], 0, LAMP_KIND.size() - 1)]
		var c: Color = k[0]
		var power := float(k[1]) * (1.0 - smoothstep(0.80, 1.0, float(e[0]) / end)) * (1.0 - smoothstep(0.85, 1.0, float(e[1]) / LAMP_REACH))
		# So viele Lampen stehen in dieser Entfernung für alle, die übrigen trägt jede davon mit
		power *= clampf(float(e[1]) / (0.9 * end), 1.0, 3.0)
		pos.append(Vector4(p.x, p.y, p.z, power))
		col.append(Vector3(c.r * c.r, c.g * c.g, c.b * c.b))
	var n := pos.size()
	pos.resize(LAMPS)
	col.resize(LAMPS)
	material.set_shader_parameter("lamp_n", n)
	material.set_shader_parameter("lamp_pos", pos)
	material.set_shader_parameter("lamp_col", col)


static var _sky_key := ""
static var _sky_ms := -100000
static var _sky_again := false
static var _sky_frame := 0       # Bild, in dem zuletzt gelesen wurde
static var _quality := -1


func _process(_delta: float) -> void:
	## Himmel als Panorama für die Spiegelung abtasten. Das Zurücklesen kostet einmalig etwas Zeit, deshalb nur, wenn
	## sich Sonne oder Wetter merklich ändern, sonst alle 90 s wegen der ziehenden Wolken. Ein Aufruf für alle Kacheln.
	var now := Time.get_ticks_msec()
	if now - _lamp_ms > 400 and material != null and is_inside_tree():
		_lamp_ms = now
		_show_lamps()
	if now - _sky_ms < 700 or material == null or not is_inside_tree():
		return
	var e := get_world_3d().environment
	if e == null or e.sky == null:
		return
	var q := 2 if e.ssil_enabled else (1 if e.ssr_enabled else 0)
	if q != _quality:
		_quality = q
		material.set_shader_parameter("ssr_steps", [0, 14, 22][q])
		material.set_shader_parameter("jitter", 0.22 if get_viewport().use_taa else 0.0)
	var m := e.sky.sky_material as ShaderMaterial
	var key := ""
	if m != null:
		var sd: Vector3 = m.get_shader_parameter("sun_dir")
		key = "%s|%.2f|%.2f|%.1f" % [sd.snapped(Vector3.ONE * 0.012), float(m.get_shader_parameter("cloud_cover")),
			float(m.get_shader_parameter("cloud_dark")), float(m.get_shader_parameter("turbidity"))]
	if key == _sky_key and now - _sky_ms < 90000 and (not _sky_again or Engine.get_process_frames() - _sky_frame < 24):
		return
	# Das Himmelslicht wird über mehrere Bilder nachgerechnet: nach einer Änderung ein zweites Mal lesen. Gezählt werden Bilder,
	# nicht Sekunden: Lädt gerade eine Kachel, war es nach 0,7 s noch das alte, und die Elbe spiegelte nachts den Taghimmel
	_sky_again = key != _sky_key
	_sky_key = key
	_sky_ms = now
	_sky_frame = Engine.get_process_frames()
	var img := RenderingServer.sky_bake_panorama(e.sky.get_rid(), e.background_energy_multiplier, false, Vector2i(256, 128))
	if img == null or img.is_empty():
		return
	img.convert(Image.FORMAT_RGBAH)
	var small := img.duplicate() as Image
	small.resize(8, 4, Image.INTERPOLATE_TRILINEAR)
	var avg := Vector3.ZERO
	for x in 8:
		for y in 2:
			var c := small.get_pixel(x, y)
			avg += Vector3(minf(c.r, 6.0), minf(c.g, 6.0), minf(c.b, 6.0)) / 16.0
	img.generate_mipmaps()
	material.set_shader_parameter("sky_tex", ImageTexture.create_from_image(img))
	material.set_shader_parameter("sky_avg", avg)


static func center_line() -> PackedVector2Array:
	## Fahrwassermitte aus data/elbe.json, flussaufwärts geordnet (Kacheln werden in mehreren Threads gebaut)
	_lock.lock()
	if _line.is_empty():
		var f := FileAccess.open(DataPaths.file("elbe.json"), FileAccess.READ)
		if f != null:
			var d = JSON.parse_string(f.get_as_text())
			if d is Dictionary:
				var l := PackedVector2Array()
				for p in d.get("pts", []):
					l.append(Vector2(p[0], p[1]))
				_line = l
	var r := _line
	_lock.unlock()
	return r


static func is_elbe(w: Dictionary, line: PackedVector2Array) -> bool:
	## Elbe: nahe der Fahrwassermitte und auf Höhe der Gefälleebene (Teiche in den Elbwiesen liegen höher)
	var ring: Array = w["rings"][0]
	var c := Vector2.ZERO
	for p in ring:
		c += Vector2(p[0], p[1])
	c /= ring.size()
	if absf(float(w["level"]) - (ELBE[0] * c.x + ELBE[1] * c.y + ELBE[2])) > 1.0:
		return false
	for p in ring:
		if _near_line(Vector2(p[0], p[1]), line).x < ELBE_REACH:
			return true
	return false


static func _near_line(p: Vector2, line: PackedVector2Array) -> Vector3:
	## (Abstand, Fließrichtung x, z)
	var best := 1e18
	var bi := -1
	for i in line.size():
		var d := p.distance_squared_to(line[i])
		if d < best:
			best = d
			bi = i
	if bi < 0:
		return Vector3(1e9, 0, 0)
	var res := 1e18
	for i in range(maxi(bi - 1, 0), mini(bi + 1, line.size() - 1)):
		res = minf(res, Geometry2D.get_closest_point_to_segment(p, line[i], line[i + 1]).distance_to(p))
	var a := line[maxi(bi - 1, 0)]
	var b := line[mini(bi + 1, line.size() - 1)]
	var t := (a - b).normalized()                    # Liste läuft flussaufwärts
	return Vector3(res, t.x, t.y)


static func shore(waters: Array, i: int) -> Array:
	## Echte Uferstrecken [a, b] eines Polygons: ohne Kachelränder (0,5 m Überstand über die Kachelgrenze) und ohne
	## Schnittkanten zu Nachbarpolygonen (meist sind dort beide Endpunkte gleich, sonst entscheidet _open_parts)
	var other := {}
	for j in waters.size():
		if j == i:
			continue
		for r in waters[j]["rings"]:
			for k in r.size():
				other[_ek(r[k], r[(k + 1) % r.size()])] = true
	var out: Array = []
	var near := _neighbours(waters, i)
	for r in waters[i]["rings"]:
		for k in r.size():
			var p: Array = r[k]
			var q: Array = r[(k + 1) % r.size()]
			if p[0] == q[0] and p[1] == q[1]:
				continue
			if other.has(_ek(p, q)) or _on_border(p[0], q[0], 1000.0) or _on_border(p[1], q[1], 200.0):
				continue
			out.append_array(_open_parts(Vector2(p[0], p[1]), Vector2(q[0], q[1]), near))
	return out


static func _neighbours(waters: Array, i: int) -> Array:
	## Wasserflächen auf ähnlicher Höhe, die an Fläche i heranreichen: [Umriss, Ringe]
	var own := _bounds(waters[i]["rings"][0]).grow(1.0)
	var out: Array = []
	for j in waters.size():
		if j == i or absf(float(waters[j]["level"]) - float(waters[i]["level"])) > 1.0:
			continue
		var box := _bounds(waters[j]["rings"][0]).grow(1.0)
		if not box.intersects(own):
			continue
		var rings: Array = []
		for r: Array in waters[j]["rings"]:
			var ring := PackedVector2Array()
			for p: Array in r:
				ring.append(Vector2(p[0], p[1]))
			rings.append(ring)
		out.append([box, rings])
	return out


static func _bounds(ring: Array) -> Rect2:
	var box := Rect2(ring[0][0], ring[0][1], 0, 0)
	for p: Array in ring:
		box = box.expand(Vector2(p[0], p[1]))
	return box


static func _open_parts(a: Vector2, b: Vector2, near: Array) -> Array:
	## Teile der Kante, an denen kein Nachbarwasser anliegt. Zwei Flächen der Karte teilen sich eine Naht oft mit verschiedenen Eckpunkten.
	## Als Ufer gelesen lag dort Steinschüttung quer im Fluss, bei Übigau auf 190 m
	var hit: Array = []
	var o := (b - a).normalized().orthogonal() * 0.5
	var box := Rect2(a, Vector2.ZERO).expand(b).grow(0.5)
	for e: Array in near:
		if (e[0] as Rect2).intersects(box):
			hit.append(e[1])
	if hit.is_empty():
		return [[a, b]]
	var n := maxi(1, ceili(a.distance_to(b) / 2.0))
	var out: Array = []
	var from := -1
	for k in n + 1:
		var wet := k == n
		if not wet:
			var m := a.lerp(b, (k + 0.5) / n)
			for rings: Array in hit:
				wet = wet or _in_rings(m + o, rings) or _in_rings(m - o, rings)
		if wet and from >= 0:
			out.append([a.lerp(b, float(from) / n), a.lerp(b, float(k) / n)])
			from = -1
		elif not wet and from < 0:
			from = k
	return out


static func _in_rings(p: Vector2, rings: Array) -> bool:
	if not Geometry2D.is_point_in_polygon(p, rings[0]):
		return false
	for k in range(1, rings.size()):
		if Geometry2D.is_point_in_polygon(p, rings[k]):
			return false
	return true


static func _on_border(a: float, b: float, off: float) -> bool:
	if absf(a - b) > 0.02:
		return false
	var m := fposmod(a - off, 2000.0)
	return absf(m - 0.5) < 0.03 or absf(m - 1999.5) < 0.03


static func _ek(p: Array, q: Array) -> String:
	var a := "%d,%d" % [roundi(float(p[0]) * 20.0), roundi(float(p[1]) * 20.0)]
	var b := "%d,%d" % [roundi(float(q[0]) * 20.0), roundi(float(q[1]) * 20.0)]
	return a + "|" + b if a < b else b + "|" + a


func _surface(waters: Array, wi: int) -> void:
	var w: Dictionary = waters[wi]
	var line := center_line()
	var elbe := is_elbe(w, line)
	var ys: Array = w.get("ys", [])
	var pts := PackedVector2Array()
	var hs := PackedFloat32Array()
	for r in w["rings"]:
		for p in r:
			var y := float(w["level"])
			if elbe:
				# ein Pegel je Polygon ergab Stufen bis 0,7 m quer durch den Fluss
				y = ELBE[0] * p[0] + ELBE[1] * p[1] + ELBE[2]
			elif w.has("plane"):
				var pl: Array = w["plane"]
				y = pl[0] * p[0] + pl[1] * p[1] + pl[2]
			elif hs.size() < ys.size():
				y = float(ys[hs.size()])
			pts.append(Vector2(p[0], p[1]))
			hs.append(y - SINK)
	var tris := PackedInt32Array()
	for t in w["tris"]:
		tris.append(int(t))
	var segs := shore(waters, wi)
	var sa := PackedVector2Array()
	var sb := PackedVector2Array()
	for s in segs:
		sa.append(s[0])
		sb.append(s[1])
	var area := 0.0
	for t in range(0, tris.size(), 3):
		area += absf((pts[tris[t + 1]] - pts[tris[t]]).cross(pts[tris[t + 2]] - pts[tris[t]])) * 0.5
	var peri := 0.0
	for s in segs:
		peri += (s[0] as Vector2).distance_to(s[1])
	# Umlaufsinn des Außenrings: danach zeigt die Normale der Uferstrecken nach außen (Löcher laufen gegensinnig)
	var ring: Array = w["rings"][0]
	var sgn := 0.0
	for k in ring.size():
		sgn += Vector2(ring[k][0], ring[k][1]).cross(Vector2(ring[(k + 1) % ring.size()][0], ring[(k + 1) % ring.size()][1]))
	var wind := 1.0 if sgn > 0.0 else -1.0
	var width := clampf(2.0 * area / maxf(peri, 1.0), 2.0, 140.0)

	# Uferabstand je Punkt (z = Richtung zum Ufer steckt in near)
	var near := PackedVector2Array()
	for p in pts:
		near.append(_nearest(p, sa, sb))
	# Netz verfeinern: Kante teilen, solange der Uferabstand in ihrer Mitte nicht zum Mittelwert der Enden passt.
	# Beide Nachbardreiecke teilen dieselbe Kante am selben Punkt, es entstehen keine Löcher.
	# Ergebnis je Kante über alle Durchgänge merken: Eine geteilte Kante taucht nie wieder auf, eine ungeteilte bleibt es.
	var mids := {}
	for step in 7:
		var next := PackedInt32Array()
		var any := false
		for t in range(0, tris.size(), 3):
			var c := [tris[t], tris[t + 1], tris[t + 2]]
			var m := [-1, -1, -1]
			var cnt := 0
			for e in 3:
				var a: int = c[e]
				var b: int = c[(e + 1) % 3]
				var key := (mini(a, b) << 24) | maxi(a, b)
				if not mids.has(key):
					mids[key] = _split(a, b, pts, hs, near, sa, sb)
				m[e] = mids[key]
				if m[e] >= 0:
					cnt += 1
			if cnt == 0:
				next.append_array([c[0], c[1], c[2]])
				continue
			any = true
			if cnt == 3:
				next.append_array([c[0], m[0], m[2], m[0], c[1], m[1], m[2], m[1], c[2], m[0], m[1], m[2]])
			elif cnt == 1:
				for e in 3:
					if m[e] >= 0:
						var o: int = c[(e + 2) % 3]
						next.append_array([c[e], m[e], o, m[e], c[(e + 1) % 3], o])
			else:
				for e in 3:
					if m[e] < 0:
						# ungeteilte Kante e: Trapez c[e], c[e+1], m[e+1], m[e+2] und Spitze
						var p0: int = c[e]
						var p1: int = c[(e + 1) % 3]
						var top: int = c[(e + 2) % 3]
						var m1: int = m[(e + 1) % 3]
						var m2: int = m[(e + 2) % 3]
						next.append_array([p0, p1, m1, p0, m1, m2, m2, m1, top])
		tris = next
		if not any:
			break

	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var uv := PackedVector2Array()
	var uv2 := PackedVector2Array()
	var col := PackedColorArray()
	var grad := Vector2.ZERO
	if not elbe and ys.size() > 2:
		grad = _downhill(pts, hs)
	for i in pts.size():
		var p := pts[i]
		var d := near[i].distance_to(p)
		var dir := (near[i] - p).normalized() if d > 0.05 else _outward(p, sa, sb) * wind
		var fl := grad * 0.6 * smoothstep(0.0, 1.5, d)
		if elbe:
			var c := _near_line(p, line)
			# Hafenbecken liegen abseits der Fahrwassermitte und stehen nahezu
			var sp := 1.05 * (0.18 + 0.82 * smoothstep(0.0, 22.0, d)) * (1.0 - smoothstep(75.0, 120.0, c.x))
			fl = Vector2(c.y, c.z) * sp
		v.append(Vector3(p.x, hs[i], p.y))
		n.append(Vector3.UP)
		uv.append(Vector2(d, width))
		uv2.append(fl)
		col.append(Color(dir.x * 0.5 + 0.5, dir.y * 0.5 + 0.5, _mouth(p) if elbe else (0.5 if ys.size() > 2 else 0.0), 1.0))
	var idx := PackedInt32Array()
	for t in range(0, tris.size(), 3):
		var a := tris[t]
		var b := tris[t + 1]
		var c := tris[t + 2]
		var cr := (pts[b] - pts[a]).cross(pts[c] - pts[a])
		if absf(cr) < 1e-5:
			continue
		# Vorderseite nach oben (Uhrzeigersinn von oben gesehen)
		if cr > 0.0:
			idx.append_array([a, b, c])
		else:
			idx.append_array([a, c, b])
	if idx.is_empty():
		return
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_NORMAL] = n
	arr[Mesh.ARRAY_TEX_UV] = uv
	arr[Mesh.ARRAY_TEX_UV2] = uv2
	arr[Mesh.ARRAY_COLOR] = col
	arr[Mesh.ARRAY_INDEX] = idx
	add_mesh(arr)


func add_mesh(arr: Array) -> void:
	if material == null:
		material = _material(null)
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	Ladetakt.netz(arr)
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = material
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)


static func _mouth(p: Vector2) -> float:
	## Kennung für den Shader: 1 Elbe, 0,5 Bach. Das letzte Stück der Weißeritz westlich der Kachelgrenze x = -3000 liegt auf Elbhöhe
	## und zählt deshalb zur Elbe, östlich davon ist sie ein Bach. Die Farbe wechselte genau auf der Grenze. Jetzt geht sie
	## ab der Elbe auf 24 m in den Bach über
	if p.x < -3082.0 or p.x > -2999.0 or p.y < -1500.0 or p.y > -1390.0:
		return 1.0
	var a := Vector2(-3081.0, -1485.5)               # Naht zur Elbe
	return 1.0 - 0.5 * smoothstep(0.0, 24.0, (p - a).dot((Vector2(-3005.8, -1498.3) - a).normalized().orthogonal() * -1.0))


static func _outward(p: Vector2, sa: PackedVector2Array, sb: PackedVector2Array) -> Vector2:
	## Richtung zum Land für Punkte auf der Uferlinie: Mittel der Normalen anliegender Strecken. Mit Nullvektoren
	## kippte die Richtung innerhalb eines Dreiecks, das ergab dunkle Splitter in der Spiegelung.
	var n := Vector2.ZERO
	for i in sa.size():
		if sa[i].distance_squared_to(p) > 0.01 and sb[i].distance_squared_to(p) > 0.01 \
				and Geometry2D.get_closest_point_to_segment(p, sa[i], sb[i]).distance_squared_to(p) > 0.01:
			continue
		var t := (sb[i] - sa[i]).normalized()
		n += Vector2(t.y, -t.x)
	return n.normalized()


static func _nearest(p: Vector2, sa: PackedVector2Array, sb: PackedVector2Array) -> Vector2:
	var best := 1e18
	var res := p + Vector2(60.0, 0.0)
	for i in sa.size():
		var q := Geometry2D.get_closest_point_to_segment(p, sa[i], sb[i])
		var d := p.distance_squared_to(q)
		if d < best:
			best = d
			res = q
	return res


static func _split(a: int, b: int, pts: PackedVector2Array, hs: PackedFloat32Array, near: PackedVector2Array, sa: PackedVector2Array, sb: PackedVector2Array) -> int:
	## Nummer des neuen Mittelpunkts oder -1. Packed-Arrays kommen in GDScript als Verweis an.
	var p := pts[a]
	var q := pts[b]
	var l := p.distance_to(q)
	if l < 4.0:
		return -1
	var m := (p + q) * 0.5
	var c := _nearest(m, sa, sb)
	var d := c.distance_to(m)
	var lin := (near[a].distance_to(p) + near[b].distance_to(q)) * 0.5
	if l < 70.0 and absf(d - lin) < 0.5 + 0.10 * d:
		return -1
	pts.append(m)
	hs.append((hs[a] + hs[b]) * 0.5)
	near.append(c)
	return pts.size() - 1


static func _downhill(pts: PackedVector2Array, hs: PackedFloat32Array) -> Vector2:
	## Gefällerichtung der Bäche: Ausgleichsebene durch die Wasserhöhen der Ringpunkte
	var c := Vector2.ZERO
	var h := 0.0
	for i in pts.size():
		c += pts[i]
		h += hs[i]
	c /= pts.size()
	h /= pts.size()
	var xx := 0.001
	var zz := 0.001
	var xz := 0.0
	var xh := 0.0
	var zh := 0.0
	for i in pts.size():
		var d := pts[i] - c
		var y := hs[i] - h
		xx += d.x * d.x
		zz += d.y * d.y
		xz += d.x * d.y
		xh += d.x * y
		zh += d.y * y
	var det := xx * zz - xz * xz
	if absf(det) < 1e-6:
		return Vector2.ZERO
	return -Vector2(xh * zz - zh * xz, zh * xx - xh * xz).normalized() * signf(det)
