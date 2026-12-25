class_name SignalCtl
extends RefCounted
## Ampelumlauf (gleicher Ablauf wie in shaders/signal_lamp.gdshader; Grünzeiten aus tools/junctions.py, von tune() angepasst):
## ctl = [Versatz, Grünzeit Phase 0, Grünzeit Phase 1, ...]; je Phase Grün g, dann 3 s Gelb, 2 s Alles-Rot,
## in der letzten Sekunde davon zeigt die nächste Phase Rot-Gelb.

enum { RED, RED_YELLOW, GREEN, YELLOW }
const YELLOW_T := 3.0
const ALLRED_T := 2.0

## Gemeinsame Uhr für Ampeln (Shader-Global "signal_clock" wird von Dressing gesetzt)
static var clock := 0.0


static func state(ctl: Array, ph: int, t: float = -1.0) -> int:
	if ctl.is_empty() or ph < 0:
		return GREEN
	if t < 0.0:
		t = clock
	var n := ctl.size() - 1
	var cycle := 0.0
	for i in n:
		cycle += float(ctl[1 + i]) + YELLOW_T + ALLRED_T
	var lt := fposmod(t + float(ctl[0]), cycle)
	var start := 0.0
	for i in n:
		var g := float(ctl[1 + i])
		var dur := g + YELLOW_T + ALLRED_T
		if lt < start + dur:
			var k := lt - start
			if ph == i:
				if k < g:
					return GREEN
				if k < g + YELLOW_T:
					return YELLOW
				return RED
			if ph == (i + 1) % n and k >= g + YELLOW_T + ALLRED_T - 1.0:
				return RED_YELLOW
			return RED
		start += dur
	return RED


## Dauer eines vollen Umlaufs (s)
static func cycle_of(ctl: Array) -> float:
	var sum := 0.0
	for i in ctl.size() - 1:
		sum += float(ctl[1 + i]) + YELLOW_T + ALLRED_T
	return sum


## Restzeit (s) bis die Phase ph wieder Grün zeigt (0 = jetzt Grün)
static func time_to_green(ctl: Array, ph: int, t: float = -1.0) -> float:
	if state(ctl, ph, t) == GREEN:
		return 0.0
	if t < 0.0:
		t = clock
	for k in range(1, 180):
		if state(ctl, ph, t + float(k) * 0.5) == GREEN:
			return float(k) * 0.5
	return 60.0


# --- Grünzeiten nach Belastung ---------------------------------------------------------------------------
# tools/junctions.py gibt jeder Kreuzung dieselben 24 s und 15 s Grün. Treffen sich zwei Hauptstraßen, reicht das der
# zweiten nicht: Ihr Rückstau wächst, bis er die nächste Kreuzung zustellt. Deshalb werden die Umläufe beim Laden der Kachel
# neu berechnet, einmal und in der Liste selbst. Leuchten, Fußgänger, Blitzer und Verkehr lesen alle dieselbe Liste.
const PEAK := 0.085            # Anteil der Spitzenstunde am Werktag (Mittel der Dresdner Pegelzählstellen 2019)
const SAT := 1750.0            # Kfz/h, die ein Streifen bei Grün abfließen lässt (Annahme)
const TURN := 1.15             # Zuschlag für Abbieger, die auf Gegenverkehr und Fußgänger warten (Annahme)
const CYCLE_MIN := 45.0
const CYCLE_MAX := 64.0        # länger lohnt nicht: Zwischen den Teilknoten der Plätze fehlt der Stauraum
static var cycle_max := CYCLE_MAX
const WALK := 10.0             # Grün einer Phase nur für Fußgänger
const GREEN_MIN := 12.0
const INNER_MAX := 60.0        # so lang (m) sind Stücke zwischen den Teilknoten eines Platzes höchstens
const MAIN := ["primary", "secondary", "tertiary", "primary_link", "secondary_link", "tertiary_link"]
const LINK_MAX := 350.0        # so weit (m) werden benachbarte Ampeln aufeinander abgestimmt


static func tune(graph: Dictionary, heads: Array = []) -> void:
	if graph.has("tuned") or (graph.get("ctls", []) as Array).is_empty():
		return
	graph["tuned"] = true
	var ctls: Array = graph["ctls"]
	var edges: Array = graph["edges"]
	var pos := {}
	var node_ctl := {}
	var arr := {}                                 # Knoten -> ankommende [Kante, Richtung]
	for n in graph["nodes"]:
		pos[int(n["id"])] = n["pos"]
	var street := {}
	for ei in edges.size():
		var e: Dictionary = edges[ei]
		var ow := int(e["oneway"])
		if ow >= 0:
			_push(arr, int(e["b"]), [ei, 1])
		if ow <= 0:
			_push(arr, int(e["a"]), [ei, -1])
		var st: Dictionary = street.get_or_add(_street(e), {})
		st[_lanes(e)] = float(st.get(_lanes(e), 0.0)) + float(e["len"])
	var bare := {}                                # Mast (Index in heads) -> Zufahrten, deren Haltelinie dort entfallen ist
	var square := _squares(graph, heads, bare)    # Ampel -> alle Ampeln desselben Platzes
	var split := {}
	var flow := _flows(edges, arr, street, split)
	var stops := {}
	var load_ := []
	var apps := []                                # je Ampel [[Kante, Richtung, Winkel, Phase, Kfz/h, Knoten], ...]
	for c in ctls.size():
		load_.append([0.0, 0.0])
		apps.append([])
	for n in graph["nodes"]:
		for a in n.get("app", []):
			var c := int(a[7])
			if c < 0 or c >= ctls.size():
				continue
			node_ctl[int(n["id"])] = c
			var ph := int(a[5])
			if ph < 0 or ph > 1:
				continue
			var q: float = flow[int(a[0]) * 2 + (0 if int(a[1]) > 0 else 1)]
			stops[int(a[0]) * 2 + (0 if int(a[1]) > 0 else 1)] = true
			(apps[c] as Array).append([int(a[0]), int(a[1]), float(a[2]), ph, q, int(n["id"])])
	for c in ctls.size():
		load_[c] = _load(apps[c], flow, split, edges, stops)
	for c in square:                              # ein Platz, ein Plan: die am stärksten belastete Stelle bestimmt ihn
		for o in square[c]:
			for ph in 2:
				load_[c][ph] = maxf(load_[c][ph], load_[o][ph])
	var links := _links(edges, apps, node_ctl, arr)
	# Aufeinander abgestimmte Ampeln brauchen denselben Umlauf: den längsten, den eine von ihnen verlangt
	var group := []
	var cycle := []
	for c in ctls.size():
		group.append(c)
		var y: float = load_[c][0] + load_[c][1]
		cycle.append(clampf(20.0 / (1.0 - minf(y, 0.8)), CYCLE_MIN, cycle_max) if (ctls[c] as Array).size() == 3 else 0.0)
	for c in square:
		for o in square[c]:
			group[o] = mini(group[o], group[c])
			cycle[o] = maxf(cycle[o], cycle[c])
	links.sort_custom(func(p, q): return p[0] > q[0])
	var tree := []                                # stärkste Verbindungen zuerst, ohne Ringe
	for k in links:
		var g0: int = group[k[1]]
		var g1: int = group[k[3]]
		if g0 == g1 or cycle[k[1]] == 0.0 or cycle[k[3]] == 0.0:
			continue
		tree.append(k)
		var m := maxf(cycle[g0], cycle[g1])
		for c in ctls.size():
			if group[c] == g1:
				group[c] = g0
			if group[c] == g0:
				cycle[c] = m
	for c in ctls.size():
		if cycle[c] == 0.0:
			continue
		var ctl: Array = ctls[c]
		var old := float(ctl[1]) + float(ctl[2]) + 2.0 * (YELLOW_T + ALLRED_T)
		var cyc := roundf(cycle[c])
		var free := cyc - 2.0 * (YELLOW_T + ALLRED_T)
		var y0: float = load_[c][0]
		var y1: float = load_[c][1]
		var g1 := WALK if y1 <= 0.0 else clampf(roundf(free * y1 / maxf(y0 + y1, 0.001)), GREEN_MIN, free - GREEN_MIN)
		ctl[0] = snappedf(float(ctl[0]) / old * cyc, 0.1)
		ctl[1] = free - g1
		ctl[2] = g1
	# Grüne Welle: vom stärksten Strang aus so versetzen, dass die Kolonne auf Grün trifft
	var done := {}
	for start in tree:
		if done.has(start[1]) or done.has(start[3]):
			continue
		done[start[1]] = true
		_together(ctls, square, start[1], done)
		var more := true
		while more:
			more = false
			for k in tree:
				var up: int = k[1]
				var dn: int = k[3]
				if done.has(up) == done.has(dn):
					continue
				var cu: Array = ctls[up]
				var cd: Array = ctls[dn]
				var cyc := float(cu[1]) + float(cu[2]) + 2.0 * (YELLOW_T + ALLRED_T)
				if done.has(up):
					cd[0] = snappedf(fposmod(_begin(cd, k[4]) - (_begin(cu, k[2]) - float(cu[0])) - float(k[5]), cyc), 0.1)
				else:
					cu[0] = snappedf(fposmod(_begin(cu, k[2]) - (_begin(cd, k[4]) - float(cd[0]) - float(k[5])), cyc), 0.1)
				_together(ctls, square, up if done.has(dn) else dn, done)
				done[up] = true
				done[dn] = true
				more = true
	for c in square:
		if not done.has(c):
			_together(ctls, square, c, done)
	_bare_masts(graph, heads, bare, arr)


## Alle Ampeln eines Platzes schalten im selben Takt wie Ampel c
static func _together(ctls: Array, square: Dictionary, c: int, done: Dictionary) -> void:
	for o in square.get(c, []):
		if o != c:
			ctls[o][0] = ctls[c][0]
			ctls[o][1] = ctls[c][1]
			ctls[o][2] = ctls[c][2]
		done[o] = true


## Große Plätze aus mehreren Teilknoten (Fahrbahnen im Kreis, siehe LaneNet.rings) wie eine einzige Anlage behandeln:
## Längs- und Querrichtung wechseln sich überall gleichzeitig ab. tools/junctions.py betrachtet jeden Teilknoten für sich. Dabei
## bekommen Linksabbieger manchmal zusammen mit dem Strom Grün, in den sie münden, und eine Zufahrt, deren Haltelinie auf der
## Kachelgrenze liegt, bleibt ganz ohne Signal. Beides wird hier in den Zufahrten und an den Masten berichtigt.
static func _squares(graph: Dictionary, heads: Array, bare: Dictionary) -> Dictionary:
	var edges: Array = graph["edges"]
	var ctls: Array = graph["ctls"]
	var ids := PackedInt32Array()
	for ei in edges.size():
		if LaneNet.ring_piece(edges[ei]):
			ids.append(ei)
	var by_id := {}
	for n in graph["nodes"]:
		by_id[int(n["id"])] = n
	var into := {}                                # Knoten -> ankommende Kanten
	for ei in edges.size():
		var e: Dictionary = edges[ei]
		if int(e["oneway"]) >= 0:
			_push(into, int(e["b"]), [ei])
		if int(e["oneway"]) <= 0:
			_push(into, int(e["a"]), [ei])
	var res := {}
	for ring in LaneNet.rings(edges, ids):
		var on := {}
		var inside := {}                          # alle Knoten des Rings
		for ei in ring:
			on[ei] = true
			inside[LaneNet.tail(edges[ei], true)] = true
			inside[LaneNet.tail(edges[ei], false)] = true
		# Zufahrten: ankommende Kanten an den Knoten des Rings, zurück bis zur Haltelinie
		var stops := []                           # [app-Eintrag, Knoten, liegt im Ring]
		var used := {}
		for ei in ring:
			var n := LaneNet.tail(edges[ei], false)
			for a in by_id.get(n, {}).get("app", []):
				if int(a[0]) == ei and int(a[5]) >= 0 and int(a[7]) >= 0 and (ctls[int(a[7])] as Array).size() == 3:
					stops.append([a, n, true])
			if used.has(n):
				continue
			used[n] = true
			for a in by_id.get(n, {}).get("app", []):
				if on.has(int(a[0])) or not String(edges[int(a[0])]["cls"]) in MAIN:
					continue
				if inside.has(int(edges[int(a[0])]["a"])) and inside.has(int(edges[int(a[0])]["b"])):
					continue                       # Querstück im Platz, keine Zufahrt
				var last: Array = a
				var at := n
				for step in 6:
					if int(last[5]) >= 0 or int(last[7]) < 0:
						break
					var e: Dictionary = edges[int(last[0])]
					var from := int(e["a"]) if int(last[1]) > 0 else int(e["b"])
					var nx: Array = []
					if (into.get(from, []) as Array).size() == 1:
						for b in by_id.get(from, {}).get("app", []):
							nx = b
					if nx.is_empty():
						break
					last = nx
					at = from
				if int(last[5]) >= 0 and int(last[7]) >= 0 and (ctls[int(last[7])] as Array).size() == 3:
					stops.append([last, at, false])
				elif int(a[5]) == -2 and int(a[7]) >= 0 and (ctls[int(a[7])] as Array).size() == 3:
					stops.append([a, n, false])        # Haltelinie fehlt: hier halten
		# Hauptachse: die Zufahrt mit dem höchsten Rang und den meisten Streifen
		var ref := 0.0
		var best := -1.0
		for s in stops:
			var e: Dictionary = edges[int(s[0][0])]
			var w := float(LaneNet.LANE_DAY.get(String(e["cls"]), 100.0)) * _lanes(e)
			if not s[2] and w > best:
				best = w
				ref = float(s[0][2])
		if best < 0.0:
			continue
		var all := {}
		for s in stops:
			all[int(s[0][7])] = true
		if all.size() < 2:
			continue                              # eine einzige Anlage ist schon in sich abgestimmt
		# Zwischen den Teilknoten ist zu wenig Platz zum Warten: Wer dort bei Rot hält, sperrt mit dem Heck die Kreuzung hinter sich.
		# Solche Haltelinien entfallen, der Mast bleibt (_bare_masts). Der Platz wird dann wie eine einzige Kreuzung geschaltet.
		var main_ctl := int(all.keys().min())
		var gate := {}                            # Zufahrten, an denen vor dem Platz gehalten wird
		for s in stops:
			if not s[2]:
				gate[int(s[0][0])] = true
		for s in stops:
			if s[2] and float(edges[int(s[0][0])]["len"]) < STORE_MIN and _fed(edges, s[0], gate, on, into, by_id):
				_drop_stop(edges[int(s[0][0])], s[0], heads, bare)
		for n in used:
			for a in by_id.get(n, {}).get("app", []):
				if all.has(int(a[7])):
					a[7] = main_ctl
		for s in stops:
			s[0][7] = main_ctl
		for h in heads:
			if all.has(int(h[5])):
				h[5] = main_ctl
		for s in stops:
			var a: Array = s[0]
			var ph := 0 if absf(cos(float(a[2]) - ref)) >= 0.7 else 1
			if int(a[5]) == -2 and s[2]:
				# Die Haltelinie ist entfallen, der Überweg dort aber nicht: Wer zu Fuß geht, wartet weiter auf seine Phase. Ohne sie
				# gälte er als Zebrastreifen, und die Wagen hielten mitten im Platz.
				a.resize(8)
				a.append(ph)
				continue
			if int(a[5]) == ph:
				continue
			_set_phase(edges[int(a[0])], a, ph, heads)
		res[main_ctl] = [main_ctl]
	return res


## Kommt jeder, der die innere Haltelinie a erreicht, vorher an einer Ampel desselben Platzes vorbei? Nur dann darf sie
## entfallen. Mündet davor eine Straße ohne Ampel ein, ist sie deren einzige.
static func _fed(edges: Array, a: Array, gate: Dictionary, on: Dictionary, into: Dictionary, by_id: Dictionary) -> bool:
	var e: Dictionary = edges[int(a[0])]
	var todo := [int(e["a"]) if int(a[1]) > 0 else int(e["b"])]
	var seen := {}
	while not todo.is_empty():
		var n: int = todo.pop_back()
		if seen.has(n):
			continue
		seen[n] = true
		if seen.size() > 24:
			return false
		var ins: Array = into.get(n, [])
		if ins.is_empty():
			return false                           # hier beginnt die Straße (Kachelrand): Zulauf unbekannt
		for q: Array in ins:
			var ei := int(q[0])
			if gate.has(ei) or not String(edges[ei]["cls"]) in MAIN:
				continue
			var stop := false                      # innere Haltelinie davor: Für ihren Zulauf gilt dieselbe Prüfung
			for b in by_id.get(n, {}).get("app", []):
				if int(b[0]) == ei and int(b[5]) >= 0 and on.has(ei):
					stop = true
			if stop:
				continue
			if not on.has(ei) and float(edges[ei]["len"]) >= STORE_MIN:
				return false
			todo.append(int(edges[ei]["a"]) if int(edges[ei]["b"]) == n else int(edges[ei]["b"]))
	return true


## Ampeleintrag, wie ihn die Fußgänger lesen: an entfallenen Haltelinien (_drop_stop) mit der Phase für ihren Überweg
static func for_walkers(a: Array) -> Array:
	if a.size() < 9:
		return a
	var b := a.duplicate()
	b[5] = a[8]
	return b


const STORE_MIN := 45.0                      # kürzere Stücke im Platz fassen keine zwei Wagen hintereinander vor der Linie


static func _drop_stop(e: Dictionary, a: Array, heads: Array, bare: Dictionary) -> void:
	var p: Array = e["pts"]
	var end: Array = p[p.size() - 1] if int(a[1]) > 0 else p[0]
	var d := Vector2.from_angle(float(a[2]))
	var at := Vector2(float(end[0]), float(end[1])) - d * float(a[6])
	for i in heads.size():
		var h: Array = heads[i]
		if int(h[5]) == int(a[7]) and Vector2(float(h[0]), float(h[1])).distance_to(at) < float(e["width"]) + 6.0 and absf(angle_difference(float(h[3]), atan2(d.x, d.y))) < 0.5:
			h[4] = BLINK
			_push(bare, i, a)
	a[5] = -2


# --- Masten ohne Haltelinie ------------------------------------------------------------------------------
# An den inneren Masten eines Platzes hält niemand mehr, sie stehen aber weiter im Bild. Mit der Phase ihrer Fahrtrichtung zeigten
# sie vier von zehn Wagen Rot, denn Abbieger erreichen sie in der Phase der Gegenrichtung. Deshalb zeigt jeder Grün, solange Wagen
# bei ihm ankommen, und sonst Rot. Bliebe er fast immer grün, blinkt er gelb.
const BLINK := -1              # Phase im Masteintrag: Gelbblinken (signal_lamp.gdshader)
const OWN := -2                # Phase im Masteintrag: Grün in Phase 0 seiner eigenen Steuerung
const BARE_FAST := 14.0        # m/s des ersten Wagens, der die Haltelinie vor dem Platz fliegend überquert
const BARE_SLOW := 5.0         # m/s des letzten, der dort bei Gelb angefahren ist
const BARE_REACH := 260.0      # weiter zurück (m) wird die letzte Haltelinie nicht gesucht


static func _bare_masts(graph: Dictionary, heads: Array, bare: Dictionary, arr: Dictionary) -> void:
	if bare.is_empty():
		return
	var ctls: Array = graph["ctls"]
	var stop := {}                                # Kante * 2 (+ 1 = Gegenrichtung) -> Eintrag ihrer Haltelinie
	for n in graph["nodes"]:
		for a in n.get("app", []):
			if int(a[5]) >= 0:
				stop[int(a[0]) * 2 + (0 if int(a[1]) > 0 else 1)] = a
	for i in bare:
		var h: Array = heads[i]
		var ctl: Array = ctls[int(h[5])]
		if ctl.size() != 3:
			continue
		var cyc := float(ctl[1]) + float(ctl[2]) + 2.0 * (YELLOW_T + ALLRED_T)
		var busy := PackedByteArray()             # je halbe Sekunde des Umlaufs: Kommt hier jemand vorbei?
		busy.resize(int(cyc * 2.0))
		var known := true
		for a in bare[i]:
			known = known and _arrivals(graph["edges"], arr, stop, a, ctl, busy)
		if not known or not busy.has(1):
			continue
		# längste Pause im Umlauf, auch über sein Ende hinweg
		var n := busy.size()
		var gap := 0
		var from := 0                             # hier endet sie, also beginnt das Grün
		var run := 0
		for k in n * 2:
			run = 0 if busy[k % n] == 1 else run + 1
			if run > gap:
				gap = run
				from = (k + 1) % n
		var green := cyc - float(gap) * 0.5
		var rest := cyc - green - 2.0 * (YELLOW_T + ALLRED_T)
		if rest < 1.0:
			continue
		h[4] = OWN
		h[5] = ctls.size()
		ctls.append([snappedf(fposmod(float(ctl[0]) - float(from) * 0.5, cyc), 0.1), green, rest])


## Trägt in busy ein, wann im Umlauf Wagen die entfallene Haltelinie a passieren: Von dort geht es zurück bis zu den Haltelinien, an
## denen sie losgefahren sind. false, wenn eine Hauptstraße ohne Ampel oder mit fremdem Umlauf mündet, dann kommen sie jederzeit.
static func _arrivals(edges: Array, arr: Dictionary, stop: Dictionary, a: Array, ctl: Array, busy: PackedByteArray) -> bool:
	var todo := [[int(a[0]), int(a[1]), float(edges[int(a[0])]["len"]) - float(a[6])]]
	var seen := {}
	while not todo.is_empty():
		var q: Array = todo.pop_front()
		var e: Dictionary = edges[q[0]]
		var ins: Array = arr.get(int(e["a"]) if q[1] > 0 else int(e["b"]), [])
		if ins.is_empty() or q[2] > BARE_REACH:
			return false
		for o in ins:
			var key := int(o[0]) * 2 + (0 if int(o[1]) > 0 else 1)
			if int(o[0]) == q[0] or seen.has(key) or not String(edges[int(o[0])]["cls"]) in MAIN:
				continue
			if absf(wrapf(_heading(e, q[1], false) - _heading(edges[int(o[0])], int(o[1]), true), -PI, PI)) > 2.6:
				continue                           # Kehrtwende
			seen[key] = true
			if not stop.has(key):
				todo.append([int(o[0]), int(o[1]), q[2] + float(edges[int(o[0])]["len"])])
				continue
			var b: Array = stop[key]
			var way: float = q[2] + float(b[6])
			if int(b[7]) != int(a[7]) or int(b[5]) > 1:
				return false
			var start := 0.0 if int(b[5]) == 0 else float(ctl[1]) + YELLOW_T + ALLRED_T
			var first := start + way / BARE_FAST
			var last := start + float(ctl[1 + int(b[5])]) + YELLOW_T + way / BARE_SLOW
			for k in range(floori(first * 2.0), mini(ceili(last * 2.0), floori(first * 2.0) + busy.size())):
				busy[k % busy.size()] = 1
	return true


## Phase einer Zufahrt ändern, am Mast an ihrer Haltelinie auch. Steht dort noch keiner, kommt einer dazu.
static func _set_phase(e: Dictionary, a: Array, ph: int, heads: Array) -> void:
	var p: Array = e["pts"]
	var end: Array = p[p.size() - 1] if int(a[1]) > 0 else p[0]
	var d := Vector2.from_angle(float(a[2]))
	var at := Vector2(float(end[0]), float(end[1])) - d * float(a[6])
	var found := false
	for h in heads:
		if int(h[4]) != BLINK and int(h[5]) == int(a[7]) and Vector2(float(h[0]), float(h[1])).distance_to(at) < float(e["width"]) + 6.0 and absf(angle_difference(float(h[3]), atan2(d.x, d.y))) < 0.6:
			h[4] = ph
			found = true
	if int(a[5]) < 0 and not found and not heads.is_empty():
		var q := at + Vector2(-d.y, d.x) * (float(e["width"]) * 0.5 + 0.9)
		heads.append([q.x, q.y, 0.0, atan2(d.x, d.y), ph, int(a[7])])
	a[5] = ph


## Kfz/h je Kante und Richtung (Kante * 2, + 1 = Gegenrichtung). Zwischen den Teilknoten eines Platzes sagt die Straßenklasse
## nichts über die Menge: Dort fährt nur, was die Zufahrten hineinbringen. Diese kurzen Stücke bekommen ihren Zulauf.
## split = Index -> [[Index dahinter, Anteil], ...]
static func _flows(edges: Array, arr: Dictionary, street: Dictionary, split: Dictionary) -> PackedFloat32Array:
	var q := PackedFloat32Array()
	q.resize(edges.size() * 2)
	var dep := {}                                 # Knoten -> abgehende [Kante, Richtung]
	for ei in edges.size():
		var e: Dictionary = edges[ei]
		var ow := int(e["oneway"])
		var f := LaneNet.day_flow(String(e["cls"]), String(e.get("name", "")), street[_street(e)]) * PEAK
		if ow >= 0:
			q[ei * 2] = f
			_push(dep, int(e["a"]), [ei, 1])
		if ow <= 0:
			q[ei * 2 + 1] = f
			_push(dep, int(e["b"]), [ei, -1])
	var feed := {}                                # kurzes Stück -> [[zulaufender Index, Anteil], ...]
	for n in arr:
		for i in arr[n]:
			if not String(edges[int(i[0])]["cls"]) in MAIN:
				continue
			var from := int(i[0]) * 2 + (0 if int(i[1]) > 0 else 1)
			var h := _heading(edges[int(i[0])], int(i[1]), true)
			var sum := 0.0
			var to := []
			for o in dep.get(n, []):
				if int(o[0]) == int(i[0]):
					continue
				var a := absf(wrapf(_heading(edges[int(o[0])], int(o[1]), false) - h, -PI, PI))
				var k := int(o[0]) * 2 + (0 if int(o[1]) > 0 else 1)
				var w := (3.0 if a < 0.6 else (1.0 if a < 2.0 else 0.45)) * q[k]
				sum += w
				to.append([k, w])
			for t in to:
				t[1] /= maxf(sum, 0.001)
				if _inner(edges[int(t[0]) >> 1]):
					_push(feed, int(t[0]), [from, t[1]])
			split[from] = to
	for it in 8:
		for k in feed:
			var s := 0.0
			for f in feed[k]:
				s += q[f[0]] * f[1]
			q[k] = s
	return q


## Kurzes Stück Einbahnfahrbahn zwischen zwei Teilknoten
static func _inner(e: Dictionary) -> bool:
	return float(e["len"]) <= INNER_MAX and int(e["oneway"]) != 0 and String(e["cls"]) in MAIN


## Auslastung der Phasen einer Anlage: Jede Zufahrt wird durch die Anlage verfolgt. Es zählt die engste Stelle, die ihr Strom
## durchfährt, zusammen mit allem, was in derselben Phase dort noch ankommt. Vier Streifen an der Haltelinie nützen nichts, wenn
## dahinter zwei weiterführen. stops = Indizes, an deren Ende die nächste Haltelinie liegt.
static func _load(app: Array, flow: PackedFloat32Array, split: Dictionary, edges: Array, stops: Dictionary) -> Array:
	var res := [0.0, 0.0]
	for ph in 2:
		var at := {}
		for a in app:
			if int(a[3]) != ph:
				continue
			var k := int(a[0]) * 2 + (0 if int(a[1]) > 0 else 1)
			var now := {k: flow[k]}
			for step in 5:
				var nx := {}
				for i in now:
					at[i] = float(at.get(i, 0.0)) + now[i]
					if step > 0 and (stops.has(i) or not _inner(edges[int(i) >> 1])):
						continue
					for t in split.get(i, []):
						nx[t[0]] = float(nx.get(t[0], 0.0)) + now[i] * t[1]
				now = nx
		for i in at:
			res[ph] = maxf(res[ph], at[i] / _lanes(edges[int(i) >> 1]) / SAT * TURN)
	return res


## Beginn der Phase im Umlauf (s)
static func _begin(ctl: Array, ph: int) -> float:
	return 0.0 if ph == 0 else float(ctl[1]) + YELLOW_T + ALLRED_T


static func _push(d: Dictionary, k: int, v: Array) -> void:
	(d.get_or_add(k, []) as Array).append(v)


static func _street(e: Dictionary) -> String:
	var nm := String(e.get("name", ""))
	return (nm + "|" + String(e["cls"])) if nm != "" else String(e["cls"]) + "|" + str(int(e.get("wid", 0)))


## Fahrstreifen je Richtung
static func _lanes(e: Dictionary) -> float:
	var n := maxf(float(e.get("lanes", 1)), 1.0)
	return n if int(e["oneway"]) != 0 else maxf(floorf(n * 0.5), 1.0)


## Fahrtrichtung am Anfang bzw. Ende einer Kante
static func _heading(e: Dictionary, d: int, at_end: bool) -> float:
	var p: Array = e["pts"]
	var i := p.size() - 2 if at_end == (d > 0) else 0
	var v := Vector2(float(p[i + 1][0]) - float(p[i][0]), float(p[i + 1][1]) - float(p[i][1])) * float(d)
	return v.angle()


## Welche Ampel liegt vor welcher? [Gewicht, obere Ampel, ihre Phase, untere Ampel, ihre Phase, Fahrzeit s]
static func _links(edges: Array, apps: Array, node_ctl: Dictionary, arr: Dictionary) -> Array:
	var res := []
	for c in apps.size():
		for a in apps[c]:
			var ei: int = a[0]
			var d: int = a[1]
			var dist := 0.0
			var secs := 0.0
			for step in 14:
				var e: Dictionary = edges[ei]
				dist += float(e["len"])
				secs += float(e["len"]) / clampf(float(e["speed"]) / 3.6 * 0.85, 6.0, 13.0)
				if dist > LINK_MAX:
					break
				var from := int(e["a"]) if d > 0 else int(e["b"])
				var h := _heading(e, d, false)
				var up := int(node_ctl.get(from, -1))
				if up >= 0 and up != c:
					var ph := -1
					var best := 0.6
					for o in apps[up]:
						var co := cos(float(o[2]) - h)
						if co > best:
							best = co
							ph = o[3]
					if ph >= 0:
						# zwei Sekunden früher Grün, damit die Wartenden schon rollen, wenn die Kolonne ankommt
						res.append([float(a[4]) / (dist + 60.0), up, ph, c, a[3], maxf(secs - 2.0, 0.0)])
					break
				var nx := -1
				var nd := 1
				var bc := 0.7
				for q in arr.get(from, []):
					if int(q[0]) == ei:
						continue
					var co := cos(_heading(edges[int(q[0])], int(q[1]), true) - h)
					if co > bc:
						bc = co
						nx = q[0]
						nd = q[1]
				if nx < 0:
					break
				ei = nx
				d = nd
	return res
