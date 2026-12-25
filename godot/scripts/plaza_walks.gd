class_name PlazaWalks
extends RefCounted
## Menschen auf Plätzen und in Fußgängerzonen. Die Kartendaten enthalten weder Fußwege noch Plätze, errechnete Gehwege gibt es nur
## neben Straßen. Neumarkt, Altmarkt und Prager Straße blieben deshalb leer. Wo gepflastert ist, steht aber im Bodenbild: Daraus
## entsteht hier ein Netz gerader Wege kreuz und quer über die Fläche mit Anschluss an die Gehwege ringsum, dazu Stellen zum
## Stehenbleiben. Läuft im Ladefaden der Kachel und rechnet nur mit deren Daten.

const FIELD := 8.0             # Suchraster: ein Feld zählt, wenn es ganz gepflastert ist. Schmale Wege und Hofränder fallen heraus
const GAP := 14.0              # Abstand der Knoten
const REACH := 42.0            # längstes Wegstück zwischen zwei Knoten
const LEAST := 13.0            # kürzestes (Peds._add_path verwirft alles unter 12 m)
const LINKS := 5               # höchstens so viele Wege je Knoten
const SPREAD := 0.82           # Kosinus des kleinsten Winkels zwischen zwei Wegen eines Knotens (35 Grad)
const SPUR := 28.0             # so weit darf der nächste Gehweg entfernt sein
const FAR := 75.0              # große Flächen ohne solchen Anschluss (Prager Straße, Wiener Platz) suchen bis hierher
const SPUR_GAP := 24.0         # Abstand der Anschlüsse an die Gehwege
const SMALL := 6               # Flächen mit weniger Knoten bleiben leer
const WIDE := 12               # ab so vielen Knoten ist eine Fläche kein Hof mehr
const STEP := 2.0
const RISE := 0.3              # größter Höhenunterschied auf STEP: Treppen und Mauerkanten sind keine Wege
const SIDE := 1.3              # so viel Platz braucht ein Paar neben der Weglinie zur Hauswand
const CELL := 16.0             # Raster für Hindernisse und Mauern

var img: Image
var ter: Terrain
var block: Dictionary
var px := 1.0
var org := Vector2.ZERO
var things := {}               # Zelle -> Array[Vector3(x, z, Radius)]: Denkmäler, Brunnenbecken, Ausstattung
var bars := {}                 # Zelle -> Mauern und Zäune als Punktpaare
var rng := RandomNumberGenerator.new()


## Ergebnis: {paths: [[Anfang, Ende, endet am Gehweg]], spots: [[Punkt, Blickrichtung]]}, leer ohne Plätze
static func make(city: Dictionary, terrain: Terrain, blocked: Dictionary, walks: Array) -> Dictionary:
	if terrain == null or terrain._s0 == null:
		return {}
	var w := PlazaWalks.new()
	w.img = terrain._s0
	w.ter = terrain
	w.block = blocked
	w.px = float(w.img.get_width()) / terrain.world_size
	w.org = terrain.center - Vector2.ONE * terrain.world_size * 0.5
	w.rng.seed = hash(terrain.center)
	return w._build(city, walks)


func _build(city: Dictionary, walks: Array) -> Dictionary:
	var fields := _fields()
	if fields.size() < SMALL:
		return {}
	_collect(city)
	var knots := PackedVector2Array()
	var grid := {}                             # Zelle der Größe GAP -> Nummern der Knoten
	for q in fields:
		q += Vector2(rng.randf_range(-2.5, 2.5), rng.randf_range(-2.5, 2.5))
		if _close(grid, knots, q) or not _free(q):
			continue
		_file(grid, GAP, q, knots.size())
		knots.append(q)
	var dirs: Array[PackedVector2Array] = []
	var group := []                            # zusammenhängende Flächen: Knoten -> Vertreter
	for i in knots.size():
		dirs.append(PackedVector2Array())
		group.append(i)
	var edges := []
	for i in knots.size():
		_link(i, knots, grid, dirs, group, edges)
	var spurs := _spurs(knots, walks)
	# Nur Flächen, die groß genug und zu Fuß erreichbar sind. Sonst liefen Leute in abgeschlossenen Höfen im Kreis
	var size := {}
	var open := {}
	for i in knots.size():
		var g := _root(group, i)
		size[g] = int(size.get(g, 0)) + 1
	for s: Array in spurs:
		open[_root(group, s[2])] = true
	var shut := PackedByteArray()                  # 1 = gehört zu einer großen Fläche ohne Anschluss
	for i in knots.size():
		var g := _root(group, i)
		shut.append(int(size[g] >= WIDE and not open.has(g)))
	if shut.has(1):
		for s: Array in _spurs(knots, walks, FAR, shut):
			spurs.append(s)
			open[_root(group, s[2])] = true
		for i in knots.size():
			if shut[i] == 1:
				open[_root(group, i)] = true            # Prager Straße: Ringsum stehen Häuser, spazieren gehen kann man dort trotzdem
	var paths := []
	var used := PackedVector2Array()
	for e: Vector2i in edges:
		var g := _root(group, e.x)
		if size[g] >= SMALL and open.has(g):
			paths.append([knots[e.x], knots[e.y], false])
	for s: Array in spurs:
		if size[_root(group, s[2])] >= SMALL:
			paths.append([s[0], s[1], true])
	for i in knots.size():
		var g := _root(group, i)
		if size[g] >= SMALL and open.has(g):
			used.append(knots[i])
	return {"paths": paths, "spots": _spots(city, used)}


## Mitten der ganz gepflasterten Felder in zufälliger, aber je Kachel fester Reihenfolge
func _fields() -> PackedVector2Array:
	var out := PackedVector2Array()
	var n := int(ter.world_size / FIELD)
	for cz in n:
		for cx in n:
			var a := org + Vector2(cx, cz) * FIELD
			if not paved(a + Vector2.ONE * 4.0):          # die meisten Felder scheiden schon hier aus
				continue
			var ok := true
			for k in 16:
				if not paved(a + Vector2(1.0 + 2.0 * float(k & 3), 1.0 + 2.0 * float(k >> 2))):
					ok = false
					break
			if ok:
				out.append(a + Vector2.ONE * 4.0)
	for i in range(out.size() - 1, 0, -1):
		var j := rng.randi_range(0, i)
		var t := out[i]
		out[i] = out[j]
		out[j] = t
	return out


func _at(q: Vector2) -> Color:
	var m := img.get_width() - 1
	return img.get_pixel(clampi(int((q.x - org.x) * px), 0, m), clampi(int((q.y - org.y) * px), 0, m))


## Pflaster, aber weder Fahrbahn noch Gehweg noch Gleis (im Bodenbild tragen Gehwege Grün und Blau)
func paved(q: Vector2) -> bool:
	var c := _at(q)
	return c.b > 0.7 and c.r < 0.3 and c.g < 0.3 and c.a < 0.3


func _file(grid: Dictionary, cell: float, q: Vector2, what: Variant) -> void:
	var key := Vector2i((q / cell).floor())
	if grid.has(key):
		(grid[key] as Array).append(what)
	else:
		grid[key] = [what]


func _close(grid: Dictionary, knots: PackedVector2Array, q: Vector2) -> bool:
	var c := Vector2i((q / GAP).floor())
	for x in range(c.x - 1, c.x + 2):
		for z in range(c.y - 1, c.y + 2):
			for i: int in grid.get(Vector2i(x, z), []):
				if knots[i].distance_squared_to(q) < GAP * GAP:
					return true
	return false


## Radius um Ausstattung, durch die kein Weg führt. Kleinteile wie Poller und Papierkörbe umgeht jeder selbst (Peds._avoid)
const AROUND := {"construction_fence": 1.8, "billboard": 1.8, "litfass": 1.4, "cafe_set": 1.6, "cafe_parasol": 1.8, "bench": 1.2, "bike_rack": 1.4,
	"glass_containers": 1.8, "paper_container": 1.8, "street_cabinet": 0.9, "bus_stop": 2.0}


## Was im Weg steht: Denkmäler und Brunnen sind Modelle, Becken liegen als Wasserfläche vor. Was erst andere Skripte aufstellen
## (Marktstände, Sockel), steht in keiner Liste. Das findet der Strahl in Peds._open, sobald jemand den Weg betreten will.
func _collect(city: Dictionary) -> void:
	var life: Dictionary = city.get("life", {})
	for m: Array in life.get("monuments", []):
		_thing(Vector2(m[1], m[2]), 4.0)
	for f: Array in life.get("furniture", []):
		if AROUND.has(f[0]):
			_thing(Vector2(f[1], f[2]), AROUND[f[0]])
	for t: Array in city.get("trees", []):
		_thing(Vector2(t[0], t[1]), 0.9)
	for t: Array in city.get("lamps", []):
		_thing(Vector2(t[0], t[1]), 0.7)
	for st: Dictionary in city.get("steps", []):
		var run: Array = st["pts"]
		var wide := float(st.get("width", 2.0)) * 0.5
		for i in run.size() - 1:
			var a := Vector2(run[i][0], run[i][1])
			var b := Vector2(run[i + 1][0], run[i + 1][1])
			var side := (b - a).normalized().orthogonal() * wide
			for k in 3:                                # Treppe: quer hinein geht es nicht, und längs ist sie zu steil
				var q := a.lerp(b, float(k) * 0.5)
				_bar(q - side, q + side)
			_bar(a - side, b - side)
			_bar(a + side, b + side)
	for w: Dictionary in city.get("water", []):
		var box := Rect2()
		var first := true
		for p: Array in w["rings"][0]:
			box = Rect2(p[0], p[1], 0.0, 0.0) if first else box.expand(Vector2(p[0], p[1]))
			first = false
		if box.size.x < 60.0 and box.size.y < 60.0:
			_thing(box.get_center(), box.size.length() * 0.5 + 0.8)
	for b: Dictionary in city.get("barriers", []):
		var pts: Array = b["pts"]
		for i in pts.size() - 1:
			_bar(Vector2(pts[i][0], pts[i][1]), Vector2(pts[i + 1][0], pts[i + 1][1]))


func _thing(q: Vector2, r: float) -> void:
	var out := r + STEP                        # _blocked() sieht nur in der Zelle am Ende eines Stücks von STEP nach
	var a := Vector2i(((q - Vector2.ONE * out) / CELL).floor())
	var b := Vector2i(((q + Vector2.ONE * out) / CELL).floor())
	for x in range(a.x, b.x + 1):
		for z in range(a.y, b.y + 1):
			_file(things, CELL, (Vector2(x, z) + Vector2.ONE * 0.5) * CELL, Vector3(q.x, q.y, r))


func _bar(a: Vector2, b: Vector2) -> void:
	var seen := {}
	var n := maxi(ceili(a.distance_to(b) / 4.0), 1)
	for k in n + 1:
		var c := Vector2i((a.lerp(b, float(k) / float(n)) / CELL).floor())
		for x in range(c.x - 1, c.x + 2):
			for z in range(c.y - 1, c.y + 2):
				var key := Vector2i(x, z)
				if not seen.has(key):
					seen[key] = true
					if not bars.has(key):
						bars[key] = PackedVector2Array()
					bars[key].append(a)
					bars[key].append(b)


func _free(q: Vector2) -> bool:
	return not _blocked(q, q) and not Peds._in_house(block, q)


## Liegt auf dem kurzen Stück a-b ein Hindernis?
func _blocked(a: Vector2, b: Vector2) -> bool:
	for t: Vector3 in things.get(Vector2i((b / CELL).floor()), []):
		var c := Vector2(t.x, t.y)
		if Geometry2D.get_closest_point_to_segment(c, a, b).distance_squared_to(c) < t.z * t.z:
			return true
	return false


## Kann man von a nach b geradeaus gehen? border: darf über den Gehweg führen (Anschluss an die Straße)
func clear(a: Vector2, b: Vector2, border := false) -> bool:
	var n := maxi(ceili(a.distance_to(b) / STEP), 1)
	var side := (b - a).normalized().orthogonal() * SIDE
	var h0 := ter.ground_at(a.x, a.y)
	var last := a
	for k in range(1, n + 1):
		var q := a.lerp(b, float(k) / float(n))
		if border:
			var c := _at(q)
			if c.r > 0.3 or c.a > 0.3 or maxf(c.g, c.b) < 0.5:
				return false
		elif not paved(q) or Peds._touch(block, q, -2) != 0:
			return false
		var h := ter.ground_at(q.x, q.y)
		if absf(h - h0) > RISE:
			return false
		h0 = h
		if _blocked(last, q) or Peds._in_house(block, q) or Peds._in_house(block, q + side) or Peds._in_house(block, q - side):
			return false
		var near: PackedVector2Array = bars.get(Vector2i((q / CELL).floor()), PackedVector2Array())
		for i in range(0, near.size(), 2):
			if Geometry2D.segment_intersects_segment(last, q, near[i], near[i + 1]) != null:
				return false
		last = q
	return true


## Wege eines Knotens: weite zuerst, damit man den Platz quert und nicht von Punkt zu Punkt trippelt. In jede Richtung nur einer
func _link(i: int, knots: PackedVector2Array, grid: Dictionary, dirs: Array[PackedVector2Array], group: Array, edges: Array) -> void:
	var a := knots[i]
	var near := []
	var c := Vector2i((a / GAP).floor())
	var r := ceili(REACH / GAP)
	for x in range(c.x - r, c.x + r + 1):
		for z in range(c.y - r, c.y + r + 1):
			for j: int in grid.get(Vector2i(x, z), []):
				var d := knots[j].distance_to(a)
				if j > i and d > LEAST and d < REACH:
					near.append([d + rng.randf_range(0.0, 18.0), j])
	near.sort_custom(func(p: Array, q: Array) -> bool: return p[0] > q[0])
	# Zuletzt die kürzeste Verbindung: Sie hält auch schmale Gassen und verwinkelte Flächen zusammen
	if near.size() > 1:
		near.insert(mini(2, near.size() - 1), near.pop_back())
	for e: Array in near:
		var j: int = e[1]
		if dirs[i].size() >= LINKS:
			return
		var u := (knots[j] - a).normalized()
		if dirs[j].size() >= LINKS or not _spread(dirs[i], u) or not _spread(dirs[j], -u) or not clear(a, knots[j]):
			continue
		dirs[i].append(u)
		dirs[j].append(-u)
		group[_root(group, i)] = _root(group, j)
		edges.append(Vector2i(i, j))


static func _spread(have: PackedVector2Array, u: Vector2) -> bool:
	for v in have:
		if v.dot(u) > SPREAD:
			return false
	return true


static func _root(group: Array, i: int) -> int:
	while group[i] != i:
		i = group[i]
	return i


## Anschlüsse an die errechneten Gehwege: [Knoten, Punkt auf dem Gehweg, Nummer des Knotens]
func _spurs(knots: PackedVector2Array, walks: Array, reach := SPUR, only := PackedByteArray()) -> Array:
	var near := {}                             # Zelle der Größe reach um die Knoten herum
	for i in knots.size():
		if not only.is_empty() and only[i] == 0:
			continue
		var c := Vector2i((knots[i] / reach).floor())
		for x in range(c.x - 1, c.x + 2):
			for z in range(c.y - 1, c.y + 2):
				near[Vector2i(x, z)] = []
	for both in walks:
		if both == null:
			continue
		for parts: Array in both:
			for part: Array in parts:
				var pts: Array = part[0]
				for i in pts.size() - 1:
					var a: Vector2 = pts[i]
					var b: Vector2 = pts[i + 1]
					var n := maxi(ceili(a.distance_to(b) / 4.0), 1)
					for k in n:
						var q := a.lerp(b, float(k) / float(n))
						var key := Vector2i((q / reach).floor())
						if near.has(key):
							(near[key] as Array).append(q)
	var out := []
	var taken := {}
	for i in knots.size():
		if not only.is_empty() and only[i] == 0:
			continue
		var a := knots[i]
		var c := Vector2i((a / reach).floor())
		var cand := []
		for x in range(c.x - 1, c.x + 2):
			for z in range(c.y - 1, c.y + 2):
				for q: Vector2 in near.get(Vector2i(x, z), []):
					var d := a.distance_to(q)
					if d > LEAST and d < reach:
						cand.append([d, q])
		cand.sort_custom(func(p: Array, q: Array) -> bool: return p[0] < q[0])
		var tries := 0
		for e: Array in cand:
			var q: Vector2 = e[1]
			var key := Vector2i((q / SPUR_GAP).floor())
			if taken.has(key):
				continue
			tries += 1
			if tries > 6:
				break
			if clear(a, q, true):
				taken[key] = true
				out.append([a, q, i])
				break
	return out


## Was man sich ansieht: die Wahrzeichen und die Kirchen der Stadtteile
func _sights(city: Dictionary) -> PackedVector2Array:
	var out := PackedVector2Array()
	for e: Dictionary in Landmarks.LIST:
		if int(e.get("modell", 0)) == 2:
			out.append(Vector2(e["x"], e["z"]))
	var known := {}
	for b: Dictionary in city.get("buildings", []):
		var name := String(b.get("name", ""))
		if String(b.get("kind", "")) == "church" and name != "" and not known.has(name):
			known[name] = true
			out.append(Vector2(b["pos"][0], b["pos"][1]))
	return out


## Wo Leute stehen: vor Denkmälern und Brunnen mit Blick darauf, sonst auf der Fläche verteilt mit Blick auf das nächste
## Wahrzeichen. In langgezogenen Einkaufsstraßen bleiben weniger stehen als auf einem weiten Platz.
func _spots(city: Dictionary, knots: PackedVector2Array) -> Array:
	var out := []
	var grid := {}
	for q in knots:
		_file(grid, 60.0, q, q)
	for m: Array in (city.get("life", {}) as Dictionary).get("monuments", []):
		var c := Vector2(m[1], m[2])
		if not grid.has(Vector2i((c / 60.0).floor())):
			continue
		var turn := rng.randf() * TAU
		for k in 4:
			var d := Vector2.from_angle(turn + float(k) * TAU / 4.0 + rng.randf_range(-0.5, 0.5))
			var q := c + d * rng.randf_range(5.0, 8.5)
			if paved(q) and _free(q):
				out.append([q, atan2(d.x, d.y)])
	var sights := _sights(city)
	for a in knots:
		var wide := 0
		var c := Vector2i((a / 60.0).floor())
		for x in range(c.x - 1, c.x + 2):
			for z in range(c.y - 1, c.y + 2):
				for q: Vector2 in grid.get(Vector2i(x, z), []):
					wide += int(q.distance_squared_to(a) < 2500.0)
		var part := clampf(float(wide) / 20.0, 0.15, 1.0) * 0.6
		for k in 2:
			var q := a + Vector2.from_angle(rng.randf() * TAU) * rng.randf_range(3.0, 7.0)
			if rng.randf() > part or not paved(q) or not _free(q) or Peds._touch(block, q, -2) != 0:
				continue
			var yaw := rng.randf() * TAU
			var best := 170.0
			if rng.randf() < 0.75:
				for s in sights:
					var d := q.distance_to(s)
					if d < best and d > 25.0:
						best = d
						yaw = atan2(q.x - s.x, q.y - s.y) + rng.randf_range(-0.2, 0.2)
			out.append([q, yaw])
	return out
