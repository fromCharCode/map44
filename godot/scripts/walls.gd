class_name Walls
extends Node3D
## Mauern, Stützmauern (Brühlsche Terrasse), Zäune und Treppen aus OSM-Linien.

const CELL := 250.0
const CAP := 0.16                       # Stärke der Abdeckplatten auf Sandstein- und Betonmauern
const RAMP := 7.0                       # Stützmauern bis zu diesem Abstand neben Tunnel, Rampe oder Trog sind aus Beton

var terrain: Terrain
var mat_wall: StandardMaterial3D
var mat_brick: StandardMaterial3D
var mat_stone: Material
var mat_fence: StandardMaterial3D
var _solid: Dictionary = {}     # Zelle -> {mat -> {v,n,i}} und faces
var _faces: Dictionary = {}


func build(t: Terrain, city: Dictionary) -> void:
	terrain = t
	mat_stone = BridgeMasonry.material(true, true)     # Quaderlagen wie an den Elbbrücken
	mat_wall = _tri_mat("plaster_b", 0.78)
	mat_brick = _tri_mat("brick", 1.0)
	mat_fence = _fence_material()
	var mats := {"stone": mat_stone, "wall": mat_wall, "brick": mat_brick, "beton": BridgeParts.concrete(true, true, (city.get("tunnels", []) as Array).any(func(t: Dictionary) -> bool: return t["name"] == "Wiener Platz"))}
	if (city.get("tunnels", []) as Array).any(func(t: Dictionary) -> bool: return String(t.get("name", "")).begins_with("Waldschl")):
		mats["beton"] = Tunnels.rampenmauer()          # helle Fertigteilplatten wie die Rampenwände aus tunnels.gd
	_ramps.clear()
	for tr: Dictionary in (city.get("tunnels", []) as Array) + (city.get("troughs", []) as Array):
		var l := PackedVector2Array()
		var src: Array = tr["pts"]
		for k in src.size():                     # Stützpunkte alle 2 m, jeder vierte reicht
			if k % 4 == 0 or k == src.size() - 1:
				l.append(Vector2(src[k][0], src[k][1]))
		if l.size() > 1:
			var box := Rect2(l[0], Vector2.ZERO)
			for q in l:
				box = box.expand(q)
			var reach := float(tr["w"]) * 0.5 + RAMP
			_ramps.append([l, reach, box.grow(reach)])
	_step_pts.clear()
	for st0 in city["steps"]:
		if float(st0.get("width", 0.0)) < 8.0:
			continue                              # nur Freitreppen
		for q in st0["pts"]:
			_step_pts.append(Vector2(q[0], q[1]))
	# Gleise (ohne Tunnel) in ein Raster: Widerlagermauern queren die Gleise und dürfen dort nicht über die
	# Gleisebene ragen (die 1-m-Brüstung lag sonst als Balken quer über den Schienen)
	_rail_grid.clear()
	for rl in city.get("rails", []):
		if rl.get("tunnel", false):
			continue
		var rp: Array = rl["pts"]
		for i in rp.size() - 1:
			var ra := Vector2(rp[i][0], rp[i][1])
			var rb := Vector2(rp[i + 1][0], rp[i + 1][1])
			var n := maxi(1, int(ceil(ra.distance_to(rb) / 6.0)))
			for k in n + 1:
				var q := ra.lerp(rb, float(k) / float(n))
				var ck := Vector2i(floori(q.x / 8.0), floori(q.y / 8.0))
				if not _rail_grid.has(ck):
					_rail_grid[ck] = []
				(_rail_grid[ck] as Array).append([ra, rb, minf(float(rp[i][2]), float(rp[i + 1][2]))])
	_wet = RiverBank.wet_areas(city.get("water", []))
	RiverBank.clear_furniture(terrain, city, _wet)
	StreamBank.survey(terrain, city)
	_gaps = WallGaps.of(city, terrain)
	for b in city["barriers"]:
		if b["kind"] == "retaining_wall" and _at_ramp(b["pts"]):
			b["beton"] = true
		if b.get("_ufer", false):                # Ufermauern der Weißeritz baut stream_bank.gd
			continue
		if b["kind"] == "fence" or b.has("top"):
			_barrier(b)
			continue
		for part: Array in _gaps.cut(b["pts"]):
			var c: Dictionary = b.duplicate()
			c["pts"] = part
			_barrier(c)
	for st in city["steps"]:
		_steps(st)
	_cheeks(city)
	_flush(mats)
	RiverBank.build(self, terrain, city.get("water", []), city.get("bridge_arches", {}))
	StreamLevel.build(self, terrain, city)
	Hegereiter.build(self, terrain)
	StreamWalls.build(self, terrain)
	RailDam.build(self, terrain)


func _ready() -> void:
	BridgeParts.light_tile(get_parent() as Tile)


func _at_ramp(pts: Array) -> bool:
	## Stützmauer an einer Tunnelrampe: mindestens die halbe Länge liegt neben Tunnel oder Trog. Alle Straßentunnel der Stadt sind
	## nach 1990 gebaut, ihre Wände sind aus Beton. Ufer- und Terrassenmauern bleiben Sandstein
	if _ramps.is_empty():
		return false
	var hit := 0.0
	var all := 0.0
	for i in pts.size() - 1:
		var a := Vector2(pts[i][0], pts[i][1])
		var b := Vector2(pts[i + 1][0], pts[i + 1][1])
		var n := maxi(1, int(a.distance_to(b) / 4.0))
		var part := a.distance_to(b) / n
		for k in n:
			var q := a.lerp(b, (k + 0.5) / n)
			all += part
			for r: Array in _ramps:
				if not (r[2] as Rect2).has_point(q):
					continue
				var l: PackedVector2Array = r[0]
				if range(l.size() - 1).any(func(j: int) -> bool: return Geometry2D.get_closest_point_to_segment(q, l[j], l[j + 1]).distance_to(q) < r[1]):
					hit += part
					break
	return hit > all * 0.5


func _at_water(pts: Array) -> bool:
	## Ufermauer: Wasser höchstens 4 m neben einem Punkt der Mauerlinie
	for i in pts.size() - 1:
		var a := Vector2(pts[i][0], pts[i][1])
		var b := Vector2(pts[i + 1][0], pts[i + 1][1])
		var n := maxi(1, int(a.distance_to(b) / 10.0))
		for k in n + 1:
			for e in 8:
				var q := a.lerp(b, float(k) / n) + Vector2.from_angle(e * PI / 4.0) * 4.0
				if _wet.any(func(w: Array) -> bool: return (w[1] as Rect2).has_point(q)) and RiverBank.is_wet(_wet, q, terrain.height_at(q.x, q.y)):
					return true
	return false


var _ramps: Array = []                   # Tunnel und Tröge der Kachel: [Mittellinie, halbe Breite mit Umkreis, Rahmen]
var _rail_grid: Dictionary = {}
var _gaps: WallGaps                      # Öffnungen an Straßen, Durchfahrten und Treppen
var _wet: Array = []                     # stehendes Wasser und Elbe (river_bank.gd: wet_areas)


func _crosses_rail(pts: Array) -> bool:
	## Widerlagermauer: Die Mauerlinie kreuzt ein Gleis (Stützmauern neben dem Gleis tun das nicht)
	for i in pts.size() - 1:
		var a := Vector2(pts[i][0], pts[i][1])
		var b := Vector2(pts[i + 1][0], pts[i + 1][1])
		var n := maxi(1, int(ceil(a.distance_to(b) / 6.0)))
		for k in n + 1:
			var q := a.lerp(b, float(k) / float(n))
			var c := Vector2i(floori(q.x / 8.0), floori(q.y / 8.0))
			for dx in range(-1, 2):
				for dz in range(-1, 2):
					for sg in _rail_grid.get(c + Vector2i(dx, dz), []):
						if Geometry2D.segment_intersects_segment(a, b, sg[0], sg[1]) != null:
							return true
	return false


func _rail_y(p: Vector2, dist: float) -> float:
	## Höhe des tiefsten Gleises im Umkreis (INF, wenn keines): Mauern dürfen dort nicht über die Schwellen ragen
	var c := Vector2i(floori(p.x / 8.0), floori(p.y / 8.0))
	var y := INF
	var rr := maxi(1, int(ceil(dist / 8.0)))
	for dx in range(-rr, rr + 1):
		for dz in range(-rr, rr + 1):
			for sg in _rail_grid.get(c + Vector2i(dx, dz), []):
				if Geometry2D.get_closest_point_to_segment(p, sg[0], sg[1]).distance_to(p) < dist:
					y = minf(y, float(sg[2]))
	return y


func _tri_mat(name: String, tint: float) -> StandardMaterial3D:
	return TexLib.tri_material(name, tint)      # gemeinsam für alle Kacheln (komprimiert, einmal geladen)


func _fence_material() -> StandardMaterial3D:
	var img := Image.create(64, 64, true, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	for x in 64:
		for y in 64:
			var bar := (x % 8) < 2
			var rail := y < 3 or y > 60 or (y > 30 and y < 33)
			if bar or rail:
				img.set_pixel(x, y, Color(0.08, 0.09, 0.1, 1.0))
	img.generate_mipmaps()
	var m := StandardMaterial3D.new()
	m.albedo_texture = ImageTexture.create_from_image(img)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	m.alpha_scissor_threshold = 0.5
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.roughness = 0.55
	m.metallic = 0.6
	m.uv1_scale = Vector3(1.0 / 1.6, 1.0 / 1.4, 1.0)   # 1 Kachel = 8 Stäbe auf 1,6 m, 1,4 m hoch
	return m


static var _draht: StandardMaterial3D


static func _wildzaun() -> StandardMaterial3D:
	## Wildschutzzaun neben der Autobahn: verzinktes Knotengeflecht an Pfosten alle 6 m. Ein Draht ist 2,5 mm stark, im Bild also nur ein
	## Grauschleier, deshalb halb durchsichtig statt ausgestanzt
	if _draht != null:
		return _draht
	var img := Image.create(256, 64, true, Image.FORMAT_RGBA8)
	img.fill(Color(0.42, 0.44, 0.45, 0.0))
	for x in 256:
		for y in 64:
			if x < 4:
				img.set_pixel(x, y, Color(0.40, 0.41, 0.41, 1.0))
			elif x % 6 == 0 or y % (6 if y < 32 else 4) == 0:
				img.set_pixel(x, y, Color(0.42, 0.44, 0.45, 0.22))
	img.generate_mipmaps()
	_draht = StandardMaterial3D.new()
	_draht.albedo_texture = ImageTexture.create_from_image(img)
	_draht.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_draht.cull_mode = BaseMaterial3D.CULL_DISABLED
	_draht.roughness = 0.6
	_draht.metallic = 0.3
	_draht.uv1_scale = Vector3(1.0 / 6.0, 1.0, 1.0)
	return _draht


func _cell(x: float, z: float) -> Vector2i:
	return Vector2i(floori((x + 1000.0) / CELL), floori((z + 1000.0) / CELL))


func _bucket(cell: Vector2i, key: String) -> Dictionary:
	if not _solid.has(cell):
		_solid[cell] = {}
		_faces[cell] = PackedVector3Array()
	var d: Dictionary = _solid[cell]
	if not d.has(key):
		d[key] = {"v": PackedVector3Array(), "n": PackedVector3Array(), "i": PackedInt32Array(), "uv": PackedVector2Array(), "uv2": PackedVector2Array()}
	return d[key]


func _quad(b: Dictionary, p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3, n: Vector3, d0 := 2.5, d1 := 2.5, top := 2.5, cap := 0.0, run := Vector2(NAN, NAN), wet := false) -> void:
	## d0, d1, top: Abstand der Punkte p0, p1 und der Oberkante p2-p3 zur Abdeckung darüber (Patina), cap = 1 an der Abdeckung selbst
	## run: Strecke entlang der Mauer an p0 und p1. Damit laufen Steine und Fugen um Bögen durch, sonst gilt die Lage in der Welt
	## wet: Mauer am Wasser (große Quader, Algen an der Wasserlinie)
	var k: int = b["v"].size()
	b["v"].append_array(PackedVector3Array([p0, p1, p2, p3]))
	b["n"].append_array(PackedVector3Array([n, n, n, n]))
	b["uv"].append_array(PackedVector2Array([Vector2(d0, cap), Vector2(d1, cap), Vector2(top, cap), Vector2(top, cap)]))
	var w := 2.0 if wet else 1.0
	if is_nan(run.x):
		b["uv2"].append_array(PackedVector2Array([Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO]))
	else:
		b["uv2"].append_array(PackedVector2Array([Vector2(run.x, w), Vector2(run.y, w), Vector2(run.y, w), Vector2(run.x, w)]))
	# Umlauf nach der längeren Diagonale: An spitz zulaufenden Stücken ist ein Dreieck ohne Fläche
	if (p2 - p0).cross(p3 - p1).dot(n) > 0.0:
		b["i"].append_array(PackedInt32Array([k, k + 2, k + 1, k, k + 3, k + 2]))
	else:
		b["i"].append_array(PackedInt32Array([k, k + 1, k + 2, k, k + 2, k + 3]))


var _step_pts: Array = []


func _near_steps(pts: Array) -> bool:
	## Treppenwangen bleiben schlanke Mauern (sonst verdecken breite Mauerblöcke Treppe und Figuren)
	for q in pts:
		var v := Vector2(q[0], q[1])
		for sp: Vector2 in _step_pts:
			if v.distance_to(sp) < 16.0:
				return true
	return false


func _barrier(bar: Dictionary) -> void:
	var kind: String = bar["kind"]
	var pts := _clean(bar["pts"])
	if pts.size() < 2:
		return
	var key := "wall"
	var thick := 0.3
	var default_h := 1.9
	match kind:
		"retaining_wall":
			key = "beton" if bar.get("beton", false) else "stone"
			thick = 0.75 if key == "beton" else 0.55
		"city_wall":
			key = "stone"
			thick = 0.9
			default_h = 5.0
		"fence":
			thick = 0.04
			default_h = 1.5
		_:
			var r := fposmod(float(pts[0][0]) * 7.1 + float(pts[0][1]) * 3.3, 1.0)
			var m: String = bar["mat"]
			if m == "brick" or (m == "" and r < 0.12):
				key = "brick"
			elif m == "stone" or m == "sandstone" or (m == "" and r < 0.6):
				key = "stone"
			if bar.get("beton", false):          # Stützwand an der Autobahn (autobahn.gd)
				key = "beton"
				thick = 0.5
	var h: float = bar["h"] if bar["h"] != null else default_h
	h = clampf(h, 0.3, 12.0)
	# Hohe Stützmauern (Terrassen, Bastionen): Ober- und Unterkante aus einem breiten Geländeschnitt, entlang der
	# Mauer geglättet – vorher je Abschnitt nur 1,6 m beidseits abgetastet, was an steilen Kanten eine gezackte
	# Mauerkrone und Lücken ergab
	var tops: Array = []
	var bots: Array = []
	var fixed: bool = bar.get("top") is Array                # Oberkante je Punkt (underpass.gd), schon auf Deck und Damm abgestimmt
	if bar.has("top"):                       # feste Maße (elb_bridges_city.gd): Kammerwand am Blauen Wunder
		thick = float(bar["thick"])
		if fixed:
			pts = bar["pts"]
		for i in pts.size():
			tops.append(float(bar["top"][i] if fixed else bar["top"]) - 1.0)
			bots.append(float(bar["bot"]) + 0.6)
	elif kind == "retaining_wall" or kind == "city_wall":
		var prof := {} if _near_steps(pts) else _wall_profile(pts)
		if not prof.is_empty():
			pts = prof["pts"]
			tops = prof["top"]
			bots = prof["bot"]
			if float(prof["big"]) >= 5.0 and key != "beton":
				thick = 3.2      # Terrassenmauer: deckt die Rasterstufen der Geländekante (bis 1,5 m vor der Linie) mit ab
				# an Bahnbrücken (Widerlager) nicht: Die breiten Kronen lagen als schräge Platten auf Deck und Straße
				for q in pts:
					if _rail_y(Vector2(q[0], q[1]), 25.0) != INF:
						thick = 0.55
						break
	# Widerlagermauern (kreuzen ein Gleis) liegen auf ganzer Länge im Brückenbereich: Krone überall unter der
	# Gleisebene (Umkreis 30 m), sonst blieben Keilstücke auf breiten Gleisdecks liegen
	var rail_r := thick * 0.5 + 3.4
	if (kind == "retaining_wall" or kind == "city_wall") and _crosses_rail(pts):
		rail_r = 30.0
	var corner := _corners(pts, thick * 0.5)
	var run := float(bar.get("run", 0.0))      # Steinbild läuft über benachbarte Stücke weiter
	var wet := key == "stone" and _at_water(pts)
	for i in pts.size() - 1:
		var a := Vector2(pts[i][0], pts[i][1])
		var b := Vector2(pts[i + 1][0], pts[i + 1][1])
		var d := b - a
		var L := d.length()
		if L < 0.2:
			continue
		var t := d / L
		var nrm := Vector2(-t.y, t.x)
		var ga := terrain.height_at(a.x, a.y)
		var gb := terrain.height_at(b.x, b.y)
		var ya_bot := ga - 0.35
		var yb_bot := gb - 0.35
		var ya_top := ga + h
		var yb_top := gb + h
		if not tops.is_empty():
			ya_top = minf(float(tops[i]) + 1.0, INF if fixed else _rail_y(a, rail_r) - 0.35)
			yb_top = minf(float(tops[i + 1]) + 1.0, INF if fixed else _rail_y(b, rail_r) - 0.35)
			ya_bot = float(bots[i]) - 0.6
			yb_bot = float(bots[i + 1]) - 0.6
		elif kind == "retaining_wall" or kind == "city_wall":
			# Stützmauer: Oberkante an der höheren Seite (+ Brüstung), Unterkante an der tieferen.
			# Stadtmauern sind meist Terrassen-/Bastionsmauern; freistehend nur bei ebenem Gelände.
			var la := terrain.height_at(a.x + nrm.x * 1.6, a.y + nrm.y * 1.6)
			var ra := terrain.height_at(a.x - nrm.x * 1.6, a.y - nrm.y * 1.6)
			var lb := terrain.height_at(b.x + nrm.x * 1.6, b.y + nrm.y * 1.6)
			var rb := terrain.height_at(b.x - nrm.x * 1.6, b.y - nrm.y * 1.6)
			var step_h := maxf(absf(la - ra), absf(lb - rb))
			if kind == "retaining_wall" or step_h > 1.2:
				var parapet := 1.0 if kind == "city_wall" else 0.2
				ya_top = minf(maxf(la, ra) + parapet, _rail_y(a, rail_r) - 0.35)
				yb_top = minf(maxf(lb, rb) + parapet, _rail_y(b, rail_r) - 0.35)
				ya_bot = minf(la, ra) - 0.4
				yb_bot = minf(lb, rb) - 0.4
				if kind == "retaining_wall" and bar["h"] != null:
					if _rail_y(a, rail_r) == INF:
						ya_top = maxf(ya_top, ga + 0.3)
		var cell := _cell(a.x, a.y)
		if kind == "fence":
			var mid := (a + b) * 0.5
			if RiverBank.is_wet(_wet, mid, terrain.height_at(mid.x, mid.y)) and (RiverBank.is_wet(_wet, a, ga) or RiverBank.is_wet(_wet, b, gb)):
				continue                                         # ungenaue Kartenlinie: Zaun stünde im Teich
			var f := _bucket(cell, "draht" if bar.get("wild", false) else "fence")
			var o := Vector3(0, 0, 0)
			var base_a := Vector3(a.x, ga, a.y)
			var base_b := Vector3(b.x, gb, b.y)
			var top_a := base_a + Vector3(0, 1.4, 0)
			var top_b := base_b + Vector3(0, 1.4, 0)
			var k: int = f["v"].size()
			f["v"].append_array([base_a, base_b, top_b, top_a])
			f["n"].append_array([Vector3(nrm.x, 0, nrm.y), Vector3(nrm.x, 0, nrm.y), Vector3(nrm.x, 0, nrm.y), Vector3(nrm.x, 0, nrm.y)])
			f["uv"].append_array([Vector2(0, 1), Vector2(L, 1), Vector2(L, 0), Vector2(0, 0)])
			# Umlauf passend zur Normalen: Das Material ist doppelseitig, Godot dreht die Normale auf der Rückseite um. Andersherum
			# gewickelt lag jeder Zaun auf der Sonnenseite im Schatten.
			f["i"].append_array([k, k + 2, k + 1, k, k + 3, k + 2])
			continue
		var bk := _bucket(cell, key)
		var n3 := Vector3(nrm.x, 0, nrm.y)
		var th := thick * 0.5
		var na: Vector2 = corner[i]
		var nb: Vector2 = corner[i + 1]
		var al := 1.0                                            # Anteil der Dicke je Seite und Ende
		var ar := 1.0
		var bl := 1.0
		var br := 1.0
		if th > 0.5:
			al = _gaps.room(a, na.normalized(), th) / th
			ar = _gaps.room(a, -na.normalized(), th) / th
			bl = _gaps.room(b, nb.normalized(), th) / th
			br = _gaps.room(b, -nb.normalized(), th) / th
		var a_l := Vector3(a.x + na.x * al, 0, a.y + na.y * al)
		var a_r := Vector3(a.x - na.x * ar, 0, a.y - na.y * ar)
		var b_l := Vector3(b.x + nb.x * bl, 0, b.y + nb.y * bl)
		var b_r := Vector3(b.x - nb.x * br, 0, b.y - nb.y * br)
		var up := Vector3.UP
		# Auf der linken Seite laufen die Flächenkoordinaten des Shaders gegen die Mauerlinie
		var rl := Vector2(-run, -run - L)
		var rr := Vector2(run, run + L)
		run += L
		var c := CAP if key in ["stone", "beton"] and minf(ya_top - ya_bot, yb_top - yb_bot) > 0.9 else 0.0
		var ta := ya_top - c
		var tb := yb_top - c
		var da := ta - ya_bot
		var db := tb - yb_bot
		# linke Seite
		_quad(bk, a_l + up * ya_bot, b_l + up * yb_bot, b_l + up * tb, a_l + up * ta, n3, da, db, 0.0, 0.0, rl, wet)
		# rechte Seite
		_quad(bk, a_r + up * ya_bot, b_r + up * yb_bot, b_r + up * tb, a_r + up * ta, -n3, da, db, 0.0, 0.0, rr, wet)
		# Stirnflächen an den Enden der Linie
		var tv := Vector3(t.x, 0, t.y)
		if i == 0:
			_quad(bk, a_l + up * ya_bot, a_r + up * ya_bot, a_r + up * ta, a_l + up * ta, -tv, da, da, 0.0)
		if i == pts.size() - 2:
			_quad(bk, b_l + up * yb_bot, b_r + up * yb_bot, b_r + up * tb, b_l + up * tb, tv, db, db, 0.0)
		# Abdeckplatten mit 5 cm Überstand, sonst nur die Oberseite
		var oa := Vector3(na.x, 0, na.y).normalized() * (0.05 if c > 0.0 else 0.0)
		var ob := Vector3(nb.x, 0, nb.y).normalized() * (0.05 if c > 0.0 else 0.0)
		var cal := a_l + oa
		var car := a_r - oa
		var cbl := b_l + ob
		var cbr := b_r - ob
		_quad(bk, cal + up * ya_top, cbl + up * yb_top, cbr + up * yb_top, car + up * ya_top, up)
		if c > 0.0:
			_quad(bk, cal + up * ta, cbl + up * tb, cbl + up * yb_top, cal + up * ya_top, n3, c, c, 0.0, 1.0, rl, wet)
			_quad(bk, car + up * ta, cbr + up * tb, cbr + up * yb_top, car + up * ya_top, -n3, c, c, 0.0, 1.0, rr, wet)
			_quad(bk, a_l + up * ta, b_l + up * tb, cbl + up * tb, cal + up * ta, -up, 0.0, 0.0, 0.0, 1.0)
			_quad(bk, a_r + up * ta, b_r + up * tb, cbr + up * tb, car + up * ta, -up, 0.0, 0.0, 0.0, 1.0)
			if i == 0:
				_quad(bk, cal + up * ta, car + up * ta, car + up * ya_top, cal + up * ya_top, -tv, c, c, 0.0, 1.0)
			if i == pts.size() - 2:
				_quad(bk, cbl + up * tb, cbr + up * tb, cbr + up * yb_top, cbl + up * yb_top, tv, c, c, 0.0, 1.0)
		_collide(cell, a_l, b_l, a_r, b_r, Vector2(ya_bot, yb_bot), Vector2(ya_top, yb_top))


func _collide(cell: Vector2i, a_l: Vector3, b_l: Vector3, a_r: Vector3, b_r: Vector3, bot: Vector2, top: Vector2) -> void:
	## Kollision eines Mauerstücks: nur Flächen, die mehr als 20 cm aus dem Boden ragen. Stücke auf einer Fahrbahn bleiben durchlässig
	var n := maxi(1, ceili(a_l.distance_to(b_l) / 1.5))
	var from := -1
	for k in n + 1:
		var free := k < n
		for h: float in ([0.0, 0.5, 1.0] if free else []):       # Mitte und beide Enden, sonst stünde noch eine Ecke im Weg
			var f := (float(k) + h) / n
			var l := a_l.lerp(b_l, f)
			var r := a_r.lerp(b_r, f)
			var lo := lerpf(bot.x, bot.y, f)
			var hi := lerpf(top.x, top.y, f)
			free = free and not _gaps.blocks(Vector2(l.x, l.z), lo, hi) and not _gaps.blocks(Vector2(r.x, r.z), lo, hi)
		if free and from < 0:
			from = k
		elif not free and from >= 0:
			var f0 := float(from) / n
			var f1 := float(k) / n
			_solid_box(cell, [a_l.lerp(b_l, f0), a_l.lerp(b_l, f1), a_r.lerp(b_r, f1), a_r.lerp(b_r, f0)],
				[lerpf(bot.x, bot.y, f0), lerpf(bot.x, bot.y, f1)], [lerpf(top.x, top.y, f0), lerpf(top.x, top.y, f1)])
			from = -1


func _solid_box(cell: Vector2i, q: Array, bot: Array, top: Array) -> void:
	## q: links Anfang, links Ende, rechts Ende, rechts Anfang
	var y := [top[0], top[1], top[1], top[0]]
	var lo := [bot[0], bot[1], bot[1], bot[0]]
	var out := PackedVector3Array()
	var rise := INF                              # wie hoch die Krone über dem höheren Boden liegt
	var cap: Array = []
	for i in 4:
		var j := (i + 1) % 4
		var a: Vector3 = q[i]
		var b: Vector3 = q[j]
		var m := (a + b) * 0.5
		var g := terrain.height_at(m.x, m.z)
		var over: float = (y[i] + y[j]) * 0.5 - g
		if i % 2 == 0:
			rise = minf(rise, over)
		cap.append(Vector3(a.x, y[i], a.z))
		if over < 0.2:
			continue
		var a0 := Vector3(a.x, maxf(lo[i], g - 1.5), a.z)
		var b0 := Vector3(b.x, maxf(lo[j], g - 1.5), b.z)
		var a1 := Vector3(a.x, y[i], a.z)
		var b1 := Vector3(b.x, y[j], b.z)
		out.append_array(PackedVector3Array([a0, b0, b1, a0, b1, a1]))
	if rise < 1.0:                               # Krone in Reichweite der Räder
		out.append_array(PackedVector3Array([cap[0], cap[1], cap[2], cap[0], cap[2], cap[3]]))
	if not out.is_empty():
		_faces[cell].append_array(out)


func _cheeks(city: Dictionary) -> void:
	## Stützkanten der Straße vor kurzen Brücken (short_decks.gd): Krone 5 cm über dem Fahrbahnrand, Fuß im Gelände
	for d in terrain.short_decks:
		for c: Array in d._cheeks:
			var top: PackedVector3Array = c[0]
			var mid := Vector2(top[top.size() / 2].x, top[top.size() / 2].z)
			if (city["barriers"] as Array).any(func(b: Dictionary) -> bool: return String(b["kind"]) in ["retaining_wall", "city_wall"] and range((b["pts"] as Array).size() - 1).any(func(i: int) -> bool: return Geometry2D.get_closest_point_to_segment(mid, Vector2(b["pts"][i][0], b["pts"][i][1]), Vector2(b["pts"][i + 1][0], b["pts"][i + 1][1])).distance_to(mid) < 1.5)):
				continue                       # die Mauer steht schon in den Kartendaten
			var up := Vector3(0, 0.05, 0)
			for i in top.size() - 1:
				var cell := _cell(top[i].x, top[i].z)
				var b := _bucket(cell, "stone")
				var na := Vector3(c[1][i].x, 0, c[1][i].y)
				var nb := Vector3(c[1][i + 1].x, 0, c[1][i + 1].y)
				var a0 := top[i] + up
				var b0 := top[i + 1] + up
				var a1 := a0 + na * 0.4
				var b1 := b0 + nb * 0.4
				var af := Vector3(a1.x, c[2][i], a1.z)
				var bf := Vector3(b1.x, c[2][i + 1], b1.z)
				_quad(b, af, bf, b1, a1, (na + nb).normalized(), a1.y - af.y, b1.y - bf.y, 0.0)
				_quad(b, a0, b0, b1, a1, Vector3.UP)
				_faces[cell].append_array(PackedVector3Array([af, bf, b1, af, b1, a1, a0, b0, b1, a0, b1, a1]))
				_quad(b, a0 - up * 3.0, b0 - up * 3.0, b0, a0, -(na + nb).normalized(), 0.15, 0.15, 0.0)
				if i == 0 or i == top.size() - 2:
					var e := i == 0
					var t := (b0 - a0).normalized() * (-1.0 if e else 1.0)
					var p0 := a0 if e else b0
					var p1 := a1 if e else b1
					var f := af if e else bf
					_quad(b, Vector3(p0.x, f.y, p0.z), f, p1, p0, Vector3(t.x, 0, t.z).normalized(), p0.y - f.y, p0.y - f.y, 0.0)


static func _clean(pts: Array) -> Array:
	## Punkte unter 20 cm Abstand zusammenfassen: Für so kurze Stücke entsteht keine Mauer, dort bliebe eine Lücke
	var out: Array = []
	for q: Array in pts:
		if out.is_empty() or Vector2(q[0], q[1]).distance_to(Vector2(out[-1][0], out[-1][1])) >= 0.2:
			out.append(q)
	if out.size() > 1 and out[-1] != pts[-1]:
		out[-1] = pts[-1]                                        # Anfang und Ende bleiben, wo sie sind
	return out


static func _corners(pts: Array, th: float) -> PackedVector2Array:
	## Versatz der linken Mauerflucht je Eckpunkt in Metern (rechts gegengleich), th = halbe Dicke. Beide Stücke an einer Ecke benutzen
	## denselben Punkt: Rechtwinklig abgeschnittene Stücke ließen an jedem Knick außen einen Keil offen, an gebogenen Terrassenmauern
	## (3,2 m dick, Punkte alle 1 m) stand deshalb alle paar Meter ein dunkler Schlitz von oben bis unten
	var out := PackedVector2Array()
	var ring := pts.size() > 3 and Vector2(pts[0][0], pts[0][1]).distance_to(Vector2(pts[-1][0], pts[-1][1])) < 0.05
	for i in pts.size():
		var p := Vector2(pts[i][0], pts[i][1])
		var d0 := Vector2.ZERO
		var d1 := Vector2.ZERO
		for k in range(1, pts.size()):
			if i - k < 0 and not ring:
				break
			var q: Array = pts[posmod(i - k, pts.size())]
			d0 = p - Vector2(q[0], q[1])
			if d0.length() >= 0.2:
				break
		for k in range(1, pts.size()):
			if i + k >= pts.size() and not ring:
				break
			var q: Array = pts[(i + k) % pts.size()]
			d1 = Vector2(q[0], q[1]) - p
			if d1.length() >= 0.2:
				break
		if d0.length() < 0.2:
			d0 = d1
		if d1.length() < 0.2:
			d1 = d0
		var n0 := Vector2(-d0.y, d0.x).normalized()
		var n1 := Vector2(-d1.y, d1.x).normalized()
		var m := (n0 + n1).normalized()
		if m == Vector2.ZERO:                                      # Kehre auf der Stelle: die Mauer endet dort stumpf
			m = d0.normalized()
		var c := m.dot(n0)
		# Volle Gehrung nur, wenn die Stücke daneben lang genug sind. Sonst stünde an einem kurzen Stück ein Dorn heraus
		var room := maxf(1.0, minf(d0.length(), d1.length()) / maxf(th, 0.01) - 1.0)
		out.append(m * th * minf(1.0 / c if c > 0.35 else 1.0, room))
	return out


func _wall_profile(pts: Array) -> Dictionary:
	## Geländeschnitt entlang einer Stützmauer: alle 3 m höchster und tiefster Punkt bis 7 m beidseits, geglättet.
	## Leer, wenn die Mauer nirgends mehr als 1,2 m Höhenunterschied hält (dann gilt die einfache Regel).
	var rp: Array = []
	var nr: Array = []
	for i in pts.size() - 1:
		var a := Vector2(pts[i][0], pts[i][1])
		var b := Vector2(pts[i + 1][0], pts[i + 1][1])
		var L := a.distance_to(b)
		if L < 0.2:
			continue
		var t := (b - a) / L
		var n := maxi(1, int(ceil(L / 3.0)))
		for k in n:
			rp.append(a.lerp(b, float(k) / float(n)))
			nr.append(Vector2(-t.y, t.x))
		if i == pts.size() - 2:
			rp.append(b)
			nr.append(Vector2(-t.y, t.x))
	if rp.size() < 2:
		return {}
	var hi: Array = []
	var lo: Array = []
	var big := 0.0
	for i in rp.size():
		var p: Vector2 = rp[i]
		var n2: Vector2 = nr[i]
		var mx := -INF
		var mn := INF
		for d: float in [1.5, 3.0, 5.0, 7.0]:
			for sgn: float in [1.0, -1.0]:
				var y := terrain.height_at(p.x + n2.x * d * sgn, p.y + n2.y * d * sgn)
				mx = maxf(mx, y)
				mn = minf(mn, y)
		hi.append(mx)
		lo.append(mn)
		big = maxf(big, mx - mn)
	if big < 1.2:
		return {}
	var top: Array = []
	var bot: Array = []
	var m := rp.size()
	for i in m:
		var mx2 := -INF
		var mn2 := INF
		for k in range(maxi(i - 2, 0), mini(i + 3, m)):
			mx2 = maxf(mx2, float(hi[k]))
		for k in range(maxi(i - 3, 0), mini(i + 4, m)):
			mn2 = minf(mn2, float(lo[k]))
		top.append(mx2)
		bot.append(mn2)
	var top2: Array = []
	for i in m:
		var acc := 0.0
		var cnt := 0
		for k in range(maxi(i - 2, 0), mini(i + 3, m)):
			acc += float(top[k])
			cnt += 1
		top2.append(maxf(acc / float(cnt), float(hi[i])))
	var out_pts: Array = []
	for q: Vector2 in rp:
		out_pts.append([q.x, q.y])
	return {"pts": out_pts, "top": top2, "bot": bot, "big": big}


func _steps(st: Dictionary) -> void:
	var pts: Array = st["pts"]
	var w: float = clampf(st["width"], 1.2, 8.0)
	var first := Vector2(pts[0][0], pts[0][1])
	var last := Vector2(pts[pts.size() - 1][0], pts[pts.size() - 1][1])
	var y0 := terrain.height_at(first.x, first.y)
	var y1 := terrain.height_at(last.x, last.y)
	var dy := y1 - y0
	if absf(dy) < 0.35:
		return
	var n := clampi(int(round(absf(dy) / 0.17)), 2, 90)
	# Gesamtlänge und Parametrisierung entlang der Polylinie
	var lens: Array[float] = [0.0]
	for i in pts.size() - 1:
		lens.append(lens[i] + Vector2(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]).length())
	var total := lens[lens.size() - 1]
	if total < 1.2:
		return
	var cell := _cell(first.x, first.y)
	var bk := _bucket(cell, "stone")
	# Stufenkanten: Mitte und Versatz nach links. Benachbarte Stufen teilen sich die Kante, im Knick drehen sie sich wie gewendelte
	# Stufen über eine Treppenbreite. Vorher stand jede Stufe rechtwinklig auf ihrem Stück, außen klaffte im Knick ein Spalt bis zum Boden
	var hw := w * 0.5
	var mid := PackedVector2Array()
	var side_l := PackedVector2Array()
	for s in n + 1:
		var at := float(s) / n * total
		var d := (_along(pts, lens, minf(at + hw, total)) - _along(pts, lens, maxf(at - hw, 0.0))).normalized()
		if d == Vector2.ZERO:
			d = (last - first).normalized()
		mid.append(_along(pts, lens, at))
		side_l.append(Vector2(-d.y, d.x) * hw)
	for s in n:
		var p0 := mid[s]
		var p1 := mid[s + 1]
		var tang := Vector2(side_l[s].y, -side_l[s].x) / hw
		var top_y := y0 + dy * float(s + 1) / n
		var prev_y := y0 + dy * float(s) / n
		var a_l := Vector3(p0.x + side_l[s].x, top_y, p0.y + side_l[s].y)
		var a_r := Vector3(p0.x - side_l[s].x, top_y, p0.y - side_l[s].y)
		var b_l := Vector3(p1.x + side_l[s + 1].x, top_y, p1.y + side_l[s + 1].y)
		var b_r := Vector3(p1.x - side_l[s + 1].x, top_y, p1.y - side_l[s + 1].y)
		# Trittfläche
		_quad(bk, a_l, b_l, b_r, a_r, Vector3.UP)
		# Setzstufe (Stirn zur tiefer liegenden Seite)
		var low_dir := -Vector3(tang.x, 0, tang.y) * signf(dy)
		var ra_l := Vector3(a_l.x, minf(prev_y, top_y) - 0.1, a_l.z)
		var ra_r := Vector3(a_r.x, minf(prev_y, top_y) - 0.1, a_r.z)
		_quad(bk, ra_l, ra_r, a_r, a_l, low_dir)
	# Wangen (seitliche Mauern), damit die Treppe nicht schwebt
	for s in n:
		var p0 := mid[s]
		var p1 := mid[s + 1]
		var top_y := y0 + dy * float(s + 1) / n
		var g0 := terrain.height_at(p0.x, p0.y) - 0.3
		var g1 := terrain.height_at(p1.x, p1.y) - 0.3
		for side: float in [1.0, -1.0]:
			var o0 := Vector3(p0.x + side_l[s].x * side, 0, p0.y + side_l[s].y * side)
			var o1 := Vector3(p1.x + side_l[s + 1].x * side, 0, p1.y + side_l[s + 1].y * side)
			var nn := Vector3(side_l[s].x + side_l[s + 1].x, 0, side_l[s].y + side_l[s + 1].y).normalized() * side
			_quad(bk, o0 + Vector3(0, minf(g0, top_y), 0), o1 + Vector3(0, minf(g1, top_y), 0), o1 + Vector3(0, top_y, 0), o0 + Vector3(0, top_y, 0), nn)


func _along(pts: Array, lens: Array, t: float) -> Vector2:
	for i in pts.size() - 1:
		if t <= lens[i + 1] or i == pts.size() - 2:
			var seg: float = lens[i + 1] - lens[i]
			var f := 0.0 if seg < 0.0001 else clampf((t - lens[i]) / seg, 0.0, 1.0)
			return Vector2(pts[i][0], pts[i][1]).lerp(Vector2(pts[i + 1][0], pts[i + 1][1]), f)
	return Vector2(pts[0][0], pts[0][1])


func _flush(mats: Dictionary) -> void:
	for cell in _solid:
		var buckets: Dictionary = _solid[cell]
		var mesh := ArrayMesh.new()
		for key in buckets:
			var b: Dictionary = buckets[key]
			if b["v"].is_empty():
				continue
			var arr := []
			arr.resize(Mesh.ARRAY_MAX)
			arr[Mesh.ARRAY_VERTEX] = b["v"]
			arr[Mesh.ARRAY_NORMAL] = b["n"]
			arr[Mesh.ARRAY_TEX_UV] = b["uv"]
			if not (b["uv2"] as PackedVector2Array).is_empty():
				arr[Mesh.ARRAY_TEX_UV2] = b["uv2"]
			arr[Mesh.ARRAY_INDEX] = b["i"]
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
			Ladetakt.netz(arr)
			mesh.surface_set_material(mesh.get_surface_count() - 1, mat_fence if key == "fence" else _wildzaun() if key == "draht" else mats[key])
		if mesh.get_surface_count() == 0:
			continue
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		mi.visibility_range_end = 700.0
		add_child(mi)
		var faces: PackedVector3Array = _faces[cell]
		if faces.size() > 0:
			var body := StaticBody3D.new()
			body.collision_layer = 1
			var cs := CollisionShape3D.new()
			var sh := ConcavePolygonShape3D.new()
			sh.backface_collision = true
			sh.set_faces(faces)
			cs.shape = sh
			body.add_child(cs)
			mi.add_child(body)
