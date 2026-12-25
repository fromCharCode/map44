class_name StreamLevel
extends RefCounted
## Wasserspiegel und Strömung schmaler Flüsse und Bäche (Weißeritz und andere). Die Kartendaten geben ihnen je Stück
## einen einzigen waagerechten Pegel, das Bett fällt aber um 0,5 bis 1 %: Das Wasser schwebte bis zu 4 m über der Sohle.
## Hier folgt der Spiegel der Sohle aus dem Geländeraster, flussab nur fallend. Wehre bleiben als Stufe stehen.
## Aufgerufen aus walls.gd, also nach Terrain.set_roads(): Die Senkungsflächen unter Brücken gehören dann schon zur Sohle.

const CS := 2.0              # Raster im Gewässer in m
const BIN := 4.0             # Länge eines Abschnitts entlang des Laufs
## Das Höhenraster zeigt im Bett schon die Wasseroberfläche vom Tag der Befliegung, Kiesbänke liegen nur 4 bis 8 cm
## darüber. Ein Zuschlag deckt sie zu, im Luftbild sind sie frei und der Kartenumriss trifft die Rinne. Deshalb liegt der
## Spiegel knapp darunter. Tiefe bekommt das Wasser trotzdem: Der Geländeshader zeichnet den Boden im Umriss um DIG tiefer.
const OVER := -0.02
const THIN := 0.06           # erst ab dieser Tiefe breitet sich das Wasser über den Umriss hinaus aus
const DIG := 2.4             # wie wmask in shaders/terrain.gdshader
const ELBE_NEAR := 250.0     # so weit von der Fahrwassermitte gilt ein Bach auf Elbhöhe als Mündung
const STEP := 0.35           # ab diesem Unterschied je Abschnitt gilt eine Stufe als Wehr
## Wege, die in Wirklichkeit im Wasser enden (Rampe, Furt). Nur sie dürfen einen nassen Fuß haben, je Eintrag mit Grund.
const FORDS := [
	1091412475,              # Dienstweg an der unteren Weißeritz bei (-1976, -185): Rampe bis auf die Flusssohle
]
const DECK := 2.0            # so weit reicht die Bodenmaske einer Brücke über deren Platte hinaus (Kappen, Unschärfe)
const SHEET := 0.35          # Dicke der Wasserschicht, die auf Wehren und Schwellen dem Boden folgt
const BLEND := 40.0          # Länge, auf der ein Stück an die Höhe des Nachbarstücks angeglichen wird
const SPREAD := 11           # so viele Rasterzellen darf das Wasser den Umriss der Karte überschreiten (22 m)
## Stellen mit belegtem Wasserstand: Reihen von Stützpunkten [x, z, Höhe], dazwischen geradlinig. NAN = berechneter
## Spiegel. An den Enden läuft der Unterschied zum berechneten Verlauf auf BLEND Metern aus. Weitere Reihen in
## city["ufer"]["pegel"].
const MARKS := [
	# Weißeritz an der Bismarckbrücke. Seit dem Umbau liegt vor und unter der Brücke eine 7,4 m breite Rinne zwischen gepflasterten
	# Bermen (Luftbild Frühjahr 2024, DOM1 vom 30.11.2024). Der Spiegel steht rund 10 cm über der Sohle der Rinne, die Bermen sind trocken.
	# Früher standen hier 4,40 bis 4,56 m nach einem Foto von 2014, also vor dem Umbau: Das ist heute die Oberkante der Bermen.
	[[-1829.3, 808.7, NAN], [-1824.4, 797.8, 4.46], [-1816.2, 779.5, 4.33], [-1809.7, 764.9, 4.08], [-1804.8, 754.0, 3.83],
		[-1797.4, 737.6, 3.72], [-1794.9, 732.1, 3.56], [-1788.8, 718.4, 3.40], [-1784.0, 707.0, NAN]],
	# Bach unter der Autobahnbrücke in 418_5646: Der Umriss fehlt dort auf 25 m, beide Enden breiten sich in die Lücke aus.
	# Der obere Lauf kam 0,5 m höher an als der untere, die Sohle liegt im Höhenraster aber durchgehend bei 17,0 bis 17,4 m.
	[[8716.0, 9944.0, 17.42]],
	[[8736.0, 9912.0, 17.38]],
	# Graben am Teichdamm (Kachel 426_5654): Der Umriss der Karte liegt zum Teil auf der Dammkante, die Rechnung kam
	# dadurch auf 135,9 m. Höhenraster: tiefste Punkte der Rinne 134,3 / 134,3 / 134,9 / 134,8 m, dazu 10 bis 15 cm Wasser.
	[[15042.0, 1872.0, NAN], [15038.0, 1874.0, 134.12], [15022.0, 1886.0, 134.40], [15016.5, 1892.0, 134.45], [15008.0, 1904.0, 135.02], [15006.0, 1910.0, 135.05]],
]
## Zellen der Wasserfläche: leer, Wasser, Saum unter der Böschung, fremder Umriss, Naht dazu, Nachbarlauf, Straße oder Haus, Weg nach der
## Bodenmaske
enum { NONE, WET, EDGE, OTHER, SEAM, TAKEN, DRY, HOLE }
const FREE := WET

var lev := PackedFloat32Array()              # Spiegel je Abschnitt
var length := 0.0
var fall := 0.0
var deep := 0.0                              # Anteil, der auch nach der Rechnung tiefer als 0,8 m ist
var down := 1.0                              # +1: der Lauf fällt mit wachsender Strecke
var _s := PackedFloat32Array()               # Strecke je Rasterzelle, -1 außerhalb
var _x0 := 0
var _z0 := 0
var _w := 0
var _h := 0
var _cells := PackedInt32Array()
var _inner := {}                              # Zellen, deren Mitte wirklich im Umriss liegt (ohne die Zugabe beim Rastern)
var _marks: Array[PackedVector2Array] = []   # Stützpunkte (Strecke, Höhe), nach der Strecke geordnet
var _old := PackedFloat32Array()             # Pegel der Kartendaten je Zelle


static func candidates(waters: Array) -> Dictionary:
	## Nummern der Flächen, die nach ihrer Form ein Bach sein können. Ob der Spiegel wirklich geändert wird,
	## entscheidet sich erst am Gelände (build).
	var out := {}
	var line := Water.center_line()
	var narrow := {}
	for i in waters.size():
		var w: Dictionary = waters[i]
		if (w["tris"] as Array).size() < 3:
			continue
		var peri := 0.0
		var border := false
		for r: Array in w["rings"]:
			for k in r.size():
				var p: Array = r[k]
				var q: Array = r[(k + 1) % r.size()]
				peri += Vector2(p[0], p[1]).distance_to(Vector2(q[0], q[1]))
				border = border or Water._on_border(p[0], q[0], 1000.0) or Water._on_border(p[1], q[1], 200.0)
		var area := _area(w)
		if area < 60.0:
			continue
		var width := 2.0 * area / maxf(peri, 1.0)
		var slim := peri * peri / (4.0 * area)          # Länge zu Breite
		if width > 26.0 or slim < 3.0 or Water.is_elbe(w, line):
			continue
		narrow[i] = true
		if slim > 12.0 or (border and slim > 6.0 and width < 15.0):
			out[i] = true
	if out.is_empty():
		return out
	# kurze Stücke zwischen zwei Bachstücken (unter Brücken) gehören dazu
	var edges := _edges(waters)
	for pass_no in 3:
		for e: String in edges:
			var o: Array = edges[e]
			if o.size() == 2 and narrow.has(o[0][0]) and narrow.has(o[1][0]) and (out.has(o[0][0]) or out.has(o[1][0])):
				out[o[0][0]] = true
				out[o[1][0]] = true
	return out


static func build(parent: Node3D, terrain: Terrain, city: Dictionary) -> void:
	var waters: Array = city.get("water", [])
	var cand := candidates(waters)
	if cand.is_empty():
		return
	var prof := profiles(terrain, waters, cand, (city.get("ufer", {}) as Dictionary).get("pegel", []))
	var node := Water.new()
	node.name = "Streams"
	var flat: Array = []
	var runs := {}
	for i: int in cand:
		if not prof.has(i):
			flat.append(i)
		elif not runs.has(prof[i]):
			runs[prof[i]] = true
	node.build_flat(waters, flat)
	var taken := {}
	var limits := _limits(city, runs.keys())
	for p: StreamLevel in runs:
		var polys: Array = []
		var grids: Array = []
		for i in waters.size():
			if (waters[i]["tris"] as Array).size() >= 3 and prof.get(i) != p:
				(grids if prof.has(i) else polys).append(waters[i])
		var arr := p.surface(terrain, polys, grids, taken, limits)
		if not arr.is_empty():
			node.add_mesh(arr)
	RenderUtil.gi_off(node)                 # wie die übrigen Wasserflächen (tile.gd)
	parent.add_child(node)
	Weir.build(parent, terrain)
	StreamBank.build(parent, terrain, city, runs.keys())


static func profiles(terrain: Terrain, waters: Array, cand: Dictionary, marks: Array = []) -> Dictionary:
	## Fläche -> Lauf. Aneinanderstoßende Stücke bilden einen gemeinsamen Lauf, dadurch gibt es zwischen ihnen keine Stufen.
	var edges := _edges(waters)
	var group := {}
	for i: int in cand:
		group[i] = i
	for pass_no in 6:
		for e: String in edges:
			var o: Array = edges[e]
			if o.size() == 2 and group.has(o[0][0]) and group.has(o[1][0]):
				var g := mini(group[o[0][0]], group[o[1][0]])
				group[o[0][0]] = g
				group[o[1][0]] = g
	var runs := {}
	for i: int in group:
		if not runs.has(group[i]):
			runs[group[i]] = []
		runs[group[i]].append(i)
	var use := {}
	for g: int in runs:
		var p := StreamLevel.new()
		var parts: Array = []
		for i: int in runs[g]:
			parts.append(waters[i])
		var ok := p._measure(parts, terrain) and p._sloped(terrain)
		if parts.size() > 1 and p.deep > 0.03:
			# Arme nebeneinander (Fluss und Mühlgraben) haben verschiedene Sohlen: jeden für sich rechnen
			for i: int in runs[g]:
				var q := StreamLevel.new()
				if q._measure([waters[i]], terrain) and q._sloped(terrain):
					use[i] = q
		elif ok:
			for i: int in runs[g]:
				use[i] = p
	if use.is_empty():
		return use
	for e: String in edges:
		var o: Array = edges[e]
		if o.size() == 2 and use.has(o[0][0]) and use.has(o[1][0]) and use[o[0][0]] != use[o[1][0]]:
			var a: StreamLevel = use[o[0][0]]
			var b: StreamLevel = use[o[1][0]]
			var y := (a.level(o[0][1]) + b.level(o[1][1])) * 0.5
			a._pin(o[0][1], y, 9.0)
			b._pin(o[1][1], y, 9.0)
	# Mündung: Pegel der Elbe übernehmen. Becken und Teiche haben ihren eigenen Stau.
	var line := Water.center_line()
	for e: String in edges:
		var o: Array = edges[e]
		if o.size() != 2 or use.has(o[0][0]) == use.has(o[1][0]):
			continue
		var k := 0 if use.has(o[0][0]) else 1
		if Water.is_elbe(waters[o[1 - k][0]], line):
			var m: Vector2 = o[k][1]
			(use[o[k][0]] as StreamLevel)._pin(m, _elbe(m), 9.0)
	# Kachelgrenze: Beide Seiten lesen dieselbe Stelle des Geländes, dadurch passen sie ohne Kenntnis voneinander
	for i: int in use:
		for r: Array in waters[i]["rings"]:
			for k in r.size():
				var p: Array = r[k]
				var q: Array = r[(k + 1) % r.size()]
				if Water._on_border(p[0], q[0], 1000.0) or Water._on_border(p[1], q[1], 200.0):
					var hs := PackedFloat32Array()
					var a := Vector2(p[0], p[1])
					var b := Vector2(q[0], q[1])
					var n := maxi(3, int(a.distance_to(b)))
					for j in n + 1:
						var c := a.lerp(b, float(j) / n)
						hs.append(terrain.ground_at(c.x, c.y))
					hs.sort()
					var want := hs[int(hs.size() * 0.3)] + OVER
					var c := (a + b) * 0.5
					# Mündung genau auf der Kachelgrenze: Drüben liegt schon die Elbe, deren Pegel gilt
					if absf(_elbe(c) - want) < 0.6 and Water._near_line(c, line).x < ELBE_NEAR:
						want = _elbe(c)
					(use[i] as StreamLevel)._pin(c, want, 0.6)
	for i: int in use:
		(use[i] as StreamLevel)._settle()
	for i: int in use:
		(use[i] as StreamLevel)._set_marks(MARKS + marks)
	return use


static func _elbe(p: Vector2) -> float:
	## gezeichnete Höhe der Elbe
	return Water.ELBE[0] * p.x + Water.ELBE[1] * p.y + Water.ELBE[2] - Water.SINK


static func _area(w: Dictionary) -> float:
	var pts := PackedVector2Array()
	for r: Array in w["rings"]:
		for p: Array in r:
			pts.append(Vector2(p[0], p[1]))
	var t: Array = w["tris"]
	var a := 0.0
	for k in range(0, t.size() - 2, 3):
		a += absf((pts[int(t[k + 1])] - pts[int(t[k])]).cross(pts[int(t[k + 2])] - pts[int(t[k])])) * 0.5
	return a


static func _edges(waters: Array) -> Dictionary:
	## Kante -> [[Fläche, Mittelpunkt], ...]. Zwei Einträge: Schnittkante zwischen Nachbarflächen.
	var out := {}
	for i in waters.size():
		for r: Array in waters[i]["rings"]:
			for k in r.size():
				var p: Array = r[k]
				var q: Array = r[(k + 1) % r.size()]
				if p[0] == q[0] and p[1] == q[1]:
					continue
				var key := Water._ek(p, q)
				if not out.has(key):
					out[key] = []
				out[key].append([i, Vector2(p[0] + q[0], p[1] + q[1]) * 0.5])
	return out


func _measure(parts: Array, terrain: Terrain) -> bool:
	var bb := Rect2()
	var first := true
	for w: Dictionary in parts:
		for r: Array in w["rings"]:
			for p: Array in r:
				var q := Vector2(p[0], p[1])
				bb = Rect2(q, Vector2.ZERO) if first else bb.expand(q)
				first = false
	_x0 = floori(bb.position.x / CS) - 1
	_z0 = floori(bb.position.y / CS) - 1
	_w = floori(bb.end.x / CS) + 2 - _x0
	_h = floori(bb.end.y / CS) + 2 - _z0
	_s.resize(_w * _h)
	_s.fill(-1.0)
	var cells := PackedInt32Array()
	_old.clear()
	for w: Dictionary in parts:
		_raster(w, cells)
	if cells.size() < 12:
		return false
	# Strecke entlang des Laufs: zweimal von einem Ende aus messen, das erste Mal nur, um ein Ende zu finden
	var far := _walk(cells, cells[0])
	far = _walk(cells, far)
	length = _s[far]
	var n := int(length / BIN) + 1
	var bins: Array[PackedFloat32Array] = []
	for k in n:
		bins.append(PackedFloat32Array())
	for id in cells:
		if _s[id] < 1e8:
			bins[int(_s[id] / BIN)].append(terrain.ground_at((id % _w + _x0 + 0.5) * CS, (id / _w + _z0 + 0.5) * CS))
	for k in n:
		bins[k].sort()
	lev = _curve(bins, 0.15)
	# Böschungen im Umriss: liegt der größere Teil trocken, die Sohle etwas höher ansetzen
	var dry := 0
	for k in n:
		for y in bins[k]:
			dry += 1 if y > lev[k] else 0
	if dry * 2 > cells.size():
		lev = _curve(bins, 0.30)
	fall = absf(lev[0] - lev[n - 1])
	_cells = cells
	return true


func _raster(w: Dictionary, cells: PackedInt32Array) -> void:
	for id in _tri_cells(w, 0.0, _x0, _z0, _w, _h):
		_inner[id] = true
	# etwas Zugabe, damit schmale Stellen im Raster nicht abreißen
	for id in _tri_cells(w, 0.15, _x0, _z0, _w, _h):
		if _s[id] < 0.0:
			_s[id] = 1e9
			cells.append(id)
			_old.append(float(w["level"]))


static func _tri_cells(w: Dictionary, more: float, x0: int, z0: int, nx: int, nz: int) -> PackedInt32Array:
	## Rasterzellen im Fenster, deren Mitte in einer Fläche liegt (mehrfach möglich)
	var out := PackedInt32Array()
	var pts := PackedVector2Array()
	for r: Array in w["rings"]:
		for p: Array in r:
			pts.append(Vector2(p[0], p[1]))
	var t: Array = w["tris"]
	for k in range(0, t.size() - 2, 3):
		var a := pts[int(t[k])]
		var e1 := pts[int(t[k + 1])] - a
		var e2 := pts[int(t[k + 2])] - a
		var det := e1.cross(e2)
		if absf(det) < 1e-6:
			continue
		var b := a + e1
		var c := a + e2
		for j in range(maxi(floori(minf(a.y, minf(b.y, c.y)) / CS), z0), mini(floori(maxf(a.y, maxf(b.y, c.y)) / CS) + 1, z0 + nz)):
			for i in range(maxi(floori(minf(a.x, minf(b.x, c.x)) / CS), x0), mini(floori(maxf(a.x, maxf(b.x, c.x)) / CS) + 1, x0 + nx)):
				var d := Vector2((i + 0.5) * CS, (j + 0.5) * CS) - a
				var u := d.cross(e2) / det
				var v := e1.cross(d) / det
				if u >= -more and v >= -more and u + v <= 1.0 + more:
					out.append((j - z0) * nx + i - x0)
	return out


func _walk(cells: PackedInt32Array, start: int) -> int:
	for id in cells:
		_s[id] = 1e9
	_s[start] = 0.0
	var queue := PackedInt32Array([start])
	var head := 0
	var off := [1, -1, _w, -_w, _w + 1, _w - 1, -_w + 1, -_w - 1]
	while head < queue.size():
		var c := queue[head]
		head += 1
		var d := _s[c]
		for k in 8:
			var o: int = c + off[k]
			var nd := d + (CS if k < 4 else CS * 1.4142)
			if _s[o] > nd + 1e-3:                    # außerhalb steht -1
				_s[o] = nd
				queue.append(o)
	var best := start
	for id in cells:
		if _s[id] < 1e8 and _s[id] > _s[best]:
			best = id
	return best


func _curve(bins: Array[PackedFloat32Array], part: float) -> PackedFloat32Array:
	var n := bins.size()
	var bed := PackedFloat32Array()
	for k in n:
		bed.append(bins[k][int(bins[k].size() * part)] if not bins[k].is_empty() else (bed[k - 1] if k > 0 else 0.0))
	# Median über sieben Abschnitte gegen Brückenreste und Löcher im Gelände, Stufen bleiben dabei scharf
	var med := PackedFloat32Array()
	for k in n:
		var q := bed.slice(maxi(k - 3, 0), mini(k + 4, n))
		q.sort()
		med.append(q[q.size() / 2])
	var m := maxi(1, n / 8)
	var a := 0.0
	var b := 0.0
	for k in m:
		a += med[k]
		b += med[n - 1 - k]
	down = 1.0 if a >= b else -1.0
	if down < 0.0:
		med.reverse()
	# flussab nur fallend: steigende Abschnitte zu ihrem Mittel zusammenlegen
	var val := PackedFloat32Array()
	var cnt := PackedInt32Array()
	for y in med:
		val.append(y)
		cnt.append(1)
		while val.size() > 1 and val[val.size() - 2] < val[val.size() - 1]:
			var i := val.size() - 2
			val[i] = (val[i] * cnt[i] + val[i + 1] * cnt[i + 1]) / (cnt[i] + cnt[i + 1])
			cnt[i] += cnt[i + 1]
			val.resize(i + 1)
			cnt.resize(i + 1)
	var f := PackedFloat32Array()
	for i in val.size():
		for k in cnt[i]:
			f.append(val[i])
	var out := PackedFloat32Array()
	for k in n:
		var sum := 0.0
		var wt := 0.0
		for j in range(maxi(k - 4, 0), mini(k + 5, n)):
			if absf(f[j] - f[k]) < STEP:
				sum += f[j] * (5 - absi(j - k))
				wt += 5 - absi(j - k)
		out.append(sum / wt + OVER)
	if down < 0.0:
		out.reverse()
	return out


func _sloped(terrain: Terrain) -> bool:
	## Nur echte Läufe mit Gefälle anfassen. Stehende Gewässer liegen im Gelände schon eben und stimmen.
	if length < 50.0 or not (fall > 1.5 or (fall > 0.5 and fall > length * 0.0025)):
		return false
	var fit := 0
	var low := 0
	for k in _cells.size():
		var id := _cells[k]
		var g := terrain.ground_at((id % _w + _x0 + 0.5) * CS, (id / _w + _z0 + 0.5) * CS)
		fit += 1 if absf(_old[k] - g) < 0.15 else 0
		low += 1 if _s[id] < 1e8 and _at(_s[id]) - g > 0.8 else 0
	var n := _cells.size()
	deep = float(low) / n
	_old.clear()
	# Becken mit einer einzigen Kante: kein Lauf, sondern ein Rand im Gelände
	var jump := 0.0
	for k in lev.size() - 1:
		jump = maxf(jump, absf(lev[k + 1] - lev[k]))
	# Gestautes Wasser steht schon im Gelände auf Kartenhöhe (gemessen 56 bis 65 % der Fläche), Bäche höchstens 22 %.
	# Mit viel Gefälle ist es ein Bach mit Wehr: waagerecht stünde das Wasser am unteren Ende meterhoch über dem Boden.
	# Bleibt es an vielen Stellen tief, ist es ein gestauter Graben: dort stimmt der Pegel der Karte eher
	return fit * 10 < n * (7 if fall > 1.5 else 4) and deep < 0.08 and not (length < 300.0 and jump > fall * 0.6)


func _pin(p: Vector2, want: float, limit: float) -> void:
	var s := _run_at(p)
	var d := want - _at(s)
	if absf(d) > limit:
		return                                     # Loch oder Brücke im Geländerand
	# Ein breites Ende läuft schräg aus, seine Ecke liegt weiter weg als die Mitte der Kante. Hinter dem Festpunkt gilt
	# deshalb die volle Verschiebung, sonst hebt _settle das ganze Ende wieder auf die Höhe der Ecke.
	var lo := s if s < BLEND else 0.0
	var hi := s if length - s < BLEND else length
	for k in lev.size():
		var q := (k + 0.5) * BIN
		var w := 1.0 if q < lo or q > hi else maxf(0.0, 1.0 - absf(q - s) / BLEND)
		lev[k] += d * w


func _settle() -> void:
	## Nach dem Angleichen der Enden wieder nur fallend: von jedem Ende bis zur Mitte, die Enden bleiben stehen
	var n := lev.size()
	var o := func(k: int) -> int: return k if down > 0.0 else n - 1 - k
	for k in range(1, n / 2):
		lev[o.call(k)] = minf(lev[o.call(k)], lev[o.call(k - 1)])
	for k in range(n - 2, n / 2 - 1, -1):
		lev[o.call(k)] = maxf(lev[o.call(k)], lev[o.call(k + 1)])


func _set_marks(rows: Array) -> void:
	if not _marks.is_empty():
		return                                     # gemeinsamer Lauf mehrerer Stücke
	var out: Array[PackedVector2Array] = []
	for row: Array in rows:
		var l := PackedVector2Array()
		for m: Array in row:
			var s := _run_at(Vector2(m[0], m[1]))
			if s < 0.0:
				break                              # liegt nicht an diesem Lauf
			l.append(Vector2(s, _at(s) if is_nan(m[2]) else float(m[2])))
		if l.size() == row.size():
			if l[0].x > l[l.size() - 1].x:
				l.reverse()
			out.append(l)
	_marks = out


func _run_at(p: Vector2) -> float:
	## Strecke an einem Punkt aus den Nachbarzellen, -1 wenn dort kein Lauf ist
	var cx := floori(p.x / CS) - _x0
	var cz := floori(p.y / CS) - _z0
	for rad in [1, 2, 4]:
		var sw := 0.0
		var ss := 0.0
		for j in range(maxi(cz - rad, 0), mini(cz + rad + 1, _h)):
			for i in range(maxi(cx - rad, 0), mini(cx + rad + 1, _w)):
				var v := _s[j * _w + i]
				if v < 0.0 or v > 1e8:
					continue
				var g := 1.0 / (0.5 + Vector2((i + _x0 + 0.5) * CS, (j + _z0 + 0.5) * CS).distance_squared_to(p))
				sw += g
				ss += g * v
		if sw > 0.0:
			return ss / sw
	return -1.0


func _at(s: float) -> float:
	var y := _calc(s)
	for l in _marks:
		var n := l.size() - 1
		if s <= l[0].x:
			y += (l[0].y - _calc(l[0].x)) * maxf(0.0, 1.0 - (l[0].x - s) / BLEND)
		elif s >= l[n].x:
			y += (l[n].y - _calc(l[n].x)) * maxf(0.0, 1.0 - (s - l[n].x) / BLEND)
		else:
			for k in n:
				if s <= l[k + 1].x:
					return lerpf(l[k].y, l[k + 1].y, (s - l[k].x) / maxf(l[k + 1].x - l[k].x, 0.01))
	return y


func _calc(s: float) -> float:
	var t := clampf(s / BIN - 0.5, 0.0, lev.size() - 1.0)
	var i := mini(int(t), maxi(lev.size() - 2, 0))
	return lerpf(lev[i], lev[mini(i + 1, lev.size() - 1)], t - i)


func level(p: Vector2) -> float:
	return _at(_run_at(p))


static func _limits(city: Dictionary, runs: Array) -> Dictionary:
	## Was das Wasser außerhalb des Kartenumrisses nicht betreten darf, nach 32-m-Feldern geordnet. Einträge:
	## [0, Umriss] Gebäude, [1, a, b, Halbbreite, Höhe a, Höhe b] Straße oder Gleis, [2, a, b, Halbbreite] Brücke, [3, a, b, c] Brückenplatte
	var out := {}
	for p: StreamLevel in runs:
		for id in p._cells:
			var g := Vector2i(floori((id % p._w + p._x0) / 16.0), floori((id / p._w + p._z0) / 16.0))
			if not out.has(g):
				for e in 9:
					var o := g + Vector2i(e % 3 - 1, e / 3 - 1)
					if not out.has(o):
						out[o] = []
	var put := func(item: Array, bb: Rect2) -> void:
		for j in range(floori(bb.position.y / 32.0), floori(bb.end.y / 32.0) + 1):
			for i in range(floori(bb.position.x / 32.0), floori(bb.end.x / 32.0) + 1):
				if out.has(Vector2i(i, j)):
					out[Vector2i(i, j)].append(item)
	for b: Dictionary in city.get("buildings", []):
		var ring := PackedVector2Array()
		var bb := Rect2(b["rings"][0][0][0], b["rings"][0][0][1], 0, 0)
		for q: Array in b["rings"][0]:
			ring.append(Vector2(q[0], q[1]))
			bb = bb.expand(ring[ring.size() - 1])
		put.call([0, ring], bb)
	for r: Dictionary in city.get("roads", []) + city.get("rails", []) + city.get("bridges", []):
		var on: bool = r.get("bridge", true) or r.get("id") is float and FORDS.has(int(r["id"]))      # JSON kennt nur Kommazahlen
		var hw := float(r.get("width", 3.2)) * 0.5 + (2.5 if on else 0.5)
		for k in (r["pts"] as Array).size() - 1:
			var a := Vector2(r["pts"][k][0], r["pts"][k][1])
			var b := Vector2(r["pts"][k + 1][0], r["pts"][k + 1][1])
			var y0 := float(r["pts"][k][2]) if (r["pts"][k] as Array).size() > 2 else -INF
			var y1 := float(r["pts"][k + 1][2]) if (r["pts"][k + 1] as Array).size() > 2 else -INF
			put.call([2 if on else 1, a, b, hw, y0, y1], Rect2(a, Vector2.ZERO).expand(b).grow(hw + 2.5))
	for m: Dictionary in city.get("bridge_meshes", []):
		for part in ["top", "top_walk", "top_conc"]:               # Fahrbahn und Gehwege
			var t: Array = m.get(part, [])
			for k in range(0, t.size() - 8, 9):
				var a := Vector2(t[k], t[k + 2])
				var b := Vector2(t[k + 3], t[k + 5])
				var c := Vector2(t[k + 6], t[k + 8])
				put.call([3, a, b, c], Rect2(a, Vector2.ZERO).expand(b).expand(c).grow(DECK))
	return out


static func _allowed(terrain: Terrain, limits: Dictionary, i: int, j: int, y: float, rings: Array) -> int:
	## Darf das Wasser mit dem Spiegel y in diese Zelle? FREE, HOLE (nur die Bodenmaske spricht dagegen) oder DRY.
	## Gebäude, die nur einen Teil bedecken, kommen in rings und werden später abgeschnitten.
	var items: Array = limits.get(Vector2i(floori(i / 16.0), floori(j / 16.0)), [])
	var m := terrain.mask
	var half := terrain.world_size * 0.5
	var free := false
	var out := FREE
	for k in 4:
		var p := Vector2((i + 0.25 + 0.5 * (k & 1)) * CS, (j + 0.25 + 0.5 * (k >> 1)) * CS)
		var under := false
		var house := false
		for e: Array in items:
			match e[0]:
				0:
					if Geometry2D.is_point_in_polygon(p, e[1]):
						house = true
						if not rings.has(e[1]):
							rings.append(e[1])
				1:
					var q := Geometry2D.get_closest_point_to_segment(p, e[1], e[2])
					var d := q.distance_to(p)
					if d < e[3] + 2.5:
						# Rampen an Widerlagern heißen in den Daten nicht Brücke, liegen aber hoch über dem Wasser
						if lerpf(e[4], e[5], q.distance_to(e[1]) / maxf((e[2] - e[1]).length(), 0.01)) > y + 1.5:
							under = true
						elif d < e[3]:
							return DRY
				2:
					under = under or Geometry2D.get_closest_point_to_segment(p, e[1], e[2]).distance_to(p) < e[3]
				3:
					under = under or Geometry2D.point_is_inside_triangle(p, e[1], e[2], e[3])
					for q in 3 if not under else 0:
						under = under or Geometry2D.get_closest_point_to_segment(p, e[1 + q], e[1 + (q + 1) % 3]).distance_to(p) < DECK
		if house:
			continue
		free = true
		# Die Bodenmaske zeigt auch die Straße auf einer Brücke, darunter fließt das Wasser weiter
		if m != null and not under:
			var u := (p - terrain.center + Vector2(half, half)) / terrain.world_size * m.get_width()
			var c := m.get_pixel(clampi(int(u.x), 0, m.get_width() - 1), clampi(int(u.y), 0, m.get_height() - 1))
			if maxf(maxf(c.r, c.g), maxf(c.b, c.a)) > 0.3:
				out = HOLE
	return out if free else DRY


func surface(terrain: Terrain, polys: Array, grids: Array, taken: Dictionary, limits: Dictionary) -> Array:
	## Netz der Wasserfläche aus dem Raster. Der Umriss der Karte zeigt oft nur die Niedrigwasserrinne: Auf flacher Sohle
	## endete das Wasser mitten im Bett und sein Rand hing bis zu 0,3 m in der Luft. Deshalb breitet es sich hier aus,
	## bis der Boden den Spiegel erreicht. polys: Flächen, die als Umriss gezeichnet werden (Naht exakt abschneiden),
	## grids: Nachbarläufe im selben Raster, taken: schon vergebene Zellen der Kachel, limits: siehe _limits().
	var m := SPREAD + 4
	var w := _w + 2 * m
	var h := _h + 2 * m
	var x0 := _x0 - m
	var z0 := _z0 - m
	var half := terrain.world_size * 0.5
	var tx := floori((terrain.center.x - half) / CS) - x0        # Kachelgrenze in Rasterzellen
	var tz := floori((terrain.center.y - half) / CS) - z0
	var tn := int(terrain.world_size / CS)
	var tile := Rect2i(tx, tz, tn, tn)
	var st := PackedByteArray()
	var lv := PackedFloat32Array()
	var fl := PackedVector3Array()
	var far := PackedByteArray()
	st.resize(w * h)
	lv.resize(w * h)
	fl.resize(w * h)
	far.resize(w * h)
	var src := PackedInt32Array()                                # nächste Zelle im Umriss
	var run := PackedFloat32Array()                              # deren Strecke
	src.resize(w * h)
	run.resize(w * h)
	var cut := {}                                                # Zelle -> Umrisse, die abgeschnitten werden
	var seams: Array = []
	for o: Dictionary in polys:
		var ids := _tri_cells(o, 0.0, x0, z0, w, h)
		for id in ids:
			st[id] = OTHER
		if not ids.is_empty():
			var ring := PackedVector2Array()
			for p: Array in o["rings"][0]:
				ring.append(Vector2(p[0], p[1]))
			seams.append(ring)
	for o: Dictionary in grids:
		for id in _tri_cells(o, 0.0, x0, z0, w, h):
			st[id] = TAKEN
	# Bienertwehr: unter dem Bauwerk kein Wasser, an der Krone wird das Oberwasser genau abgeschnitten
	var crest := {}
	var wa := (Weir.A + Vector2(-60.0, -30.0)) / CS
	for j in range(maxi(floori(wa.y) - z0, 0), mini(floori(wa.y) - z0 + 50, h)):
		for i in range(maxi(floori(wa.x) - x0, 0), mini(floori(wa.x) - x0 + 40, w)):
			var p := Vector2(i + x0, j + z0) * CS
			var ring := Weir.cutter(p, CS)
			if not ring.is_empty():
				crest[j * w + i] = [ring]
			elif st[j * w + i] == NONE and Weir.blocked(p + Vector2(CS, CS) * 0.5):
				st[j * w + i] = DRY
	# Zellen im Umriss
	var wet := PackedInt32Array()
	var holes := PackedInt32Array()
	for id in _cells:
		if _s[id] > 1e8:
			continue
		var i := id % _w + m
		var j := id / _w + m
		var c := j * w + i
		if st[c] != NONE or not tile.has_point(Vector2i(i, j)) or taken.has(Vector2i(i + x0, j + z0)):
			continue
		var y := _at(_s[id])
		var face := _weir(terrain, i + x0, j + z0, _s[id], y)
		var fixed := Weir.level(Vector2(i + x0 + 0.5, j + z0 + 0.5) * CS, y)
		if crest.has(c):
			fixed = Vector2(Weir.POOL, 0.0)
		if not is_nan(fixed.x):
			face = fixed
		y = face.x
		# Im Umriss liegt der gezeichnete Boden tiefer, ohne Wasser bliebe dort ein trockener Graben
		if _lowest(terrain, i + x0, j + z0) - (DIG - 0.3 if _inner.has(id) else 0.0) >= y:
			continue
		# Die Zugabe wächst mit der Dreiecksgröße und reicht bis an Häuser und Wege neben dem Umriss
		if not _inner.has(id):
			var houses: Array = []
			st[c] = _allowed(terrain, limits, i + x0, j + z0, y, houses)
			if st[c] != FREE:
				holes.append(c)
				lv[c] = y
				continue
			if not houses.is_empty():
				cut[c] = houses
		if crest.has(c):
			cut[c] = crest[c]
		var g := Vector2.ZERO
		for k in 4:
			var o: int = id + [1, -1, _w, -_w][k]
			if _s[o] >= 0.0 and _s[o] < 1e8:
				g += Vector2([1, -1, 0, 0][k], [0, 0, 1, -1][k]) * (_s[o] - _s[id])
		g = g.normalized() * down
		var steep := absf(_at(_s[id] + BIN) - _at(_s[id] - BIN)) / (2.0 * BIN)
		st[c] = WET
		fl[c] = Vector3(g.x, g.y, maxf(smoothstep(0.018, 0.08, steep), face.y))
		lv[c] = minf(y, _sheet(terrain, i + x0, j + z0, fl[c].z))
		if not is_nan(fixed.x):
			fl[c].z = face.y
			lv[c] = y
		src[c] = c
		run[c] = _s[id]
		wet.append(c)
	if wet.is_empty():
		return []
	# Ausbreiten: Höhe und Strömung von der nächsten Zelle des Umrisses
	var head := 0
	while head < wet.size():
		var c := wet[head]
		head += 1
		if far[c] >= SPREAD:
			continue
		for o: int in [c + 1, c - 1, c + w, c - w]:
			var i := o % w
			var j := o / w
			if st[o] != NONE or not tile.has_point(Vector2i(i, j)):
				continue
			var g := _lowest(terrain, i + x0, j + z0)
			# deutlich tieferes Gelände liegt hinter einer Mauer oder einem Damm und gehört nicht zum Bett
			if g >= lv[c] - THIN or g < lv[c] - lerpf(1.0, 0.5, fl[c].z) or taken.has(Vector2i(i + x0, j + z0)):
				continue
			var houses: Array = []
			st[o] = _allowed(terrain, limits, i + x0, j + z0, lv[c], houses)
			# Neben dem Umriss fällt der Spiegel mit dem Lauf weiter, sonst läuft oberes Wasser mit seiner Höhe am Ufer entlang
			var q := src[c]
			var ahead := (Vector2(i, j) - Vector2(q % w, q / w)).dot(Vector2(fl[q].x, fl[q].y)) * CS * down
			lv[o] = minf(minf(lv[c], _at(clampf(run[q] + ahead, 0.0, length))), _sheet(terrain, i + x0, j + z0, fl[c].z))
			src[o] = q
			var fixed := Weir.level(Vector2(i + x0 + 0.5, j + z0 + 0.5) * CS, lv[o])
			if crest.has(o):
				fixed = Vector2(Weir.POOL, 0.0)
				cut[o] = crest[o]
			if not is_nan(fixed.x):
				lv[o] = fixed.x
			if st[o] != FREE:
				holes.append(o)
				continue
			if g >= lv[o] - THIN:
				st[o] = NONE                             # hier liegt der Boden schon über dem Spiegel, der Saum schließt ab
				continue
			fl[o] = fl[c]
			far[o] = far[c] + 1
			if not houses.is_empty():
				cut[o] = houses
				far[o] = SPREAD                          # an der Hauswand ist Schluss
			wet.append(o)
	# Einzelne Zellen ohne Verbindung zum Lauf sind Rasterreste auf der Böschung
	var keep := PackedInt32Array()
	var group := {}
	for c in wet:
		if group.has(c):
			continue
		var part := PackedInt32Array([c])
		group[c] = true
		head = 0
		while head < part.size():
			var e := part[head]
			head += 1
			for o: int in [e + 1, e - 1, e + w, e - w]:
				if st[o] == WET and not group.has(o):
					group[o] = true
					part.append(o)
		if part.size() >= 4:
			keep.append_array(part)
		else:
			for e in part:
				st[e] = NONE
				cut.erase(e)
	wet = keep
	if wet.is_empty():
		return []
	# Einzelne Maskenpixel mitten im Wasser (Pfeilerköpfe, Brückenränder) sind keine Wege: Kleine Löcher füllen
	var seen := {}
	for c in holes:
		if st[c] != HOLE or seen.has(c):
			continue
		var part := PackedInt32Array([c])
		var closed := true
		seen[c] = true
		head = 0
		while head < part.size():
			var e := part[head]
			head += 1
			for o: int in [e + 1, e - 1, e + w, e - w]:
				if st[o] == HOLE and not seen.has(o):
					seen[o] = true
					part.append(o)
				elif st[o] != WET and st[o] != HOLE and _lowest(terrain, o % w + x0, o / w + z0) < lv[c]:
					closed = false
		if closed and part.size() <= 6:
			for e in part:
				st[e] = WET
				for o: int in [e + 1, e - 1, e + w, e - w]:
					if st[o] == WET:
						fl[e] = fl[o]
				wet.append(e)
	# Saum: Zellen, deren Boden über dem Spiegel liegt, führen das Wasser unter die Böschung
	var cells := wet.duplicate()
	for c in wet:
		taken[Vector2i(c % w + x0, c / w + z0)] = true
		for o: int in [c + 1, c - 1, c + w, c - w, c + w + 1, c + w - 1, c - w + 1, c - w - 1]:
			var i := o % w
			var j := o / w
			if not tile.has_point(Vector2i(i, j)):
				continue
			if st[o] == OTHER or st[o] == SEAM:
				cut[c] = seams + cut.get(c, []).filter(func(q): return not seams.has(q))
			if st[o] == OTHER:
				cut[o] = seams
				st[o] = SEAM
			elif st[o] == NONE and _lowest(terrain, i + x0, j + z0) >= lv[c] - THIN:
				st[o] = EDGE
			else:
				continue
			lv[o] = lv[c]
			fl[o] = fl[c]
			cells.append(o)
	# Am Ufer angefangene 8-m- und 4-m-Felder unter der Böschung auffüllen, damit sie als ein Viereck gezeichnet werden
	# können. Man sieht davon nichts, die Uferlinie zeichnet das Gelände.
	var done := {}
	for c in cells.duplicate():
		for n: int in [4, 2]:
			var a := c - posmod(c % w + x0, n) - w * posmod(c / w + z0, n)
			var key := a * 8 + n
			if done.has(key):
				if done[key]:
					break
				continue
			var add := PackedInt32Array()
			var ok := tile.encloses(Rect2i(a % w, a / w, n, n))
			for k in n * n if ok else 0:
				var o := a + k % n + k / n * w
				if st[o] == NONE and _lowest(terrain, o % w + x0, o / w + z0) >= lv[c] - (0.0 if n > 2 else THIN):
					add.append(o)
				elif (st[o] != WET and st[o] != EDGE) or cut.has(o):
					ok = false
					break
			done[key] = ok
			if ok:
				for o in add:
					st[o] = EDGE
					lv[o] = lv[c]
					fl[o] = fl[c]
				cells.append_array(add)
				break
	return _mesh(cells, wet.size(), cut, st, lv, fl, w, x0, z0, tile)


static func _mesh(cells: PackedInt32Array, wet: int, cut: Dictionary, st: PackedByteArray, lv: PackedFloat32Array, fl: PackedVector3Array,
		w: int, x0: int, z0: int, tile: Rect2i) -> Array:
	# Eckpunkte des Rasters: Höhe und Strömung als Mittel der anliegenden Zellen
	var num := {}
	var at := PackedInt32Array()
	var ys := PackedFloat32Array()
	var fs := PackedVector3Array()
	var cnt := PackedInt32Array()
	for c in cells:
		for o: int in [c, c + 1, c + w, c + w + 1]:
			var k: int = num.get(o, -1)
			if k < 0:
				k = at.size()
				num[o] = k
				at.append(o)
				ys.append(0.0)
				fs.append(Vector3.ZERO)
				cnt.append(0)
			ys[k] += lv[c]
			fs[k] += fl[c]
			cnt[k] += 1
	# Abstand zur wirklichen Uferlinie, von den Uferecken aus gemessen
	var ds := PackedFloat32Array()
	var out := PackedVector2Array()
	ds.resize(at.size())
	out.resize(at.size())
	var queue := PackedInt32Array()
	var shore := 0
	for k in at.size():
		ys[k] /= cnt[k]
		fs[k] /= cnt[k]
		ds[k] = 1e9
		var touch := false
		for e in 4:
			var i := at[k] % w - 1 + (e & 1)
			var j := at[k] / w - 1 + (e >> 1)
			var q := st[j * w + i]
			if tile.has_point(Vector2i(i, j)) and (q == NONE or q == EDGE or q == DRY or q == HOLE):
				ds[k] = 0.0
				out[k] += Vector2(float(e & 1) - 0.5, float(e >> 1) - 0.5)
			touch = touch or q == WET
		if ds[k] == 0.0:
			queue.append(k)
			shore += 1 if touch else 0
	var step := [1, -1, w, -w, w + 1, w - 1, -w + 1, -w - 1]
	var width := clampf(wet * CS * CS * 2.0 / maxf(shore * CS, 1.0), 2.0, 140.0)
	var head := 0
	while head < queue.size():
		var k := queue[head]
		head += 1
		for e in 8:
			var o: int = num.get(at[k] + step[e], -1)
			var nd := ds[k] + (CS if e < 4 else CS * 1.4142)
			if o >= 0 and ds[o] > nd + 1e-3:
				ds[o] = nd
				queue.append(o)
	# Felder zusammenfassen, wo Höhe, Uferabstand und Weißwasser zwischen den Ecken geradlinig verlaufen
	var own := PackedByteArray()                                  # Zelle steht allein oder als Ursprung eines Felds: dessen Größe
	own.resize(st.size())
	var left := cells
	var leaves: Array[PackedInt32Array] = []                       # [Ursprung, Größe]
	for n: int in [8, 4, 2]:
		var got := {}
		for c in left:
			if cut.has(c):
				continue
			var a := c - posmod(c % w + x0, n) - w * posmod(c / w + z0, n)
			got[a] = got.get(a, 0) + (257 if st[c] == WET else 1)      # untere acht Bit: Zellen, darüber: davon nass
		for a: int in got:
			if got[a] & 255 < n * n or not _flat(a, n, w, num, ys, ds, fs, got[a] > 255):
				continue
			leaves.append(PackedInt32Array([a, n]))
			for j in n:
				for i in n:
					own[a + j * w + i] = 1
		var rest := PackedInt32Array()
		for c in left:
			if own[c] == 0:
				rest.append(c)
		left = rest
	for c in left:
		if not cut.has(c):
			leaves.append(PackedInt32Array([c, 1]))
	# benutzte Ecken: Ein großes Feld nimmt die Ecken kleiner Nachbarn auf seiner Kante mit, sonst klaffen Risse
	var used := {}
	for l in leaves:
		var a := l[0]
		var n := l[1]
		for o: int in [a, a + n, a + n * w, a + n * w + n]:
			used[o] = true
	for c: int in cut:
		for o: int in [c, c + 1, c + w, c + w + 1]:
			used[o] = true
	for o in at:                                                   # an der Kachelgrenze alle, die Nachbarkachel teilt anders auf
		if o % w == tile.position.x or o % w == tile.end.x or o / w == tile.position.y or o / w == tile.end.y:
			used[o] = true
	var v := PackedVector3Array()
	var nm := PackedVector3Array()
	var uv := PackedVector2Array()
	var uv2 := PackedVector2Array()
	var col := PackedColorArray()
	var idx := PackedInt32Array()
	var put := {}
	var vert := func(o: int) -> int:
		if put.has(o):
			return put[o]
		var k: int = num[o]
		var d := minf(ds[k], 60.0)
		var dir := out[k]
		if d > 0.0:
			for e in 4:
				var q: int = num.get(o + step[e], -1)
				if q >= 0:
					dir -= Vector2([1, -1, 0, 0][e], [0, 0, 1, -1][e]) * (minf(ds[q], 60.0) - d)
		dir = dir.normalized()
		put[o] = v.size()
		v.append(Vector3((o % w + x0) * CS, ys[k], (o / w + z0) * CS))
		nm.append(Vector3.UP)
		uv.append(Vector2(d, width))
		uv2.append(Vector2(fs[k].x, fs[k].y).normalized() * (0.85 + 0.9 * fs[k].z) * smoothstep(0.0, 1.5, d))
		col.append(Color(dir.x * 0.5 + 0.5, dir.y * 0.5 + 0.5, 0.5, 1.0 - fs[k].z))
		return put[o]
	for l in leaves:
		var a := l[0]
		var n := l[1]
		var rim := PackedInt32Array()
		var half := -1                                             # Ecke mitten auf einer Seite
		for side in 4:
			var from: int = [a, a + n, a + n * w + n, a + n * w][side]
			var go: int = [1, w, -1, -w][side]
			for k in n:
				if used.has(from + go * k):
					if k > 0:
						half = rim.size()
					rim.append(vert.call(from + go * k))
		if rim.size() == 4:
			idx.append_array([rim[0], rim[1], rim[2], rim[0], rim[2], rim[3]])
			continue
		if n == 2:                                                 # Fächer von dort aus kommt ohne Mittelpunkt aus
			for k in rim.size() - 2:
				idx.append_array([rim[half], rim[(half + k + 1) % rim.size()], rim[(half + k + 2) % rim.size()]])
			continue
		var mid: int = vert.call(a + n / 2 * w + n / 2)
		for k in rim.size():
			idx.append_array([mid, rim[k], rim[(k + 1) % rim.size()]])
	# Naht zu einer Fläche mit Umriss oder zu einer Hauswand: überlappendes Stück abschneiden
	for c: int in cut:
		var q := PackedInt32Array([vert.call(c), vert.call(c + 1), vert.call(c + w + 1), vert.call(c + w)])
		var o := Vector2(v[q[0]].x, v[q[0]].z)
		var parts: Array[PackedVector2Array] = [PackedVector2Array([o, o + Vector2(CS, 0), o + Vector2(CS, CS), o + Vector2(0, CS)])]
		for ring: PackedVector2Array in cut[c]:
			var rest: Array[PackedVector2Array] = []
			for p in parts:
				rest.append_array(Geometry2D.clip_polygons(p, ring))
			parts = rest
		for p in parts:
			var t := Geometry2D.triangulate_polygon(p)
			var base := v.size()
			for e in p:
				var u := (e - o) / CS
				var f := [(1.0 - u.x) * (1.0 - u.y), u.x * (1.0 - u.y), u.x * u.y, (1.0 - u.x) * u.y]
				var y := 0.0
				var a1 := Vector2.ZERO
				var a2 := Vector2.ZERO
				var a3 := Color(0, 0, 0, 0)
				for k in 4:
					y += v[q[k]].y * f[k]
					a1 += uv[q[k]] * f[k]
					a2 += uv2[q[k]] * f[k]
					a3 += col[q[k]] * f[k]
				v.append(Vector3(e.x, y, e.y))
				nm.append(Vector3.UP)
				uv.append(a1)
				uv2.append(a2)
				col.append(a3)
			for k in range(0, t.size(), 3):
				var up := (p[t[k + 1]] - p[t[k]]).cross(p[t[k + 2]] - p[t[k]]) > 0.0      # Vorderseite nach oben
				idx.append_array([base + t[k], base + t[k + (1 if up else 2)], base + t[k + (2 if up else 1)]])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_NORMAL] = nm
	arr[Mesh.ARRAY_TEX_UV] = uv
	arr[Mesh.ARRAY_TEX_UV2] = uv2
	arr[Mesh.ARRAY_COLOR] = col
	arr[Mesh.ARRAY_INDEX] = idx
	return arr


static func _flat(a: int, n: int, w: int, num: Dictionary, ys: PackedFloat32Array, ds: PackedFloat32Array, fs: PackedVector3Array,
		wet: bool) -> bool:
	## Lässt sich ein Feld aus n x n Zellen als ein Viereck zeichnen? Unter der Böschung zählt nur die Höhe.
	var c := [num[a], num[a + n], num[a + n * w], num[a + n * w + n]]
	var tol := 0.01 + 0.005 * n if wet else 0.06
	if fs[c[0]].z > 0.7 and fs[c[1]].z > 0.7 and fs[c[2]].z > 0.7 and fs[c[3]].z > 0.7:
		tol = 0.10                                                 # Weißwasser auf einer Wehrfläche braucht keine glatte Ebene
	for j in n + 1:
		for i in n + 1:
			var k: int = num[a + j * w + i]
			var x := float(i) / n
			var z := float(j) / n
			var f := [(1.0 - x) * (1.0 - z), x * (1.0 - z), (1.0 - x) * z, x * z]
			var y := 0.0
			var d := 0.0
			var q := 0.0
			for e in 4:
				y += ys[c[e]] * f[e]
				d += ds[c[e]] * f[e]
				q += fs[c[e]].z * f[e]
			# Der Uferabstand beruhigt nur die Wellen am Rand, dafür genügen drei Meter
			if absf(y - ys[k]) > tol or wet and (absf(q - fs[k].z) > 0.25 or absf(d - ds[k]) > 3.0):
				return false
	return true


func _weir(terrain: Terrain, i: int, j: int, s: float, y: float) -> Vector2:
	## Spiegel und Weißwasser einer Zelle an einem Wehr, sonst y und 0. Liegt das Wehr schräg im Fluss (Bienertwehr), trifft
	## die Strecke entlang des Laufs seine Fläche nur teilweise: ein Teil bliebe trocken, daneben stünde das Wasser in der
	## Luft. Auf geneigtem Boden folgt es deshalb dem Boden, zwischen Unter- und Oberwasser.
	var lo := y
	var hi := y
	for k in [-24.0, -16.0, -8.0, 8.0, 16.0, 24.0]:
		var o := _at(clampf(s + k, 0.0, length))
		lo = minf(lo, o)
		hi = maxf(hi, o)
	if hi - lo < 1.2:
		return Vector2(y, 0.0)
	var g := 0.0
	var low := INF
	var top := -INF
	for k in 4:
		var h := terrain.ground_at((i + 0.25 + 0.5 * (k & 1)) * CS, (j + 0.25 + 0.5 * (k >> 1)) * CS)
		g += h * 0.25
		low = minf(low, h)
		top = maxf(top, h)
	var on := smoothstep(0.12, 0.30, top - low) if top - low < 1.0 else 0.0
	return Vector2(lerpf(y, clampf(g + SHEET, lo, hi), on), on if g + SHEET > lo else 0.0)


static func _sheet(terrain: Terrain, i: int, j: int, wild: float) -> float:
	## Höchster Spiegel in einer Zelle: Auf einem schrägen Wehr liegt das Wasser als dünne Schicht auf dem Boden. Die
	## Strecke entlang des Laufs trifft dessen Höhe quer zur Strömung nicht, dort stünde es sonst bis zu 2 m darüber.
	if wild < 0.05:
		return INF
	var y := 0.0
	var low := INF
	var top := -INF
	for k in 4:
		var g := terrain.ground_at((i + 0.25 + 0.5 * (k & 1)) * CS, (j + 0.25 + 0.5 * (k >> 1)) * CS)
		y += g * 0.25
		low = minf(low, g)
		top = maxf(top, g)
	# Fällt der Boden in der Zelle um mehr als einen Meter, ist es eine Böschung neben dem Wehr: dort zählt ihr Fuß
	return (low if top - low > 1.0 else y) + lerpf(1.5, SHEET, wild)


static func _lowest(terrain: Terrain, i: int, j: int) -> float:
	## tiefster Punkt des Geländes in einer Rasterzelle
	var y := INF
	for k in 4:
		y = minf(y, terrain.ground_at((i + 0.25 + 0.5 * (k & 1)) * CS, (j + 0.25 + 0.5 * (k >> 1)) * CS))
	return y
