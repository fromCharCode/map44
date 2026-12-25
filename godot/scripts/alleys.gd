class_name Alleys
extends RefCounted
## Enge Straßen mit Gegenverkehr: Neben den parkenden Autos bleibt nur eine Fahrgasse (LaneLayout.alley), beide Richtungen
## benutzen dieselbe Linie. Geregelt wird das wie auf einer eingleisigen Strecke: Wer fahren will, braucht eine Erlaubnis bis zu
## einem Ziel, an dem er niemandem im Weg steht, also bis hinaus auf eine breitere Straße oder bis in eine Lücke am rechten Rand.
## Erlaubnisse in Gegenrichtung überdecken sich nie. Deshalb steht nie jemand mitten in der Gasse vor einem anderen, und es
## kann sich nichts verklemmen. Gerechnet wird im Verkehrsfluss (Hintergrundfaden), f ist immer der TrafficFlow.

# --- Lücken am Rand, beim Laden der Kachel ------------------------------------------------------------------------------
const CAR := 5.0               # so lang darf der Wagen in der Lücke sein
const PASS := 2.15             # Mitte zu Mitte, wenn zwei Pkw aneinander vorbeifahren
const EDGE := 0.15             # Abstand zum Rand der Fahrgasse
const BERM := 1.3              # so weit weicht man auf Straßen ohne Parkstreifen auf den Seitenstreifen aus
const KERB := 0.35             # und so weit an einer Bordkante
const CELL := 16.0
const SEAM := 2.6              # so weit kann ein Wagen vom Rand der Nachbarkachel herüberragen
const MASTS := {"construction_fence": 1.2, "billboard": 0.8, "litfass": 0.8, "cafe_set": 1.0, "cafe_parasol": 1.2, "bench": 0.8, "bike_rack": 1.2,
	"glass_containers": 1.2, "paper_container": 1.2, "street_cabinet": 0.6, "bus_stop": 1.6, "bin_public": 0.4, "hydrant": 0.3, "bollard": 0.2,
	"post_box": 0.4, "traffic_cone": 0.3, "stop_pole": 0.2, "parking_meter": 0.2}


## Trägt in alle engen Kanten der Kachel ein, wo der rechte Rand frei ist: e["pull"] = [in Wegrichtung, dagegen], je
## [Versatz nach rechts, x, z, x, z, ...] mit Anfang und Ende jeder freien Strecke auf der Fahrlinie. Läuft im Ladefaden.
## Weltpunkte statt Längen, weil LaneNet kurze Kanten an Kreuzungen noch umteilt.
static func lay(city: Dictionary) -> int:
	var list := []
	var near := {}
	for e: Dictionary in (city.get("graph", {}) as Dictionary).get("edges", []):
		if not LaneLayout.alley(e) or String(e["cls"]) in ["service", "track"] or LaneNet.NO_CAR.has(String(e["cls"])):
			continue
		list.append(e)
		var pts: Array = e["pts"]
		for i in pts.size() - 1:
			var a := Vector2(pts[i][0], pts[i][1])
			var b := Vector2(pts[i + 1][0], pts[i + 1][1])
			for k in ceili(a.distance_to(b) / CELL) + 1:
				var c := Vector2i((a.move_toward(b, float(k) * CELL) / CELL).floor())
				for x in range(-1, 2):
					for z in range(-1, 2):
						near[c + Vector2i(x, z)] = true
	if list.is_empty():
		return 0
	var things := _things(city, near)
	var ways := {}                                     # Knoten -> Kanten in dieser Kachel
	for e: Dictionary in (city.get("graph", {}) as Dictionary).get("edges", []):
		for n: String in ["a", "b"]:
			ways[int(e[n])] = int(ways.get(int(e[n]), 0)) + 1
	for e: Dictionary in list:
		# Endet die Straße hier, geht sie meist in der Nachbarkachel weiter, und deren Autos kennt diese Kachel nicht
		var ends := Vector2(SEAM if int(ways[int(e["a"])]) == 1 else 0.0, SEAM if int(ways[int(e["b"])]) == 1 else 0.0)
		e["pull"] = [_free_edge(e, 1.0, things, ends), _free_edge(e, -1.0, things, ends)]
	return list.size()


## Was am Rand stehen kann, je Zelle als [Mitte, halbe Länge, halbe Breite, Richtung]. Nur in der Nähe enger Straßen.
static func _things(city: Dictionary, near: Dictionary) -> Dictionary:
	var out := {}
	var put := func(q: Vector2, hl: float, hw: float, d: Vector2) -> void:
		var c := Vector2i((q / CELL).floor())
		if near.has(c):
			if not out.has(c):
				out[c] = []
			(out[c] as Array).append([q, hl, hw, d])
	for p: Array in city.get("parked", []):
		put.call(Vector2(p[0], p[1]), 2.35, 0.95, Vector2.from_angle(-float(p[2]) - PI * 0.5))
	for t: Array in city.get("trees", []):
		put.call(Vector2(t[0], t[1]), 0.4, 0.4, Vector2.RIGHT)
	for t: Array in city.get("lamps", []):
		put.call(Vector2(t[0], t[1]), 0.2, 0.2, Vector2.RIGHT)
	for t: Array in city.get("props", []):
		put.call(Vector2(t[0], t[1]), 0.3, 0.3, Vector2.RIGHT)
	for t: Array in city.get("tram_poles", []):
		put.call(Vector2(t[0], t[1]), 0.3, 0.3, Vector2.RIGHT)
	for t: Array in (city.get("life", {}) as Dictionary).get("furniture", []):
		if MASTS.has(t[0]):
			put.call(Vector2(t[1], t[2]), MASTS[t[0]], MASTS[t[0]], Vector2.RIGHT)
	var walls := []
	for w: Dictionary in city.get("barriers", []):
		walls.append([w["pts"], false])
	for b: Dictionary in city.get("buildings", []):
		var rings: Array = b.get("rings", [])
		if not rings.is_empty() and float(b.get("min_h", 0.0)) < 2.2:
			walls.append([rings[0], true])
	for w: Array in walls:
		var pts: Array = w[0]
		var n := pts.size()
		for i in (n if w[1] else n - 1):
			var a := Vector2(pts[i][0], pts[i][1])
			var b := Vector2(pts[(i + 1) % n][0], pts[(i + 1) % n][1])
			var l := a.distance_to(b)
			if l < 0.1:
				continue
			var m := ceili(l / 8.0)                       # lange Mauern stückweise, damit jede Zelle ihren Teil findet
			var d := (b - a) / l
			for k in m:
				put.call(a + d * l * (float(k) + 0.5) / float(m), l * 0.5 / float(m), 0.1, d)
	return out


## Freie Strecken am Rand einer Kante. sg 1 = rechts in Wegrichtung, -1 = links (für die Gegenrichtung ist das ihr rechter Rand)
static func _free_edge(e: Dictionary, sg: float, things: Dictionary, ends := Vector2.ZERO) -> Array:
	var pl := float(e.get("pl", 0.0))
	var pr := float(e.get("pr", 0.0))
	var half := (float(e["width"]) - pl - pr) * 0.5
	var strip := pr if sg > 0.0 else pl
	var y := 0.0
	if strip >= 1.5:
		y = minf(half + strip - 1.05, 2.25)
		if y + maxf(half - 0.93 - EDGE, 0.0) < PASS:
			return []
	else:
		# So weit wie nötig, wenn es geht etwas mehr: Das Heck steht beim Halt noch nicht ganz am Rand
		var least := PASS - maxf(half - 0.93 - EDGE, 0.0)
		y = minf(least + 0.45, half - 0.95 + (BERM if pl + pr <= 0.0 else KERB))
		if y < least:
			return []
	var mid := (pl - pr) * 0.5                       # Fahrgasse neben der Kartenachse, rechts positiv
	var line := []
	var pts: Array = e["pts"]
	for i in pts.size():
		var t := Vector2.ZERO
		if i > 0:
			t += Vector2(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]).normalized()
		if i < pts.size() - 1:
			t += Vector2(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]).normalized()
		t = t.normalized()
		line.append(Vector2(pts[i][0], pts[i][1]) + Vector2(-t.y, t.x) * mid)
	var shut := []                                     # belegte Strecken [von, bis] entlang der Fahrlinie
	var s0 := 0.0
	for i in line.size() - 1:
		var a: Vector2 = line[i]
		var l := a.distance_to(line[i + 1])
		if l < 0.05:
			continue
		var d: Vector2 = (line[i + 1] - a) / l
		var side := Vector2(-d.y, d.x) * sg
		var seen := {}
		for k in ceili(l / CELL) + 1:
			var c := Vector2i(((a + d * minf(float(k) * CELL, l)) / CELL).floor())
			for x in range(-1, 2):
				for z in range(-1, 2):
					var key := c + Vector2i(x, z)
					if seen.has(key):
						continue
					seen[key] = true
					for o: Array in things.get(key, []):
						var r: Vector2 = o[0] - a
						var od: Vector2 = o[3]
						var co := absf(od.dot(d))
						var sn := absf(od.cross(d))
						var u := r.dot(d)
						var eu: float = o[1] * co + o[2] * sn
						if u + eu < 0.0 or u - eu > l or absf(r.dot(side) - y) > 1.0 + o[1] * sn + o[2] * co:
							continue
						shut.append(Vector2(s0 + u - eu - 0.3, s0 + u + eu + 0.3))
		s0 += l
	var res: Array = [y]
	var from := ends.x
	shut.append(Vector2(s0 - ends.y, s0))
	shut.sort_custom(func(p: Vector2, q: Vector2) -> bool: return p.x < q.x)
	for q: Vector2 in shut:
		if q.x - from >= CAR:
			var p0 := _on(line, from)
			var p1 := _on(line, q.x)
			if sg > 0.0:
				res.append_array([p0.x, p0.y, p1.x, p1.y])
			else:
				res.append_array([p1.x, p1.y, p0.x, p0.y])
		from = maxf(from, q.y)
	return res if res.size() > 1 else []


static func _on(line: Array, s: float) -> Vector2:
	for i in line.size() - 1:
		var l: float = (line[i] as Vector2).distance_to(line[i + 1])
		if s <= l or i == line.size() - 2:
			return (line[i] as Vector2).move_toward(line[i + 1], s)
		s -= l
	return line[0]


const IN := 4.5                # so viel Weg braucht es, um in die Lücke hineinzuziehen
const LEAD := 5.0              # und so weit vor dem Halt ist der Wagen vorn schon am Rand, sonst ragt das Heck noch in die Gasse
const OUT := 3.2               # und wieder heraus


## Haltepunkte (Front) auf Bahn l aus den freien Strecken: die vorderen dicht hintereinander, danach alle 30 m einer
static func holds(net: LaneNet, l: int, pull: Array) -> PackedFloat32Array:
	var res := PackedFloat32Array()
	var L := net.len_[l]
	# Nur an einer Kreuzung ist vor und hinter der Kante Platz. Geht die Straße dort bloß weiter, kann gleich hinter dem
	# Knoten schon das nächste Auto stehen
	var open_a := net.inc[net.start_node(net.l_de[l])].size() >= 3
	var open_b := net.inc[net.dir_node(net.l_de[l])].size() >= 3
	for k in range(1, pull.size() - 3, 4):
		var a := net.project(l, pull[k], pull[k + 1]).x
		var b := net.project(l, pull[k + 2], pull[k + 3]).x
		if a < 0.5 and open_a:
			a = -3.0                                    # beginnt schon in der Einmündung
		if b > L - 0.5 and open_b:
			b = L + OUT                                 # reicht bis zur Kreuzung, dort steht man an der Haltelinie
		var x := b - OUT
		var n := 0
		while x - CAR - IN >= a and x > 1.0:
			res.append(x)
			n += 1
			x -= 7.0 if n < 3 else 30.0
	res.sort()
	return res


# --- Fahrerlaubnis ------------------------------------------------------------------------------------------------------
## Was ein Fahrzeug in engen Straßen belegt
class Permit:
	var lanes := PackedInt32Array()                    # Bahnen in Fahrtrichtung, für die es fahren darf
	var goal := -1                                     # Bahn mit dem Haltepunkt, -1 = durch bis auf die nächste breitere Straße
	var at := 0.0                                      # Front dort
	var y := 0.0                                       # Versatz nach rechts
	var still := false                                 # steht in der Lücke, andere kommen vorbei
	var gone := {}                                     # schon verlassene Bahn -> Streckenstand dabei. Das Heck braucht noch etwas


const TURN_T := 8.0            # so lange (s) wartet die Gegenrichtung, dann darf niemand mehr hinterher einfahren
const YIELD_T := 15.0          # so lange lässt in der eigenen Lücke jeder den vor, der schon länger wartet
const DETOUR_T := 40.0         # so lange wartet man vor der Gasse, dann fährt man anders herum
const DETOUR_FIXED := 7.0      # versperrt sie jemand, der steht (Spieler, Wrack), schon viel früher
const ROOM := 2.0              # so viel Platz muss hinter der Gasse frei sein, zusätzlich zur eigenen Länge

var by := {}                   # Fahrzeug -> Permit
var on := {}                   # Kante -> Fahrzeuge mit Erlaubnis dort
var ask := {}                  # gerichtete Kante -> [Fahrzeug, wartet seit, gilt bis, auf wen]
var waits := {}                # Fahrzeug -> [vor welcher Bahn oder in welcher Lücke, seit wann]
var _who := -1                 # Ergebnis von _plan: wer im Weg ist, -1 niemand, -2 ein Hindernis, -3 der Spieler
var _queued := false           # nur ein Wagen meiner Richtung hält mich auf. Anmelden muss sich der, nicht ich, sonst warten alle im Kreis
var _full := false             # hinter der Gasse ist kein Platz


func release(f: TrafficFlow, i: int) -> void:
	waits.erase(i)
	jam.erase(i)
	turns.erase(i)
	var p: Permit = by.get(i)
	if p == null:
		return
	by.erase(i)
	for l in p.lanes:
		if on.has(f.net.l_de[l] >> 1):
			_off(f.net.l_de[l] >> 1, i)


func _off(e: int, i: int) -> void:
	var a: Array = on[e]
	a.erase(i)
	if a.is_empty():
		on.erase(e)


## Fahrzeug i hat Bahn l verlassen
func left(f: TrafficFlow, i: int, l: int, odo: float) -> void:
	var p: Permit = by.get(i)
	if p != null and p.lanes.has(l):
		p.gone[l] = odo
		if p.goal == l:
			p.goal = -1


## Bahnen, deren Ende auch das Heck hinter sich hat, freigeben. Ebenso Bahnen, die nach einer neuen Planung nicht mehr am Weg liegen
func _tidy(f: TrafficFlow, i: int, p: Permit) -> void:
	if f.al_back[i] > 0.0:
		return                                            # setzt zurück, seine Lücke liegt hinter ihm
	var pa := f.path[i]
	for k in range(p.lanes.size() - 1, -1, -1):
		var l := p.lanes[k]
		if p.gone.has(l):
			if f.odo[i] - p.gone[l] < f.ln[i] + 0.3:
				continue
		elif pa.find(l, f.pi[i]) >= 0:
			continue
		p.lanes.remove_at(k)
		p.gone.erase(l)
		if p.goal == l:
			p.goal = -1
			p.still = false
		if on.has(f.net.l_de[l] >> 1):
			_off(f.net.l_de[l] >> 1, i)
	if p.lanes.is_empty():
		by.erase(i)


## Heck eines Fahrzeugs j, das mir auf derselben Linie entgegenkommt, gemessen auf meiner Bahn l
func _back(f: TrafficFlow, j: int, l: int) -> float:
	return f.net.l_all[l] - f.net.l_from[l] - f.net.l_from[f.lane[j]] - f.s[j] + f.ln[j]


## Belegte Strecke eines entgegenkommenden Fahrzeugs, gemessen auf meiner Bahn l: x = bis hierher kommt es, y = sein Heck
func _span(f: TrafficFlow, j: int, p: Permit, l: int) -> Vector2:
	if f.al_back[j] > 0.0:
		return Vector2(-INF, INF)                         # setzt zurück, also auch hinter seinem Heck nicht frei
	var o := f.net.de_lane[f.net.l_de[l] ^ 1]
	var m := f.net.l_all[l] - f.net.l_from[l] - f.net.l_from[o]
	var hi := INF
	if f.lane[j] == o:
		hi = m - f.s[j] + f.ln[j]
	elif p.gone.has(o):
		hi = m - f.net.len_[o] - (f.odo[j] - float(p.gone[o])) + f.ln[j]
	return Vector2(m - p.at if p.goal == o else -INF, hi)


## Käme i an j vorbei, der in seiner Lücke steht?
func _passes(f: TrafficFlow, i: int, j: int, l: int) -> bool:
	return inner(f, j) + _give(f, i, l) >= (f.wd[i] + f.wd[j]) * 0.5 + 0.05


## So weit kann i innerhalb der Gasse nach rechts rücken
func _give(f: TrafficFlow, i: int, l: int) -> float:
	return maxf(f.net.l_w[l] * 0.5 - f.wd[i] * 0.5 - EDGE, 0.0)


## Tatsächlicher Versatz nach rechts. Wagen in der Szene lenken selbst und melden ihn zurück
static func aside(f: TrafficFlow, i: int) -> float:
	return f.al_lat[i] if f.mode[i] == TrafficFlow.GUIDED else f.lat[i]


## Wie weit rechts steht sein innerster Punkt? Nach dem Einscheren ragt das Heck weiter in die Gasse als die Front
static func inner(f: TrafficFlow, i: int) -> float:
	return minf(aside(f, i), f.al_r[i])


## Wer belegt zwischen a und b auf Bahn l etwas in Gegenrichtung? -1 niemand, -2 ein Hindernis, das steht, -3 der Spieler. others = nur nach anderen
## Wagen sehen: Beim Zurücksetzen kommen Spieler und Hindernis von vorn
func _clash(f: TrafficFlow, i: int, l: int, a: float, b: float, others := false) -> int:
	var e := f.net.l_de[l] >> 1
	for j: int in on.get(e, []):
		var p: Permit = by[j]
		if j == i:
			continue
		if p.lanes.has(l):
			if f.al_back[j] > 0.0 and not others:
				return j                                      # kommt mir rückwärts entgegen
			continue
		var q := _span(f, j, p, l)
		if q.y + 1.0 < a or q.x - 1.5 > b or (p.still and _passes(f, i, j, l)):
			continue
		return j
	if others:
		return -1
	var h := _him(f, l, a, b)
	if h != -1:
		return h
	if f.l_blk[l] == 1:
		var bl: PackedFloat32Array = f.blk.get(l, PackedFloat32Array())
		for z in range(0, bl.size(), 3):
			if bl[z] < b and bl[z + 1] > a + 0.5 and bl[z + 2] < 1.5:
				return -2
	return -1


## Ist der Spieler mir auf Bahn l zwischen a und b im Weg? -1 nein, -2 er steht, -3 er kommt entgegen. Wohin er will, weiß niemand, also
## gehört ihm dann alles vor ihm. Steht er selbst in einer Lücke am Rand, kommt man an ihm vorbei
func _him(f: TrafficFlow, l: int, a: float, b: float) -> int:
	if f.player_in.is_empty():
		return -1
	var x: float = f.player_in[0]
	var z: float = f.player_in[1]
	var bx := f.net.l_box[l]
	if x < bx.position.x - 2.0 or z < bx.position.y - 2.0 or x > bx.end.x + 2.0 or z > bx.end.y + 2.0:
		return -1
	var q := f.net.project(l, x, z)
	var half: float = f.player_in[5]
	if q.x < 0.02 or q.x > f.net.len_[l] - 0.02 or absf(q.y) > 1.7 or q.x + half < a:
		return -1
	var to := f.net.dir_at(l, q.x).dot(Vector2(f.player_in[2], f.player_in[3]))
	if float(f.player_in[4]) > 0.5 or f.player_in.size() < 8 or float(f.player_in[7]) < 3.0:
		return -3 if to < 0.3 else -1
	return -2 if q.x - half < b else -1


## Von wo bis wo steht der Spieler am rechten Rand von Bahn l? Dort hat sonst niemand Platz
func _beside(f: TrafficFlow, l: int) -> Vector2:
	if not f.player_in.is_empty():
		var x: float = f.player_in[0]
		var z: float = f.player_in[1]
		var bx := f.net.l_box[l]
		if x > bx.position.x - 4.0 and z > bx.position.y - 4.0 and x < bx.end.x + 4.0 and z < bx.end.y + 4.0:
			var q := f.net.project(l, x, z)
			if q.x > 0.02 and q.x < f.net.len_[l] - 0.02 and q.y > 0.5 and q.y < 4.0:
				return Vector2(q.x - float(f.player_in[5]), q.x + float(f.player_in[5]))
	return Vector2(INF, -INF)


## Wer vor mir in dieselbe Richtung fährt und in einer Lücke halten wird, begrenzt auch mich: Hinter ihm stünde ich mitten in der
## Gasse. x = so weit darf mein Ziel höchstens liegen, y = wer das ist
func _cap(f: TrafficFlow, i: int, l: int, x: float) -> Vector2:
	var res := Vector2(INF, -1.0)
	for j: int in on.get(f.net.l_de[l] >> 1, []):
		var p: Permit = by[j]
		if j == i or p.goal != l:
			continue
		if f.lane[j] == l and f.s[j] < x:
			continue                                      # hinter mir
		if p.at - f.ln[j] - 1.0 < res.x:
			res = Vector2(p.at - f.ln[j] - 1.0, float(j))
	return res


## Wie weit darf i ab Stelle x auf der k-ten Bahn seines Wegs fahren? Gesucht ist das erste Ziel, das mindestens need entfernt
## liegt, sonst das letzte erreichbare davor. Ergebnis: neue Erlaubnis oder null, dann steht in _who, wer im Weg ist.
func _plan(f: TrafficFlow, i: int, k: int, x: float, need: float) -> Permit:
	var net := f.net
	var pa := f.path[i]
	var best: Permit = null
	var lanes := PackedInt32Array()
	var base := -x
	var first := true
	_who = -1
	_full = false
	_queued = false
	while k < pa.size():
		var l := pa[k]
		if net.l_de[l] >= 0:
			if net.l_al[l] == 0:
				# hinaus: nur, wenn dort Platz ist
				var j := f.l_first[l]
				if j >= 0 and f.v[j] < 1.5 and f.s[j] - f.ln[j] < f.ln[i] + ROOM:
					_who = j
					_full = true
					return best
				break
			lanes.append(l)
			var from := (x - f.ln[i] * 0.5 if x > 0.0 else -6.0) if first else -6.0
			var cap := _cap(f, i, l, x if first else -1.0)
			if f.wd[i] <= 2.1:
				# Wer schon am Rand steht, rückt dort vor, alle anderen brauchen Platz zum Einscheren
				var near := x + (1.0 if aside(f, i) > net.l_hold_y[l] - 0.4 else IN + 4.5) if x > 0.0 else 6.0
				var end := net.l_stop[l] - 0.2
				var side := _beside(f, l)
				for hold in net.l_hold[l]:
					var h := minf(hold, end)                      # nie hinter der Haltelinie
					if side.x < h + 0.5 and side.y > h - f.ln[i] - LEAD - 1.0:
						continue                                  # dort steht schon der Spieler
					if h < 1.0 or hold - h > 2.0 or first and h < near:
						continue
					if h > cap.x:
						break
					var c := _clash(f, i, l, from, h + 1.5)
					if c != -1:
						_who = c
						return best
					best = Permit.new()
					best.lanes = lanes.duplicate()
					best.goal = l
					best.at = h
					best.y = net.l_hold_y[l]
					if base + h >= need:
						return best
			if cap.x < INF:
				_who = int(cap.y)
				_queued = true
				return best
			var c := _clash(f, i, l, from, INF)
			if c != -1:
				_who = c
				return best
			first = false
		else:
			var h := _him(f, l, x if first else 0.0, INF)       # er steht auf der Einmündung dazwischen
			if h != -1:
				_who = h
				return best
		base += net.len_[l]
		k += 1
	if k >= pa.size() and f.p_end[i] == 0 and best != null:
		return best                                       # der Weg ist noch nicht weiter geplant
	best = Permit.new()
	best.lanes = lanes
	return best


func _grant(f: TrafficFlow, i: int, q: Permit) -> void:
	var p: Permit = by.get(i)
	if p == null:
		p = Permit.new()
		by[i] = p
	for l in q.lanes:
		if not p.lanes.has(l):
			p.lanes.append(l)
		var e := f.net.l_de[l] >> 1
		if not on.has(e):
			on[e] = []
		if not (on[e] as Array).has(i):
			(on[e] as Array).append(i)
	p.goal = q.goal
	p.at = q.at
	p.y = q.y
	p.still = false


## Darf i über die Verbindung an Stelle k seines Wegs in die Gasse dahinter einfahren? ds = Weg bis zur Haltelinie.
## 0 = ja, sonst der Grund wie in TrafficFlow._must_stop (3 Gegenverkehr, 4 dahinter kein Platz)
func enter(f: TrafficFlow, i: int, k: int, ds: float, vi: float) -> int:
	var l := f.path[i][k + 1]
	var p: Permit = by.get(i)
	if p != null and p.lanes.has(l) and not p.gone.has(l):
		waits.erase(i)
		return 0
	if p != null and p.goal >= 0 and f.path[i].find(p.goal, f.pi[i]) < k:
		return 0                                          # erst bis in die Lücke davor, weiter geht es über drive()
	var de := f.net.l_de[l]
	var brake := vi * vi / (2.0 * f.bcomf[i])
	var q := _plan(f, i, k + 1, 0.0, 30.0)
	var since := f.time
	if waits.has(i) and waits[i][0] == l:
		since = waits[i][1]
	if q != null and not _after_you(f, i, q, since, true) and not _crowded(f, i, k + 1) and not _shut(f, i, k + 1):
		waits.erase(i)
		if ds < brake + 3.0:
			_grant(f, i, q)
		return 0
	waits[i] = [l, since]
	f.w_on[i] = maxi(_who, -1)
	f.w_hard[i] = 1
	if _full:
		return 4
	if ds < 12.0 and (q != null or not _queued):
		_file(f, i, k + 1, 0.0, since)
	if vi < 0.5 and f.time - since > (DETOUR_FIXED if _who == -2 else DETOUR_T):
		if f.detour(i, k, l):
			waits.erase(i)
			f.st["al_umweg"] = int(f.st.get("al_umweg", 0)) + 1
	return 3


## i meldet an, dass es ab Stelle x der k-ten Bahn seines Wegs weiterwill, und zwar für alle Bahnen bis zur nächsten Lücke: So weit muss
## frei sein, bevor es losfährt. Es zählt, wer am längsten wartet
func _file(f: TrafficFlow, i: int, k: int, x: float, since: float) -> void:
	var pa := f.path[i]
	for q in range(k, pa.size()):
		var l := pa[q]
		var de := f.net.l_de[l]
		if de < 0:
			continue
		if f.net.l_al[l] == 0:
			return
		var a: Array = ask.get(de, [])
		if a.is_empty() or a[2] < f.time or a[0] == i or a[1] > since:
			ask[de] = [i, since, f.time + 0.6, _who]
		for h in f.net.l_hold[l]:
			if q > k or h > x + 1.0:
				return


## Wartet in Gegenrichtung schon jemand länger als i? Ihm gehört die leere Gasse, und auch hinter anderen her geht es nur eine Weile
func _after_you(f: TrafficFlow, i: int, q: Permit, since: float, outside: bool) -> bool:
	if f.ext[i] == 2:
		return false                                      # Einsatzfahrt
	for z in q.lanes:
		var de := f.net.l_de[z]
		var o: Array = ask.get(de ^ 1, [])
		if o.is_empty() or o[2] < f.time or o[1] >= since or o[0] == i or o[3] <= -2:
			continue                                      # hält ihn der Spieler oder ein Hindernis auf, hilft ihm mein Warten nicht
		if o[3] == i and (outside or f.time - since > YIELD_T or not _lets_by(f, i, o[0])):
			continue                                      # er wartet auf mich, und stehend nütze ich ihm nichts
		var led := not outside
		for j: int in on.get(de >> 1, []):
			led = led or (by[j] as Permit).lanes.has(z)
		if not led or f.time - o[1] > TURN_T:
			_who = o[0]
			_full = false
			return true
	return false


## Käme j an i vorbei, wenn i in der Lücke hält, zu der es gerade fährt oder in der es steht?
func _lets_by(f: TrafficFlow, i: int, j: int) -> bool:
	var p: Permit = by.get(i)
	return p != null and p.goal >= 0 and p.y + _give(f, j, p.goal) >= (f.wd[i] + f.wd[j]) * 0.5 + 0.05


## Wartet irgendwo auf dem engen Abschnitt vor i schon jemand in einer Lücke auf Durchlass? Dann kommt von dieser Seite keiner mehr dazu,
## sonst stehen am Ende in allen Lücken Wagen und niemand kommt mehr voran
func _crowded(f: TrafficFlow, i: int, k: int) -> bool:
	if f.ext[i] == 2:
		return false
	var pa := f.path[i]
	while k < pa.size():
		var de := f.net.l_de[pa[k]]
		if de >= 0:
			if f.net.l_al[pa[k]] == 0:
				return false
			var o: Array = ask.get(de ^ 1, [])
			if not o.is_empty() and o[2] >= f.time and o[3] != i and by.has(o[0]):
				_who = o[0]
				_full = false
				return true
		k += 1
	return false


## Steht auf dem engen Abschnitt vor i jemand vor einem Hindernis, das bleibt? Dann rückt niemand mehr nach, der Vordere muss noch heraus
func _shut(f: TrafficFlow, i: int, k: int) -> bool:
	var pa := f.path[i]
	while k < pa.size():
		var de := f.net.l_de[pa[k]]
		if de >= 0:
			if f.net.l_al[pa[k]] == 0:
				return false
			var o: Array = ask.get(de, [])
			if not o.is_empty() and o[2] >= f.time and o[3] == -2 and o[0] != i:
				_who = -2
				_full = false
				return true
		k += 1
	return false


## Hat i die Erlaubnis geholt, ohne schon eingefahren zu sein, und muss nun doch warten? Dann bekommt sie ein anderer
func give_back(f: TrafficFlow, i: int, k: int) -> void:
	var p: Permit = by.get(i)
	if p == null or k + 1 >= f.path[i].size() or not p.lanes.has(f.path[i][k + 1]) or f.net.l_al[f.path[i][k - 1]] == 1:
		return                                            # mitten auf dem Weg durch zwei Gassen bleibt sie bestehen
	for q in range(k + 1, f.path[i].size()):
		var l := f.path[i][q]
		var z := p.lanes.find(l)
		if z >= 0 and not p.gone.has(l) and f.lane[i] != l:
			p.lanes.remove_at(z)
			if on.has(f.net.l_de[l] >> 1):
				_off(f.net.l_de[l] >> 1, i)
	p.goal = -1
	if p.lanes.is_empty():
		by.erase(i)


## Darf auf Bahn l jemand neu auftauchen (Einsetzen, Ausparken)?
func vacant(f: TrafficFlow, l: int) -> bool:
	return not on.has(f.net.l_de[l] >> 1) and (f.pl < 0 or f.net.l_de[f.lane[f.pl]] >> 1 != f.net.l_de[l] >> 1)


## Fahrzeug i ist gerade in einer Gasse eingesetzt worden: Erlaubnis bis zum nächsten Ziel. false = dort kann es nicht bleiben
func settle(f: TrafficFlow, i: int) -> bool:
	var q := _plan(f, i, f.pi[i], f.s[i], 30.0)
	if q == null:
		return false
	_grant(f, i, q)
	return true


## Weg bis zum Haltepunkt der Erlaubnis
func _rest(f: TrafficFlow, i: int, p: Permit, x: float) -> float:
	var pa := f.path[i]
	var d := p.at - x
	for k in range(f.pi[i], pa.size()):
		if pa[k] == p.goal:
			return d
		d += f.net.len_[pa[k]]
	return d


## Endet die Erlaubnis von i in einer Lücke auf Bahn l? Dann zählt die Kreuzung dahinter für ihn noch nicht
func halts_on(i: int, l: int) -> bool:
	var p: Permit = by.get(i)
	return p != null and p.goal == l


const BACK_T := 4.0            # so lange (s) steht man dem Spieler oder einem Hindernis gegenüber, dann setzt man zurück
var jam := {}                  # Fahrzeug -> steht so seit


## Steht der Spieler oder ein Wrack kurz vor mir in der Gasse? Der Spieler zählt nach der Lage, er hält sich an keine Bahn
func _facing(f: TrafficFlow, l: int, x: float) -> bool:
	if not f.player_in.is_empty():
		var at := f.net.at(l, x)
		var d := f.net.dir_at(l, x)
		var to := Vector2(float(f.player_in[0]) - at.x, float(f.player_in[1]) - at.z)
		var gap := to.dot(d) - float(f.player_in[5])
		if gap > -1.0 and gap < 9.0 and absf(to.cross(d)) < 1.7:
			return true
	if f.l_blk[l] == 1:
		var bl: PackedFloat32Array = f.blk.get(l, PackedFloat32Array())
		for z in range(0, bl.size(), 3):
			if bl[z] > x - 1.0 and bl[z] < x + 9.0 and absf(bl[z + 2]) < 1.5:
				return true
	return false


## Steht der Spieler oder ein Hindernis auf Bahn l neben oder hinter mir? top = so weit reicht mein Rückweg nach vorn
func _behind_me(f: TrafficFlow, l: int, top: float) -> bool:
	if not f.player_in.is_empty():
		var q := f.net.project(l, f.player_in[0], f.player_in[1])
		if q.x > 0.02 and q.x < f.net.len_[l] - 0.02 and absf(q.y) < 3.0 and q.x - float(f.player_in[5]) < top - 0.3:
			return true
	if f.l_blk[l] == 1:
		var bl: PackedFloat32Array = f.blk.get(l, PackedFloat32Array())
		for z in range(0, bl.size(), 3):
			if bl[z] < top - 0.3 and bl[z + 2] < 2.0:
				return true
	return false


## Wer hinter i darf noch auf Bahn l und weiter als bis at? -1 niemand
func _follower(f: TrafficFlow, i: int, l: int, at: float) -> int:
	for j: int in on.get(f.net.l_de[l] >> 1, []):
		var p: Permit = by[j]
		if j == i or not p.lanes.has(l) or p.gone.has(l) or f.lane[j] == l and f.lane[i] == l and f.s[j] > f.s[i]:
			continue
		if p.goal != l or p.at > at:
			return j
	return -1


## In die nächste Lücke hinter mir zurücksetzen, notfalls über eine freie Einmündung hinweg. Steht dort schon der Hintermann, setzt er
## zuerst zurück
func _retreat(f: TrafficFlow, i: int, depth := 0) -> bool:
	var net := f.net
	var p: Permit = by.get(i)
	if p == null or p.still and depth == 0 or f.wd[i] > 2.1 or f.v[i] > 0.1 or f.al_back[i] > 0.0 or depth > 3:
		return false
	var pa := f.path[i]
	var k := f.pi[i]
	var way := 0.0                                        # von meiner Front zurück bis zum Anfang der Bahn q
	var held := -1
	for q in range(k, maxi(k - 5, -1), -1):
		var l := pa[q]
		if _behind_me(f, l, f.s[i] if q == k else INF):
			return false
		if net.l_de[l] < 0:
			for c in net.c_rel[l]:
				if f.l_first[c] >= 0:
					return false                              # dort kreuzt gerade jemand
			held = f.behind[i] if q == k else f.l_last[l]
			if held >= 0:
				break
			way += f.s[i] if q == k else net.len_[l]
			continue
		if net.l_al[l] == 0:
			break                                             # nicht rückwärts auf die breite Straße
		var j := f.behind[i] if q == k else f.l_last[l]
		var top := f.s[i] if q == k else net.len_[l]
		for z in range(net.l_hold[l].size() - 1, -1, -1):
			var h := minf(net.l_hold[l][z], net.l_stop[l] - 0.2)
			if way + top - h < 4.0 or net.l_hold[l][z] - h > 2.0:
				continue
			if h - f.ln[i] < 0.5:
				break                                         # das Heck stünde schon in der Einmündung
			var c := _follower(f, i, l, h - f.ln[i] - 1.5)
			if j >= 0 and f.s[j] > h - f.ln[i] - 1.5 or c >= 0:
				held = c if c >= 0 else j                     # er steht dort oder ist auf dem Weg dorthin
				continue
			if _clash(f, i, l, h - f.ln[i], f.s[i] if q == k else INF, true) != -1:
				return false
			for w in range(p.lanes.size() - 1, -1, -1):    # alles vor mir gebe ich frei
				if pa.find(p.lanes[w], k + 1) >= 0:
					_drop(f, i, p, p.lanes[w])
			var g := Permit.new()
			g.lanes = PackedInt32Array([l])
			g.goal = l
			g.at = h
			g.y = net.l_hold_y[l]
			_grant(f, i, g)
			p.gone.erase(l)
			f.al_back[i] = way + top - h
			f.st["al_zurueck"] = int(f.st.get("al_zurueck", 0)) + 1
			return true
		way += top
		if held < 0:
			held = j if j >= 0 else _follower(f, i, l, -1.0)  # auch ohne Lücke komme ich an ihm nicht vorbei
		if held >= 0:
			break
	return held >= 0 and _retreat(f, held, depth + 1)


const AROUND_T := 12.0         # so lange (s) wartet man in der Lücke hinter jemandem, der steht, dann fährt man anders weiter
const AROUND_WAY := 90.0       # so weit setzt dafür höchstens jemand zurück
var turns := {}                # Fahrzeug -> Bahn, auf die es zurücksetzt, um von dort eine andere Ausfahrt zu nehmen


## Die Gasse vor mir ist versperrt und bleibt es: an der nächsten Kreuzung anders weiterfahren, notfalls bis zur vorigen zurücksetzen.
## Wer hinter mir steht, fährt zuerst
func _leave(f: TrafficFlow, i: int, depth := 0) -> bool:
	var net := f.net
	var p: Permit = by.get(i)
	if f.ext[i] > 0 or f.wd[i] > 2.1 or f.v[i] > 0.1 or f.al_back[i] > 0.0 or depth > 5:
		return false
	var pa := f.path[i]
	var k := f.pi[i]
	if net.l_de[pa[k]] < 0:
		return false
	if k + 2 < pa.size() and f.exit_from(pa[k], pa[k + 2]) >= 0 and (net.l_stop[pa[k]] - f.s[i] < 10.0 or _clash(f, i, pa[k], f.s[i], INF) == -1):
		return f.detour(i, k + 1, pa[k + 2])
	var way := 0.0
	var lanes := PackedInt32Array()
	for q in range(k, maxi(k - 5, -1), -1):
		var l := pa[q]
		var top := f.s[i] if q == k else net.len_[l]
		var j := f.behind[i] if q == k else f.l_last[l]
		if net.l_ph[l] != -1 or _behind_me(f, l, top):
			return false                                      # nicht rückwärts durch eine Ampel
		if net.l_de[l] < 0:
			for c in net.c_rel[l]:
				if f.l_first[c] >= 0:
					return false
		else:
			var h := net.l_stop[l] - 0.2
			if q < k and h - f.ln[i] > 0.5 and f.exit_from(l, pa[q + 2]) >= 0:
				var room := 1.5 if net.l_al[l] == 1 else 8.0
				if j >= 0 and f.s[j] > h - f.ln[i] - room - f.v[j] * 4.0:
					return f.v[j] < 0.1 and _leave(f, j, depth + 1)
				if net.l_al[l] == 1:
					var c := _follower(f, i, l, h - f.ln[i] - room)
					if c >= 0:
						return f.v[c] < 0.1 and _leave(f, c, depth + 1)
					if _clash(f, i, l, h - f.ln[i], INF, true) != -1:
						return false
					lanes.append(l)
				var g := Permit.new()
				g.lanes = lanes
				g.goal = l
				g.at = h
				if p != null:
					for w in range(p.lanes.size() - 1, -1, -1):
						if not lanes.has(p.lanes[w]):
							_drop(f, i, p, p.lanes[w])
				_grant(f, i, g)
				(by[i] as Permit).gone.clear()
				turns[i] = l
				waits.erase(i)
				f.al_back[i] = way + top - h
				f.st["al_heraus"] = int(f.st.get("al_heraus", 0)) + 1
				return true
			if net.l_al[l] == 0:
				return false                                  # auf der breiten Straße nicht weiter rückwärts
			var c := _follower(f, i, l, -1.0)
			if c >= 0:
				return f.v[c] < 0.1 and _leave(f, c, depth + 1)
			if _clash(f, i, l, 0.0, top, true) != -1:
				return false
			lanes.append(l)
		if j >= 0:
			return f.v[j] < 0.1 and _leave(f, j, depth + 1)
		way += top
		if way > AROUND_WAY:
			return false
	return false


func _drop(f: TrafficFlow, i: int, p: Permit, l: int) -> void:
	var z := p.lanes.find(l)
	if z >= 0:
		p.lanes.remove_at(z)
		p.gone.erase(l)
		if on.has(f.net.l_de[l] >> 1):
			_off(f.net.l_de[l] >> 1, i)


## i ist rückwärts von Bahn l herunter
func undone(f: TrafficFlow, i: int, l: int) -> void:
	var p: Permit = by.get(i)
	if p != null and p.goal != l:
		_drop(f, i, p, l)


var stop_y := 0                # Ergebnis von drive(): Grund (3 Gegenverkehr), 0 = frei
var stop_on := -1


var _m_a := INF                # Ergebnis von _meet() über alle Entgegenkommenden: Beschleunigung, Versatz, warum
var _m_y := 0.0
var _m_stop := false
var _m_on := -1


## Begegnung auf Bahn o meines Wegs. front, tail = seine Front und sein Heck von meiner Front aus, his = wie weit rechts (aus seiner
## Sicht) er steht, air = so viel Abstand bleibt, wenn es nicht passt
func _meet(f: TrafficFlow, i: int, o: int, front: float, tail: float, his: float, w: float, air: float, who: int, vi: float, am: float, b: float, brake: float) -> void:
	if tail < -f.ln[i] - 1.0 or front > 16.0 + brake + vi:
		return
	var sep := (f.wd[i] + w) * 0.5 + 0.28
	var give := _give(f, i, o) if f.net.l_al[o] == 1 else 0.6
	if his + give < sep - 0.25 and inner(f, i) + his < sep - 0.25:
		if front > -1.0 and f.al_back[i] <= 0.0 and not (by.has(i) and (by[i] as Permit).still):
			var g := f._idm(vi, maxf(front - air, 0.2), 0.0, 0.8, f.gap0[i], am, b)
			if g < _m_a:
				_m_a = g
				_m_stop = true
				_m_on = who
		return
	_m_y = maxf(_m_y, clampf(sep - his, 0.0, give))
	var e := f._ease(vi, 3.4, maxf(front - 2.0, 0.0), b)
	if e < _m_a:
		_m_a = e
		_m_stop = false


## Unterwegs in der Gasse: Beschleunigung, die Ziel, Gegenverkehr in Lücken und die eigene Lücke zulassen (INF = frei). Setzt den
## Versatz al_y, dem der Wagen nachlenkt.
func drive(f: TrafficFlow, i: int, l: int, x: float, vi: float, am: float, b: float) -> float:
	stop_y = 0
	stop_on = -1
	_m_a = INF
	_m_y = 0.0
	_m_stop = false
	var net := f.net
	if turns.has(i) and f.al_back[i] <= 0.0:
		# an der Kreuzung angekommen: andere Ausfahrt nehmen
		var k := f.pi[i]
		if f.lane[i] == turns[i] and k + 2 < f.path[i].size():
			f.detour(i, k + 1, f.path[i][k + 2])
		if net.l_al[l] == 0:
			release(f, i)
		turns.erase(i)
	var p: Permit = by.get(i)
	if p != null:
		_tidy(f, i, p)
		p = by.get(i)
	if p == null:
		f.al_y[i] = 0.0
		if net.l_al[l] == 0:
			return INF
		# Ohne Erlaubnis in der Gasse (vom Spieler abgedrängt, neu eingeordnet): so gut es geht nachholen
		var q := _plan(f, i, f.pi[i], x, 30.0)
		f.st["al_wild"] = int(f.st.get("al_wild", 0)) + 1
		if q == null:
			q = Permit.new()
			q.lanes = PackedInt32Array([l])
		_grant(f, i, q)
		p = by[i]
	var res := INF
	var y := 0.0
	var pa := f.path[i]
	var brake := vi * vi / (2.0 * b)
	if f.al_back[i] > 0.0:
		f.al_y[i] = p.y if f.al_back[i] < 7.0 else 0.0
		stop_y = 3
		return -1.0                                          # setzt gerade zurück (TrafficFlow._move oder AICar)
	if vi < 0.1 and not p.still and _facing(f, l, x):
		if not jam.has(i):
			jam[i] = f.time
		elif f.time - float(jam[i]) > BACK_T:
			jam[i] = f.time - BACK_T + 2.0                 # klappt es nicht, in zwei Sekunden noch einmal
			if (_retreat(f, i) or f.wait[i] > AROUND_T and _leave(f, i)) and f.al_back[i] > 0.0:
				stop_y = 3
				return -1.0
		if f.time - float(jam[i]) > 1.0 and net.l_al[l] == 1:
			_who = -2                                          # hinter mir soll niemand nachrücken
			_file(f, i, f.pi[i], x, f.time - f.wait[i])
	elif jam.has(i) and not p.still:
		jam.erase(i)
	if p.goal >= 0:
		var d := _rest(f, i, p, x)
		if d < brake + vi + 10.0:
			# Weiter, sobald die Strecke hinter meinem Ziel frei ist. Gerechnet wird ab dort, wo ich gerade bin
			var q := _plan(f, i, f.pi[i], x, d + 25.0) if net.l_de[l] >= 0 and net.l_al[l] == 1 else _plan(f, i, f.pi[i] + 1, 0.0, d + 25.0)
			var since := f.time
			if waits.has(i) and waits[i][0] == p.goal:
				since = waits[i][1]
			if q != null and (q.goal != p.goal or q.at > p.at + 0.5) and not _after_you(f, i, q, since, false) and not _shut(f, i, f.pi[i]):
				_grant(f, i, q)
				waits.erase(i)
				d = _rest(f, i, p, x)
			else:
				stop_on = _who
				if p.still:
					waits[i] = [p.goal, since]
					if not _queued or q != null and (q.goal != p.goal or q.at > p.at + 0.5):
						_file(f, i, f.pi[i], x, since)
					if _who == -2 and f.time - since > AROUND_T and f.time > float(jam.get(i, 0.0)) and l == p.goal:
						jam[i] = f.time + 2.0                     # klappt es nicht, in zwei Sekunden noch einmal
						if _leave(f, i):
							stop_y = 3
							return -1.0
		if p.goal >= 0:
			if d < p.y * 2.6 + LEAD:
				y = p.y
			p.still = d < 1.5 and vi < 0.2 and aside(f, i) > p.y - 0.35
			res = f._idm(vi, maxf(d, 0.0) + f.gap0[i] - 0.35, 0.0, 0.8, f.gap0[i], am, b)
			if d < 1.5 or res < 0.0:
				stop_y = 3
	# Entgegenkommende in Reichweite: an denen in der Lücke langsam vorbei, vor allen anderen notfalls anhalten
	var him := Vector2.INF
	if not f.player_in.is_empty():
		him = Vector2(f.player_in[0], f.player_in[1])
		var me := net.at(l, x)
		if him.distance_squared_to(Vector2(me.x, me.z)) > 50.0 * 50.0:
			him = Vector2.INF
	var off := -x
	for k in range(f.pi[i], pa.size()):
		var o := pa[k]
		if off > 40.0:
			break
		if net.l_de[o] >= 0 and net.l_al[o] == 1:
			var back := net.de_lane[net.l_de[o] ^ 1]
			for j: int in on.get(net.l_de[o] >> 1, []):
				if j == i or f.lane[j] != back:
					continue
				var tail := _back(f, j, o) + off               # sein Heck, von meiner Front aus
				_meet(f, i, o, tail - f.ln[j], tail, inner(f, j), f.wd[j], 1.5, j, vi, am, b, brake)
		if him != Vector2.INF:
			# Der Spieler braucht keine Erlaubnis und hält sich an keine Bahn, es zählt, wo er wirklich ist
			var q := net.project(o, him.x, him.y)
			if q.x > 0.02 and q.x < net.len_[o] - 0.02 and absf(q.y) < 3.0 and net.dir_at(o, q.x).dot(Vector2(f.player_in[2], f.player_in[3])) < 0.3:
				var half: float = f.player_in[5]
				_meet(f, i, o, off + q.x - half, off + q.x + half, -q.y, float(f.player_in[6]) * 2.0, 3.5, f.pl, vi, am, b, brake)
		off += net.len_[o]
	if _m_a < res:
		res = _m_a
		if _m_stop:
			stop_y = 3
			stop_on = _m_on
	if p.goal < 0 or y == 0.0:
		y = maxf(y, _m_y)
	if y > 0.0 and him != Vector2.INF:
		var side := _beside(f, l)
		if side.x < x + 1.0 and side.y > x - f.ln[i] - 1.0:
			y = 0.0                                           # erst ganz am Spieler vorbei, dann nach rechts
	f.al_y[i] = y
	return res
