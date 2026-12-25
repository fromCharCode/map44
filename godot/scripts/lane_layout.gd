class_name LaneLayout
extends RefCounted
## Aufteilung einer Fahrbahn in Fahrstreifen. Einzige Quelle für das Fahrstreifennetz (LaneNet) und die Markierung (Roads),
## damit Linien und Fahrwege nie auseinanderlaufen. e ist eine Straße (roads) oder eine Kante des Verkehrsnetzes (graph).
##
## Alle Maße in Metern ab der Kartenachse, rechts der Fahrtrichtung dir positiv (dir 1 = Wegrichtung, -1 = dagegen). Für die
## Markierung, die in Wegrichtung zeichnet, haben die Werte der Gegenrichtung also umgekehrtes Vorzeichen.
##
## Gleise in der Fahrbahn stehen als e["tracks"]: seitliche Lage jeder Gleismitte in Wegrichtung, nach Größe geordnet.
## lay_tracks() trägt sie beim Laden der Kachel aus den echten Gleisen ein. Feste Prüffälle: dev/lane_layout_test.gd.

const BODY := 1.325             # halbe Breite des breitesten Bahnkastens (NGT DX DD)
const AIR := 0.65               # Luft bis zum Rand des Gleisbereichs, Fahrstreifen daneben dürfen sie mitbenutzen
const FIRST := 1.85             # so viel Rest neben dem Gleisbereich braucht der erste Streifen
const NEXT := 2.75              # und jeder weitere
const LEAST := 2.5              # schmaler wird kein Fahrstreifen, sonst fällt einer weg
const LANE_ONLY := 4.599        # darunter ist die Fahrbahn eine Gasse: eine gemeinsame Spur in der Mitte. Knapp unter 4,60 m,
                                # weil viele Straßen genau so breit sind und Vector2 rundet
const BARE := 4.399             # ohne parkende Autos daneben kommen zwei Pkw schon ab hier langsam aneinander vorbei
const EPS := 0.002


## Grenzen der Fahrstreifen von links nach rechts: [linker Rand, Trennlinien ..., rechter Rand], also ein Wert mehr als
## Streifen.
##
## Gleise in der Fahrbahn sind in Dresden meist gemeinsamer Verkehrsraum. Neben ihnen liegen so viele Streifen, wie Platz
## haben, die übrigen auf dem Gleis. Die Zahl der Streifen ändern Gleise nie.
static func borders(e: Dictionary, dir: int) -> PackedFloat32Array:
	var band := _band(e, dir)
	var lanes := maxi(int(e.get("lanes", 1)), 1)
	var mwl := Traffic.mw_layout(e)
	if mwl.y > 0.0:
		return _even(band.x + mwl.x, band.x + mwl.x + mwl.y * float(lanes), lanes)     # rechts davon der Standstreifen
	if int(e["oneway"]) != 0:
		return _even(band.x, band.y, clampi(lanes, 1, maxi(int((band.y - band.x) / LEAST), 1)))
	if alley(e):
		return _even(band.x, band.y, 1)
	var p := _plan(e, dir)
	if p.beside == p.n:
		return _even(p.from, p.to, p.n)
	var on: int = p.n - p.beside
	if p.beside == 0 or (p.from - p.axis) / float(on) < LEAST - EPS:
		return _even(p.axis, p.to, p.n)                 # zu schmal für eigene Streifen auf dem Gleis: alle gleich breit
	var res := _even(p.axis, p.from, on)
	res.append_array(_even(p.from, p.to, p.beside).slice(1))
	return res


## Mitten der Fahrstreifen, ganz rechts beginnend. Auf breiter Fahrbahn mit nur einem Streifen fährt man rechts, auf dem Gleis
## in der Mitte zwischen Rand und Achse. Liegt nur ein Gleis auf der Achse, kommt darauf auch der Gegenzug: Dann hält man sich
## so weit rechts, dass er vorbeikommt.
static func centers(e: Dictionary, dir: int) -> PackedFloat32Array:
	var g := borders(e, dir)
	var n := g.size() - 1
	var res := PackedFloat32Array()
	for k in range(n - 1, -1, -1):
		res.append((g[k] + g[k + 1]) * 0.5)
	if n > 1 or alley(e) or Traffic.mw_layout(e).y > 0.0:
		return res
	if not on_track(e, dir):
		res[0] = maxf(res[0], g[1] - 2.6)
		return res
	var t := _tracks(e, dir)
	if t.size() == 1 and absf(t[0] - g[0]) < 1.0:
		res[0] = maxf(res[0], minf(t[0] + BODY + 1.1, g[1] - 0.8))
	return res


## Trennung der beiden Richtungen (Lage der Mittellinie), nur für zweirichtige Straßen: die Mitte zwischen zwei Gleisen, sonst
## die Mitte zwischen den Parkstreifen.
static func axis(e: Dictionary, dir: int) -> float:
	var band := _band(e, dir)
	var t := _tracks(e, dir)
	if t.size() > 1:
		var m := (t[0] + t[t.size() - 1]) * 0.5
		if absf(m) < 0.35:
			m = 0.0                                     # Gleise schwanken in den Daten um die Kartenachse
		if minf(m - band.x, band.y - m) >= LEAST * float(_per_side(e)) - EPS:
			return m
	return (band.x + band.y) * 0.5


## Liegt mindestens ein Streifen dieser Richtung auf einem Gleis?
static func on_track(e: Dictionary, dir: int) -> bool:
	if int(e["oneway"]) != 0 or _tracks(e, dir).is_empty():
		return false
	if alley(e):
		return true
	var p := _plan(e, dir)
	return p.beside < p.n


## Leitlinien zwischen den Streifen einer Richtung. Neben einem Streifen auf dem Gleis liegt keine, dort trennt nur der Belag.
static func lines(e: Dictionary, dir: int) -> PackedFloat32Array:
	var g := borders(e, dir)
	var t := _tracks(e, dir) if int(e["oneway"]) == 0 else PackedFloat32Array()
	var res := PackedFloat32Array()
	for k in range(1, g.size() - 1):
		var free := true
		for q in t:
			free = free and (g[k - 1] > q + BODY - EPS or g[k] < q - BODY + EPS)
		if free:
			res.append(g[k])
	return res


## Darf auf der Achse eine Mittellinie liegen? Nicht auf einer Schiene.
static func middle_free(e: Dictionary) -> bool:
	var m := axis(e, 1)
	for q in _tracks(e, 1):
		if absf(q - m) < 0.95:
			return false
	return true


## Streifen einer Richtung mit Gleisen: Achse, Bereich neben den Gleisen (von, bis), Zahl der Streifen insgesamt und daneben
class Plan:
	var axis := 0.0
	var from := 0.0
	var to := 0.0
	var n := 1
	var beside := 1


static func _plan(e: Dictionary, dir: int) -> Plan:
	var p := Plan.new()
	p.n = _per_side(e)
	p.axis = axis(e, dir)
	p.to = _band(e, dir).y
	p.from = p.axis
	p.beside = p.n
	var t := _tracks(e, dir)
	if t.is_empty() or t[t.size() - 1] + BODY <= p.axis:
		return p                                        # keine Gleise auf dieser Seite
	var side := t[t.size() - 1] + BODY
	var rest := p.to - side - AIR
	var fit := 0 if rest < FIRST - EPS else 1 + int((rest - FIRST + EPS) / NEXT)
	if fit < p.n:
		# Gleis am rechten Rand: Passen alle Streifen links davon hin, fährt man dort
		for q in t:
			if q > p.axis:
				if q - BODY - p.axis >= LEAST * float(p.n) - EPS:
					p.to = minf(p.to, q - BODY)
					return p
				break
	p.from = side
	p.beside = mini(fit, p.n)
	return p


static func _tracks(e: Dictionary, dir: int) -> PackedFloat32Array:
	var t: PackedFloat32Array = e.get("tracks", PackedFloat32Array())
	if dir > 0 or t.is_empty():
		return t
	var res := PackedFloat32Array()
	for k in range(t.size() - 1, -1, -1):
		res.append(-t[k])
	return res


## Gasse: Beide Richtungen teilen sich eine Spur in der Mitte (Alleys regelt, wer fährt). Zufahrten bleiben beim alten Maß
static func alley(e: Dictionary) -> bool:
	if int(e["oneway"]) != 0:
		return false
	var band := _band(e, 1)
	var bare := float(e.get("pl", 0.0)) + float(e.get("pr", 0.0)) <= 0.0 and String(e.get("cls", "")) != "service"
	return band.y - band.x < (BARE if bare else LANE_ONLY)


static func _per_side(e: Dictionary) -> int:
	var band := _band(e, 1)
	return clampi(maxi(int(e.get("lanes", 1)), 1) / 2, 1, maxi(int((band.y - band.x) * 0.5 / LEAST + EPS), 1))


## Fahrbahn ohne Parkstreifen: x = linker, y = rechter Rand
static func _band(e: Dictionary, dir: int) -> Vector2:
	var a := -float(e["width"]) * 0.5 + float(e.get("pl", 0.0))
	var b := float(e["width"]) * 0.5 - float(e.get("pr", 0.0))
	return Vector2(a, b) if dir > 0 else Vector2(-b, -a)


static func _even(from: float, to: float, n: int) -> PackedFloat32Array:
	var res := PackedFloat32Array()
	for k in n + 1:
		res.append(from + (to - from) * float(k) / float(n))
	return res


# --- Gleislage aus den Kacheldaten --------------------------------------------------------------------------------------
const CELL := 8.0
const STEP := 6.0               # Abstand der Messpunkte entlang der Straße


## Trägt in alle Straßen und Kanten der Kachel ein, wo Gleise in der Fahrbahn liegen. Nach jeder Änderung an Straßenachsen
## und vor allem, was Fahrstreifen braucht, einmal aufrufen. Liefert die Zahl der Straßen mit Gleisen.
static func lay_tracks(city: Dictionary) -> int:
	var cells := {}                                     # Zelle -> [x, z, Höhe, Richtung x, z, ...] der Gleispunkte
	var near := {}                                      # Zellen, in deren Nachbarschaft ein Gleis liegt
	for r in city.get("rails", []):
		if String(r["kind"]) != "tram":
			continue
		var pts: Array = r["pts"]
		for i in pts.size() - 1:
			var a := Vector2(pts[i][0], pts[i][1])
			var b := Vector2(pts[i + 1][0], pts[i + 1][1])
			var d := a.distance_to(b)
			if d < 0.05:
				continue
			var u := (b - a) / d
			var n := ceili(d / 1.6)
			for k in n + 1:
				var p := a.lerp(b, float(k) / float(n))
				var c := Vector2i(floori(p.x / CELL), floori(p.y / CELL))
				if not cells.has(c):
					cells[c] = []                   # gewöhnliches Array: gepackte werden beim Herausnehmen kopiert
					for dx in range(-2, 3):
						for dz in range(-2, 3):
							near[c + Vector2i(dx, dz)] = true
				(cells[c] as Array).append_array([p.x, p.y, float(pts[i][2]), u.x, u.y])
	if cells.is_empty():
		return 0
	var found := {}                                     # Weg -> [Zahl der Messpunkte, Messreihen]
	for r in city.get("roads", []):
		_measure(r, cells, near, found)
	var lay := {}
	for id in found:
		var t := _typical(found[id][0], found[id][1])
		if not t.is_empty():
			lay[id] = t
	for r in city.get("roads", []):
		if lay.has(int(r["id"])):
			r["tracks"] = lay[int(r["id"])]
	for e in (city.get("graph", {}) as Dictionary).get("edges", []):
		if lay.has(int(e.get("wid", -1))):
			e["tracks"] = lay[int(e["wid"])]
	return lay.size()


## Gleise quer zur Straße r an Messpunkten alle paar Meter
static func _measure(r: Dictionary, cells: Dictionary, near: Dictionary, found: Dictionary) -> void:
	var pts: Array = r["pts"]
	var reach := float(r["width"]) * 0.5 + 0.5
	var span := ceili((reach + 1.0) / CELL)
	var count := 0
	var rows: Array = []
	for i in pts.size() - 1:
		var a := Vector2(pts[i][0], pts[i][1])
		var b := Vector2(pts[i + 1][0], pts[i + 1][1])
		var d := a.distance_to(b)
		if d < 0.5:
			continue
		var u := (b - a) / d
		var n := maxi(int(d / STEP), 1)
		for k in n:
			var p := a.lerp(b, (float(k) + 0.5) / float(n))
			count += 1
			var c := Vector2i(floori(p.x / CELL), floori(p.y / CELL))
			if not near.has(c):
				continue
			var at: Array[float] = []
			for dx in range(-span, span + 1):
				for dz in range(-span, span + 1):
					var q: Array = cells.get(c + Vector2i(dx, dz), [])
					for j in range(0, q.size(), 5):
						var rel := Vector2(q[j], q[j + 1]) - p
						if absf(rel.dot(u)) > 0.9 or absf(q[j + 3] * u.x + q[j + 4] * u.y) < 0.94 or absf(q[j + 2] - float(pts[i][2])) > 2.5:
							continue
						var y := u.cross(rel)
						if absf(y) < reach:
							at.append(y)
			if at.is_empty():
				continue
			at.sort()
			var row := PackedFloat32Array()                # dicht beieinander liegende Punkte gehören zum selben Gleis
			var s0 := 0
			for j in range(1, at.size() + 1):
				if j == at.size() or at[j] - at[j - 1] > 0.7:
					row.append((at[s0] + at[j - 1]) * 0.5)
					s0 = j
			rows.append(row)
	if count == 0:
		return
	var id := int(r["id"])
	if not found.has(id):
		found[id] = [0, []]
	found[id][0] += count
	(found[id][1] as Array).append_array(rows)


## Übliche Lage der Gleise: häufigste Anzahl, je Gleis der mittlere Wert. Leer, wenn auf weniger als 60 % der Strecke eins liegt.
static func _typical(count: int, rows: Array) -> PackedFloat32Array:
	var res := PackedFloat32Array()
	if float(rows.size()) < 0.6 * float(count):
		return res
	var by := {}
	for row in rows:
		by[row.size()] = int(by.get(row.size(), 0)) + 1
	var n := 0
	for k in by:
		if int(by[k]) > int(by.get(n, 0)):
			n = k
	for g in n:
		var v: Array[float] = []
		for row in rows:
			if row.size() == n:
				v.append(row[g])
		v.sort()
		res.append(v[v.size() / 2])
	return res
