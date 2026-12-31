class_name LaneNet
extends RefCounted
## Fahrstreifennetz über dem Straßengraphen (Traffic.nodes/edges). Jeder Fahrstreifen und jede Fahrlinie durch einen
## Knoten („Verbindung“) ist eine eigene Bahn mit geglättetem Verlauf. Nahe Fahrzeuge (AICar) und der Verkehrsfluss in
## der Ferne (TrafficFlow) fahren auf denselben Bahnen, deshalb ist der Übergang zwischen beiden nicht zu sehen.
## Bahnen entstehen erst, wenn die Umgebung befahren wird (ensure_edge/ensure_node). Nur ein Thread darf hier zugleich
## arbeiten: TrafficFlow rechnet im Hintergrund, der Hauptthread greift nur zwischen zwei Rechenschritten zu.
##
## Gerichtete Kante de = Kantenindex * 2 + (0 in Wegrichtung, 1 dagegen). Fahrstreifen zählen von rechts (0).

const NO_CAR := {"footway": true, "path": true, "pedestrian": true, "cycleway": true, "steps": true, "track": true, "busway": true}
## Für den KI-Verkehr gesperrt (Mitte zwischen Anfang und Ende der Kante). Georgentor: Die Schloßstraße endet im Graphen
## mitten in der Durchfahrt, dort würde sonst gewendet. In Wirklichkeit ist sie Fußgängerbereich. Der Spieler darf durch.
## Nossener Brücke: Die Nordfahrbahn ist abgesperrt. Ihre beiden Kartenstücke (Wege 761027076 und 220181634) haben keinen
## Zufluss mehr, als Anfang einer Straße würden dort aber Wagen eingesetzt, mitten auf dem gesperrten Überbau.
const CLOSED := [Vector2(534.0, -250.0), Vector2(-1583.1, 981.0), Vector2(-1609.7, 961.7)]
## Nossener Brücke, Westende: Beide Richtungen teilen sich die Südfahrbahn. Die Mittellinien der Karte liegen dort so dicht, dass
## sich die Streifen beider Richtungen überdeckten, und der rechte Streifen lief bis auf 1,3 m an den Bord heran (halber Bus:
## 1,28 m). Deshalb rückt jeder Streifen auf seinen Platz zwischen Bord und Mittelwand. Gemessen wird entlang der Brückenachse
## (u, nach Osten) ab MOVED_AT: Vector2(u, Meter nach Norden), dazwischen weich, außerhalb der Liste gilt der letzte Wert.
const MOVED_AT := Vector2(-1415.0, 1111.0)
const MOVED_AX := Vector2(0.8355, 0.5494)
const MOVED := {
	"ost_rechts": [Vector2(-228, 0.0), Vector2(-202, 0.25), Vector2(-194, 0.42), Vector2(-184, 0.32), Vector2(-172, 0.36), Vector2(-160, 0.32), Vector2(-154, 0.2), Vector2(-150, -0.09)],
	"ost_mitte": [Vector2(-236, 0.0), Vector2(-214, -0.5), Vector2(-202, -0.1), Vector2(-190, 0.4), Vector2(-178, 0.2), Vector2(-160, 0.25), Vector2(-154, -0.08), Vector2(-150, -0.6)],
	"ost_links": [Vector2(-236, 0.0), Vector2(-214, -0.6), Vector2(-202, -0.12), Vector2(-190, 0.42), Vector2(-178, 0.15), Vector2(-160, 0.25), Vector2(-154, -0.42), Vector2(-150, -1.0)],
	"west": [Vector2(-163, 2.95), Vector2(-158, 3.46), Vector2(-147, 1.7), Vector2(-142, 0.95), Vector2(-136, 0.35), Vector2(-126, 0.0)],
	"west_links": [Vector2(-236, 0.0), Vector2(-214, 0.4), Vector2(-202, 0.28), Vector2(-190, 0.5), Vector2(-184, 1.1), Vector2(-177, 1.7)],
	"west_rechts": [Vector2(-236, 0.0), Vector2(-214, 0.4), Vector2(-202, 0.05), Vector2(-190, 0.1), Vector2(-184, 0.52), Vector2(-177, 0.95)],
}
## Für breite Fahrzeuge ist es dort trotzdem eng, die drei Streifen nach Osten liegen am Ende nur 2,5 m auseinander. Weg-ID ->
## 1 Zulauf: breite Fahrzeuge ordnen sich rechts ein, 2 dazu fahren nie zwei breite nebeneinander, 3 nur noch das (zum
## Wechseln reicht der Platz nicht mehr)
const TIGHT := {237765614: 1, 4074430: 1, 156762127: 1, 28580587: 2, 156762124: 3, 764626358: 3}
## Weg-ID (gegen die Wegrichtung negativ) -> Zeile aus MOVED je Fahrstreifen, von rechts gezählt
const MOVED_WAYS := {
	237765614: ["ost_rechts"], 28580587: ["ost_rechts", "ost_mitte", "ost_links"], 156762124: ["ost_rechts", "ost_mitte", "ost_links"],
	156762127: ["ost_mitte", "ost_links"], 156762133: ["west_rechts", "west_links"],
	1534972519: ["west"], -764626358: ["west"], -1351830917: ["west"],
}
## Vorrang aus junctions.py (0 gleichrangig, 1 wartepflichtig, 2 Vorfahrt) -> Rang
const LVL := [2, 1, 3]
## Kfz je Fahrstreifen und Werktag. Belegt: A 4 Dresden-Nord 103 293 Kfz/24 h auf sechs Streifen (Zählstelle, 2019),
## Waldschlößchenbrücke 35 500 auf vier (TU Dresden, September 2014), Käthe-Kollwitz-Ufer 18 990 auf zwei bis vier (2014),
## Mittel der 41 Dresdner Pegelzählstellen rund 23 000 je Querschnitt (2019). Nebenstraßen und Rampen: Annahmen.
const LANE_DAY := {"motorway": 17200.0, "trunk": 12000.0, "primary": 7500.0, "secondary": 7000.0, "tertiary": 3200.0,
	"motorway_link": 6500.0, "trunk_link": 5000.0, "primary_link": 4000.0, "secondary_link": 3200.0, "tertiary_link": 1800.0,
	"unclassified": 1100.0, "residential": 350.0, "living_street": 70.0, "service": 25.0}
## Reisegeschwindigkeit einschließlich Halten (m/s), für die Dichte = Verkehrsstärke / Geschwindigkeit. Belegt: Straßenzug
## Waldschlößchenbrücke 31,3 km/h im Normalverkehr, 28,3 km/h zur Spitze (TU Dresden 2014), A 4 Tempolimit 100.
const V_EFF := {"motorway": 27.0, "trunk": 19.0, "primary": 8.0, "secondary": 8.0, "tertiary": 7.5, "motorway_link": 14.0,
	"trunk_link": 12.0, "primary_link": 7.5, "secondary_link": 7.5, "tertiary_link": 6.5, "unclassified": 7.0, "residential": 6.0,
	"living_street": 2.2, "service": 2.8}
## Gezählte oder von der Stadt berechnete Querschnitte (Kfz/24 h, beide Richtungen zusammen). Die ab Köpckestraße stammen aus der
## Verkehrsplanerischen Untersuchung der Landeshauptstadt (Stand 2023, Nullfall mit vier Streifen wie im Bestand).
const COUNTED := {"Waldschlößchenbrücke": 35500.0, "Käthe-Kollwitz-Ufer": 18990.0, "Stauffenbergallee": 29700.0,
	"Fetscherstraße": 29700.0, "Marienbrücke": 32000.0, "Flügelwegbrücke": 36000.0, "Albertbrücke": 30000.0,
	"Köpckestraße": 26800.0, "Antonstraße": 16100.0, "Albertstraße": 17600.0, "Hansastraße": 29900.0,
	"Wigardstraße": 12000.0, "Hainstraße": 20000.0, "Hoyerswerdaer Straße": 5000.0, "Glacisstraße": 2600.0}
## Bewusst gesenkt (Kfz/24 h, beide Richtungen): Die Straßen am Pirnaischen Platz und am Georgplatz trügen nach ihrer Klasse 28.000
## bis 30.000. In der Netzprobe wuchsen damit nach fünf Minuten die Schlangen, bis zum 1,3-Fachen der Werte hier blieb der Verkehr
## im Fluss. Der Abstand ist für Fußgänger, Bahnen und Busse, die in der Probe fehlen.
const EASED := {"St. Petersburger Straße": 16000.0, "Grunaer Straße": 14000.0, "Pirnaischer Platz": 15000.0, "Georgplatz": 16000.0}

const REL_FREE := 0                          # keine Regel: Räumen abwarten, sonst wer zuerst kommt
const REL_YIELD := 1                         # die andere hat Vorrang
const REL_PRIO := 2                          # diese hat Vorrang
const REL_ONC := 4                           # Gegenverkehr
const CELL := 40.0

enum Move { STRAIGHT, LEFT, RIGHT, UTURN }

var nodes: Array = []
var edges: Array = []
var inc: Array[PackedInt32Array] = []        # je Knoten: gerichtete Kanten, die geometrisch von ihm wegführen
var de_lane := PackedInt32Array()            # erste Bahn je gerichteter Kante (-1 = noch nicht gebaut)
var de_n := PackedInt32Array()               # Zahl der Fahrstreifen
var de_q := PackedFloat32Array()             # Kfz/Tag in dieser Richtung (-1 = noch nicht bestimmt)
var de_ok := PackedByteArray()               # 1 = für Kfz befahrbar
var node_ok := PackedByteArray()             # 1 = Verbindungen gebaut
var _street := {}                            # Straße|Klasse -> [Summe Länge*Streifen je Richtung, Summe Länge]

# Bahnen
var pts: Array[PackedVector3Array] = []
var cum: Array[PackedFloat32Array] = []
var len_ := PackedFloat32Array()
var l_de := PackedInt32Array()               # gerichtete Kante, -1 = Verbindung
var l_k := PackedInt32Array()                # Fahrstreifen von rechts (Verbindung: Abbiegeart Move)
var l_v := PackedFloat32Array()              # Tempolimit m/s
var l_node := PackedInt32Array()             # Knoten am Ende bzw. Knoten der Verbindung
var l_stop := PackedFloat32Array()           # Haltelinie auf dem Streifen (m)
var l_ph := PackedInt32Array()               # Ampelphase, -1 keine Ampel, -2 innerhalb einer Ampelgruppe
var l_ctl: Array = []                        # Ampelumlauf (Array) oder null
var l_grp := PackedInt32Array()              # Nummer der Ampelanlage (-1 keine)
var _grp_id := {}
var l_lvl := PackedInt32Array()              # Rang der Zufahrt
var l_sign := PackedInt32Array()             # 2 = Stoppschild
var l_w := PackedFloat32Array()              # Breite des Streifens
var l_tight := PackedByteArray()             # Engstelle für breite Fahrzeuge, Stufe aus TIGHT
var l_mw := PackedByteArray()                # 1 = Hauptfahrbahn einer Autobahn, 2 = Rampe, 0 = alles andere
var l_lim := PackedInt32Array()              # dort: Tempolimit km/h, 0 unbegrenzt, -1 Wechselzeichen, -2 Rampe ohne Schild
var l_grade := PackedFloat32Array()          # mittlere Steigung in Fahrtrichtung (0,04 = 4 %), nur Autobahn
var l_end := PackedByteArray()               # 1 = endet hier und mündet nach links, 2 = nach rechts
var l_fwd := PackedInt32Array()              # Autobahn: Verbindung, auf der dieser Streifen weitergeht (-2 noch unbekannt)
var vba_l := PackedInt32Array()              # Bahnen unter Wechselverkehrszeichen
var vba := 120                               # was sie gerade anzeigen (0 = nichts)
var l_al := PackedByteArray()                # 1 = Gasse, die Gegenrichtung fährt auf derselben Linie (Alleys)
var l_all := PackedFloat32Array()            # Länge der ganzen Kante, davon fehlt der Bahn am Anfang l_from
var l_from := PackedFloat32Array()
var l_hold: Array[PackedFloat32Array] = []   # Haltepunkte in Lücken am rechten Rand, dazu der Versatz dorthin
var l_hold_y := PackedFloat32Array()
var tight_l := PackedInt32Array()            # alle Bahnen ab Stufe 2
var l_slow: Array[PackedFloat32Array] = []   # enge Stellen: [s, Radius, s, Radius, ...]
var l_next: Array[PackedInt32Array] = []     # Verbindungen, die am Ende beginnen
var l_prev: Array[PackedInt32Array] = []     # Verbindungen, die hier münden
var l_left := PackedInt32Array()             # Nachbarstreifen links/rechts gleicher Richtung (-1 keiner)
var l_right := PackedInt32Array()
# nur Verbindungen
var c_from := PackedInt32Array()
var c_to := PackedInt32Array()
var c_rel: Array[PackedInt32Array] = []      # kreuzende Verbindungen
var c_rel_k: Array[PackedByteArray] = []     # dazu die Regel: REL_FREE, REL_YIELD oder REL_PRIO, plus REL_ONC bei Gegenverkehr
var c_rel_a: Array[PackedFloat32Array] = []  # Anfang des gemeinsamen Bereichs auf dieser Bahn (m)
var c_rel_a2: Array[PackedFloat32Array] = [] # Ende auf dieser Bahn
var c_rel_b: Array[PackedFloat32Array] = []  # Anfang auf der anderen Bahn
var c_rel_b2: Array[PackedFloat32Array] = [] # Ende auf der anderen Bahn
var l_box: Array[Rect2] = []                 # Umriss jeder Bahn
var c_merge: Array[PackedInt32Array] = []    # laufen in denselben Streifen (Reißverschluss)
var c_open := PackedByteArray()              # 1 = kreuzungsfreie Verbindung (Straße geht nur weiter)
var c_hold := PackedFloat32Array()           # Wartepunkt der Linksabbieger in der Kreuzung (m), sonst -1
var c_jr := PackedFloat32Array()
# Abbiegeanteile je gerichteter Kante: [Ziel-de, kumulierter Anteil, ...]
var turn_to: Array[PackedInt32Array] = []
var turn_p: Array[PackedFloat32Array] = []


## Neue Knoten und Kanten übernehmen (Traffic.add_graph hat nodes/edges ergänzt). Bereits gebaute Bahnen bleiben gültig;
## Knoten, an denen Kanten dazukamen (Kachelgrenze), werden neu verbunden.
func grow(all_nodes: Array, all_edges: Array, first_edge: int) -> void:
	nodes = all_nodes
	edges = all_edges
	while inc.size() < nodes.size():
		inc.append(PackedInt32Array())
	node_ok.resize(nodes.size())
	var n0 := first_edge * 2
	# Was am Rand der bisherigen Kacheln wie eine Sackgasse aussah, kann mit der neuen weitergehen
	var ends := PackedInt32Array()
	for d in _dead:
		if _dead[d]:
			ends.append(d)
	for d in _trap:
		if _trap[d] and not ends.has(d):
			ends.append(d)
	_dead.clear()
	_trap.clear()
	_trap_wide.clear()
	_cross.clear()
	de_lane.resize(edges.size() * 2)
	de_n.resize(edges.size() * 2)
	de_q.resize(edges.size() * 2)
	de_ok.resize(edges.size() * 2)
	turn_to.resize(edges.size() * 2)
	turn_p.resize(edges.size() * 2)
	for i in range(n0, edges.size() * 2):
		de_lane[i] = -1
	de_q.fill(-1.0)                             # von einer Straße ist jetzt vielleicht mehr zu sehen
	for ei in range(first_edge, edges.size()):
		var e: Dictionary = edges[ei]
		var a := int(e["a"])
		var b := int(e["b"])
		var la := inc[a]
		la.append(ei * 2)
		inc[a] = la
		var lb := inc[b]
		lb.append(ei * 2 + 1)
		inc[b] = lb
		for n in [a, b]:
			if node_ok[n] == 1:
				_unbuild_node(n)
		var ow := int(e["oneway"])
		var car := not NO_CAR.has(String(e["cls"])) and not bool(e.get("bus", false)) and float(e["len"]) > 0.3      # 0,5 m kommen mitten in Straßen vor
		if car:
			car = not closed(e)
		var narrow := is_narrow(e)
		var one := narrow and not is_alley(e)          # schmale Zufahrten nur in einer Richtung, dort wartet niemand auf Gegenverkehr
		de_ok[ei * 2] = 1 if car and ow >= 0 and (not one or ei % 2 == 0) else 0
		de_ok[ei * 2 + 1] = 1 if car and ow <= 0 and (not one or ei % 2 == 1) else 0
		var key := _street_key(e)
		if not _street.has(key):
			_street[key] = {}
		var nl := float(maxi(int(e["lanes"]), 1)) if ow != 0 else maxf(float(int(e["lanes"])) * 0.5, 0.5 if narrow else 1.0)
		_street[key][nl] = float(_street[key].get(nl, 0.0)) + float(e["len"])
	# Ohne das blieben die Abbiegeanteile von damals stehen: In eine Hauptstraße, die beim Aufbau des Knotens noch am
	# Kachelrand endete, böge für den Rest des Spiels niemand mehr ab, und die übrigen Ausfahrten liefen über.
	var again := {}
	for d in ends:
		if not _dead_end(d) and not no_way_out(d):
			again[dir_node(d ^ 1)] = true
	for n in again:
		if node_ok[n] == 1:
			_turns_of(n)
	_find_squares(first_edge)


## Für Fahrzeuge gesperrt? "zu" setzt RoadFix, etwa an Stichstraßen vor einem Parkdeck, das es im Spiel nicht gibt
static func closed(e: Dictionary) -> bool:
	if e.get("zu", false):
		return true
	var p0: Array = e["pts"][0]
	var p1: Array = e["pts"][-1]
	var m := Vector2(float(p0[0]) + float(p1[0]), float(p0[1]) + float(p1[1])) * 0.5
	for q in CLOSED:
		if m.distance_to(q) < 4.0:
			return true
	return false


# --- Große Plätze -------------------------------------------------------------------------------------------------
# Führen kurze Einbahnstücke im Kreis um einen Platz, kann sich der Kreis füllen, bis jeder auf jeden wartet. Das löst keine
# Vorfahrtregel mehr auf. Deshalb bekommt jeder solche Platz eine Höchstzahl an Fahrzeugen, wer darüber hinaus kommt, wartet davor.
const SQUARE_EDGE := 60.0                    # längere Stücke haben genug eigenen Stauraum
const SQUARE_MIN := 60.0                     # kleinere Kreuzungen (Fahrzeuge) hält schon die Einfahrregel frei
var e_square := PackedInt32Array()           # Kante -> Platz, -1 = keiner
var square_room := PackedInt32Array()        # Platz -> Fahrzeuge, die darauf passen
var _short := PackedInt32Array()


func _find_squares(first_edge: int) -> void:
	for ei in range(first_edge, edges.size()):
		if ring_piece(edges[ei]):
			_short.append(ei)
	e_square.resize(edges.size())
	e_square.fill(-1)
	square_room = PackedInt32Array()
	for r in rings(edges, _short):
		for x in r:
			e_square[x] = square_room.size()
		square_room.append(int(ring_room(edges, r)))


## Kurze Einbahnstücke, die zusammen im Kreis um einen Platz führen: je Platz die Liste seiner Kanten
static func rings(edges: Array, ids: PackedInt32Array) -> Array:
	# Alles wegnehmen, was nicht auf einem Kreis liegt
	var into := {}
	var out := {}
	for ei in ids:
		into[tail(edges[ei], false)] = int(into.get(tail(edges[ei], false), 0)) + 1
		out[tail(edges[ei], true)] = int(out.get(tail(edges[ei], true), 0)) + 1
	var left := Array(ids)
	while true:
		var keep := []
		for ei in left:
			var a := tail(edges[ei], true)
			var b := tail(edges[ei], false)
			if int(into.get(a, 0)) > 0 and int(out.get(b, 0)) > 0:
				keep.append(ei)
			else:
				into[b] -= 1
				out[a] -= 1
		if keep.size() == left.size():
			break
		left = keep
	# Was zusammenhängt, ist ein Platz
	var at := {}                                  # Knoten -> Kanten
	for ei in left:
		for n in [tail(edges[ei], true), tail(edges[ei], false)]:
			(at.get_or_add(n, []) as Array).append(ei)
	var seen := {}
	var res := []
	for ei in left:
		if seen.has(ei):
			continue
		seen[ei] = true
		var todo := [ei]
		var all := []
		while not todo.is_empty():
			var x: int = todo.pop_back()
			all.append(x)
			for n in [tail(edges[x], true), tail(edges[x], false)]:
				for y in at[n]:
					if not seen.has(y):
						seen[y] = true
						todo.append(y)
		if ring_room(edges, all) >= SQUARE_MIN:
			res.append(all)
	return res


## Fahrzeuge, die auf diese Kanten passen
static func ring_room(edges: Array, ids: Array) -> float:
	var r := 0.0
	for x in ids:
		r += float(edges[x]["len"]) * float(maxi(int(edges[x]["lanes"]), 1)) / 7.0
	return r


static func ring_piece(e: Dictionary) -> bool:
	return int(e["oneway"]) != 0 and float(e["len"]) <= SQUARE_EDGE and String(e["cls"]) in SignalCtl.MAIN and not bool(e.get("bus", false))


## Anfangs- oder Endknoten einer Einbahnkante in Fahrtrichtung
static func tail(e: Dictionary, start: bool) -> int:
	return int(e["a"]) if (int(e["oneway"]) > 0) == start else int(e["b"])


## Platz, zu dem Bahn l gehört (-1 keiner). Verbindungen zählen mit, sobald eines ihrer Enden darauf liegt.
func square_of(l: int) -> int:
	if e_square.is_empty() or square_room.is_empty():
		return -1
	if l_de[l] >= 0:
		return e_square[l_de[l] >> 1]
	return maxi(e_square[l_de[c_from[l]] >> 1], e_square[l_de[c_to[l]] >> 1])


## Wege über einen Platz: Wer hineinfährt, kennt seine Ausfahrt und nimmt den kürzesten Weg dorthin. Würde an jedem Abzweig neu
## gewürfelt, kreisten viele Wagen und füllten den Platz. Ergebnis: [[Anteil aufsummiert, Kanten nach de], ...], leer = kein Platz.
var _cross := {}


func cross(de: int) -> Array:
	if e_square.is_empty():
		return []
	if _cross.has(de):
		return _cross[de]
	var res := []
	ensure_node(dir_node(de))
	var inside := e_square[de >> 1] >= 0
	for t in turn_to[de]:
		inside = inside or e_square[t >> 1] >= 0
	if inside:
		var from := -_away(de ^ 1)
		var dist := {de: 0.0}
		var prev := {}
		var open := [de]
		var outs := []
		while not open.is_empty():
			var bi := 0
			for q in open.size():
				if dist[open[q]] < dist[open[bi]]:
					bi = q
			var d: int = open.pop_at(bi)
			ensure_node(dir_node(d))
			for t in turn_to[d]:
				var g: float = dist[d] + float(edges[t >> 1]["len"])
				if dist.has(t):
					if g < dist[t] and open.has(t):
						dist[t] = g
						prev[t] = d
					continue
				dist[t] = g
				prev[t] = d
				if e_square[t >> 1] >= 0:
					open.append(t)
				else:
					outs.append(t)
		var acc := 0.0
		for strict in 2:                           # erst ohne Wenden; gibt es nur die eine Ausfahrt, dann eben die
			for t in outs:
				var a := absf(from.angle_to(_away(t)))
				if a > 2.5 and strict == 0 or no_way_out(t):
					continue
				acc += (3.0 if a < 0.6 else (1.0 if a < 2.0 else 0.45)) * (minf(flow_day(t) * 0.3, 60.0) if _dead_end(t) else maxf(flow_day(t), 1.0))
				var way := PackedInt32Array()
				var d: int = t
				while d != de:
					way.append(d)
					d = prev[d]
				way.reverse()
				res.append([acc, way])
			if not res.is_empty():
				break
	_cross[de] = res
	return res


static func _street_key(e: Dictionary) -> String:
	var nm := String(e.get("name", ""))
	return (nm + "|" + String(e["cls"])) if nm != "" else String(e["cls"]) + "|" + str(int(e.get("wid", 0)))


static func is_narrow(e: Dictionary) -> bool:
	return LaneLayout.alley(e)


## Enge Straße, in der sich beide Richtungen abwechseln
static func is_alley(e: Dictionary) -> bool:
	return LaneLayout.alley(e) and String(e["cls"]) != "service"


## Durchgehende Streifen je Richtung: der Querschnitt, den der Straßenzug auf halber Länge hat. Ein Mittelwert zählte die
## Aufweitungen vor den Ampeln mit. Liegt in einer Kachel nur das letzte Stück vor einem Platz, wären das fast alle Streifen.
static func through_lanes(h: Dictionary) -> float:
	var ks := h.keys()
	ks.sort()
	var sum := 0.0
	for k in ks:
		sum += h[k]
	var acc := 0.0
	for k in ks:
		acc += h[k]
		if acc >= sum * 0.5:
			return float(k)
	return 1.0


## Kfz am Werktag in einer Richtung, h = Länge je Streifenzahl des Straßenzugs
static func day_flow(cls: String, nm: String, h: Dictionary) -> float:
	if COUNTED.has(nm) and cls in ["primary", "secondary", "tertiary"]:
		return float(COUNTED[nm]) * 0.5
	if EASED.has(nm) and cls in ["primary", "secondary"]:
		return float(EASED[nm]) * 0.5
	return float(LANE_DAY.get(cls, 100.0)) * through_lanes(h)


## Verkehrsstärke in Fahrtrichtung (Kfz/Tag). Streifen vor Ampeln aufgeweiteter Straßen zählen nicht einzeln, sonst entstünde
## und verschwände Verkehr an jeder Aufweitung.
func flow_day(de: int) -> float:
	if de_q[de] >= 0.0:
		return de_q[de]
	var e: Dictionary = edges[de >> 1]
	var cls := String(e["cls"])
	var nm := String(e.get("name", ""))
	var q := day_flow(cls, nm, _street[_street_key(e)])
	if cls == "motorway":
		var dtv := AutobahnTempo.per_day(int(e.get("wid", 0)))
		# Menge nach Abschnitt statt nach Streifen: Zusatzstreifen bringen keinen Verkehr mit. Ohne Wegnummer sind nur die Tunnel der A 17
		q = (dtv if dtv > 0.0 else 45000.0) * 0.5
	if not COUNTED.has(nm) and int(e["oneway"]) != 0 and cls in ["residential", "unclassified", "tertiary", "living_street", "service"]:
		q *= 1.3                                # Einbahnstraße: ein Streifen trägt mehr als eine Richtung der Zweirichtungsstraße
	de_q[de] = q
	return q


func dir_node(de: int) -> int:
	var e: Dictionary = edges[de >> 1]
	return int(e["b"]) if de & 1 == 0 else int(e["a"])


func start_node(de: int) -> int:
	var e: Dictionary = edges[de >> 1]
	return int(e["a"]) if de & 1 == 0 else int(e["b"])


# --- Geometrie -------------------------------------------------------------------------------------------
## Mitten der Fahrstreifen (Versatz nach rechts von der Wegachse in Fahrtrichtung), ab dem rechten Streifen. Die Aufteilung
## steht in LaneLayout, dieselbe wie für die Markierung.
func lane_offsets(e: Dictionary, dir: int) -> PackedFloat32Array:
	return LaneLayout.centers(e, dir)


func _seq(de: int) -> PackedVector3Array:
	var src: Array = edges[de >> 1]["pts"]
	var r := PackedVector3Array()
	r.resize(src.size())
	var n := src.size()
	for i in n:
		var p: Array = src[i] if de & 1 == 0 else src[n - 1 - i]
		r[i] = Vector3(p[0], p[2], p[1])
	if n > 3 and edges[de >> 1].has("ab"):
		# Die gemessenen Achsen springen am Knoten manchmal um einen halben Meter zur Seite. Als Stützpunkt ergäbe das einen Haken
		if _hook(r[0], r[1], r[2]):
			r.remove_at(1)
		var m := r.size()
		if m > 3 and _hook(r[m - 1], r[m - 2], r[m - 3]):
			r.remove_at(m - 2)
	return r


static func _hook(a: Vector3, b: Vector3, c: Vector3) -> bool:
	var u := Vector2(b.x - a.x, b.z - a.z)
	return u.length() < 2.0 and absf(u.angle_to(Vector2(c.x - b.x, c.z - b.z))) > 0.4


## Seitliche Lage des Kantenanfangs gd am Knoten n, quer zur Fahrtrichtung tv (rechts positiv). In den Kartendaten 0, dort beginnen alle
## Kanten im Knoten. Gemessene Autobahnachsen (autobahn.gd) liegen dort, wo die Fahrbahn wirklich ist.
func _side_at(n: int, gd: int, tv: Vector2) -> float:
	if not edges[gd >> 1].has("ab"):
		return 0.0
	var src: Array = edges[gd >> 1]["pts"]
	var p: Array = src[0] if gd & 1 == 0 else src[src.size() - 1]
	var o: Array = nodes[n]["pos"]
	return (float(p[0]) - float(o[0])) * -tv.y + (float(p[1]) - float(o[o.size() - 1])) * tv.x


## Lage der Fahrstreifen von de am Knoten n, von rechts gezählt
func _places(n: int, de: int, into: bool, tv: Vector2) -> PackedFloat32Array:
	var r := lane_offsets(edges[de >> 1], 1 if de & 1 == 0 else -1).duplicate()
	var s := _side_at(n, de ^ 1 if into else de, tv)
	for k in r.size():
		r[k] += s
	return r


## Kommt (geht) der zusätzliche Streifen links dazu (weg)? di führt auf den Knoten n zu, do_ davon weg
func _grows_left(n: int, di: int, do_: int) -> bool:
	if edges[di >> 1].has("ab") and edges[do_ >> 1].has("ab"):
		var tv := _away(do_)
		var a := _places(n, di, true, tv)
		var b := _places(n, do_, false, tv)
		return absf(a[0] - b[0]) + 0.3 < absf(a[a.size() - 1] - b[b.size() - 1])
	var more := di if lane_offsets(edges[di >> 1], 1).size() > lane_offsets(edges[do_ >> 1], 1).size() else do_
	return AutobahnTempo.extra_left(int(edges[more >> 1].get("wid", 0)))


static func _offset(seq: PackedVector3Array, off: float) -> PackedVector3Array:
	var n := seq.size()
	var r := PackedVector3Array()
	r.resize(n)
	var d0 := Vector2.ZERO
	for i in n:
		var d1 := d0
		if i < n - 1:
			d1 = Vector2(seq[i + 1].x - seq[i].x, seq[i + 1].z - seq[i].z)
			d1 = d1.normalized() if d1.length_squared() > 0.0001 else d0
		if i == 0:
			d0 = d1
		var t := d0 + d1
		t = t.normalized() if t.length_squared() > 0.01 else d1
		var c := maxf(t.dot(d1), 0.6)            # Gehrung, bei spitzen Knicken begrenzt
		r[i] = Vector3(seq[i].x - t.y * off / c, seq[i].y, seq[i].z + t.x * off / c)
		d0 = d1
	return r


## Knicke der Kartendaten ausrunden (quadratische Bögen, Radius nach Möglichkeit 14 m)
static func _round(p: PackedVector3Array) -> PackedVector3Array:
	var n := p.size()
	if n < 3:
		return p
	var r := PackedVector3Array()
	r.append(p[0])
	for i in range(1, n - 1):
		var u := p[i] - p[i - 1]
		var v := p[i + 1] - p[i]
		var lu := Vector2(u.x, u.z).length()
		var lv := Vector2(v.x, v.z).length()
		if lu < 0.05 or lv < 0.05:
			continue
		var th := absf(Vector2(u.x, u.z).angle_to(Vector2(v.x, v.z)))
		if th < 0.05:
			r.append(p[i])
			continue
		var cut := minf(14.0 * tan(minf(th, 2.6) * 0.5) + 0.4, minf(lu, lv) * 0.48)
		var a := p[i] - u * (cut / lu)
		var b := p[i] + v * (cut / lv)
		var k := clampi(int(th * 6.0) + 1, 2, 6)
		for j in k + 1:
			var t := float(j) / float(k)
			r.append(a * (1.0 - t) * (1.0 - t) + p[i] * 2.0 * t * (1.0 - t) + b * t * t)
	r.append(p[n - 1])
	return r


static func _cum_of(p: PackedVector3Array) -> PackedFloat32Array:
	var c := PackedFloat32Array()
	c.resize(p.size())
	var s := 0.0
	c[0] = 0.0
	for i in range(1, p.size()):
		s += Vector2(p[i].x - p[i - 1].x, p[i].z - p[i - 1].z).length()
		c[i] = s
	return c


## Teilstück s0..s1 einer Punktfolge
static func _cut(p: PackedVector3Array, s0: float, s1: float) -> PackedVector3Array:
	var c := _cum_of(p)
	var r := PackedVector3Array()
	r.append(_at(p, c, s0))
	for i in p.size():
		if c[i] > s0 + 0.15 and c[i] < s1 - 0.15:
			r.append(p[i])
	r.append(_at(p, c, s1))
	return r


static func _at(p: PackedVector3Array, c: PackedFloat32Array, s: float) -> Vector3:
	var n := p.size()
	for i in range(1, n):
		if c[i] >= s:
			var l := c[i] - c[i - 1]
			return p[i - 1].lerp(p[i], clampf((s - c[i - 1]) / l, 0.0, 1.0) if l > 0.001 else 0.0)
	return p[n - 1]


## Richtung einer vom Knoten wegführenden Kante, über rund 8 m gemittelt
func _away(gd: int) -> Vector2:
	var src: Array = edges[gd >> 1]["pts"]
	var n := src.size()
	var acc := 0.0
	var p0: Array = src[0] if gd & 1 == 0 else src[n - 1]
	var q: Array = p0
	var prev: Array = p0
	for i in range(1, n):
		q = src[i] if gd & 1 == 0 else src[n - 1 - i]
		acc += Vector2(float(q[0]) - float(prev[0]), float(q[1]) - float(prev[1])).length()
		prev = q
		if acc > 8.0:
			break
	var d := Vector2(float(q[0]) - float(p0[0]), float(q[1]) - float(p0[1]))
	return d.normalized() if d.length_squared() > 0.0001 else Vector2(1, 0)


## Wie weit vor dem Knoten der Streifen endet (dort beginnt die Verbindung). gd führt vom Knoten weg.
func _trim(n: int, gd: int) -> float:
	var e: Dictionary = edges[gd >> 1]
	var L: float = e["len"]
	var li := inc[n]
	if li.size() <= 1:
		return 0.0
	var d := _away(gd)
	var w: float = e["width"]
	if de_ok[gd] != de_ok[gd ^ 1] and li.size() > 2:
		if _measured(n):
			return minf(12.0, L * 0.45)
		var sh := _add_shift(n, gd if de_ok[gd] == 1 else gd ^ 1, de_ok[gd] == 0)
		if not sh.is_empty():
			return minf(12.0 if mw_kind(e) > 0 else 7.0, L * 0.45)
	if li.size() == 2:
		var o := li[0] if li[1] == gd else li[1]
		var th := absf(wrapf((-_away(o)).angle_to(d), -PI, PI))
		var eo: Dictionary = edges[o >> 1]
		var t := clampf(12.0 * tan(minf(th, 2.4) * 0.5), 0.6, 9.0)
		if int(eo["lanes"]) != int(e["lanes"]) or absf(float(eo["width"]) - w) > 0.6 or int(eo["oneway"]) != int(e["oneway"]):
			t = maxf(t, 12.0 if mw_kind(e) == 1 else 7.0)      # Streifen kommen dazu oder fallen weg: sanft verziehen
		return minf(t, L * 0.45)
	var res := 2.0
	for o in li:
		if o == gd:
			continue
		var eo: Dictionary = edges[o >> 1]
		var da := _away(o)
		var sn := absf(d.cross(da))
		var wo: float = eo["width"]
		if sn < 0.3:
			if d.dot(da) > 0.0:
				# Gabelung: beide liegen anfangs übereinander. Die schmalere beginnt dort, wo sie sich gelöst hat.
				if wo > w or (wo == w and o < gd):
					res = maxf(res, _split_dist(gd, o, wo * 0.5 + 1.2))
			continue
		var cs := absf(d.dot(da))
		var sm := maxf(sn, 0.45)
		res = maxf(res, (wo * 0.5 + 1.2) / sm + w * 0.25 * minf(cs / sm, 1.5))
	return minf(res, L * 0.45) if res < 19.0 else minf(res, L * 0.7)


## Fahrbahnen, die sich ohne Verlust zusammenlegen oder teilen (Auffahrt mit eigenem Streifen, Ausfahrt aus einem
## Verflechtungsstreifen). In den Straßendaten laufen dort beide Mittellinien in einem Punkt zusammen, die Streifen lägen
## auf den letzten Metern übereinander. Deshalb rücken sie vor dem Knoten schon auf ihren späteren Platz.
## Ergebnis: je Streifen der Versatz am Knoten (rechts positiv), leer = nichts zu tun. into = de läuft auf n zu.
func _add_shift(n: int, de: int, into: bool) -> PackedFloat32Array:
	var none := PackedFloat32Array()
	var many: Array[int] = []                        # wegführende Kanten der Seite, auf der mehrere Fahrbahnen liegen
	var one := -1
	for gd in inc[n]:
		var i_ok := de_ok[gd ^ 1] == 1
		var o_ok := de_ok[gd] == 1
		if i_ok and o_ok:
			return none                              # Gegenverkehr am Knoten: gewöhnliche Kreuzung
		if i_ok == into and (i_ok or o_ok):
			many.append(gd)
		elif i_ok or o_ok:
			if one >= 0:
				return none
			one = gd
	if one < 0 or many.size() < 2:
		return none
	var mine := de ^ 1 if into else de
	if not many.has(mine):
		return none
	var tv := _away(one) if into else -_away(one)
	var od := _places(n, one if into else one ^ 1, not into, tv)
	var sum := 0
	var right := 0
	var ax := _away(one)
	for gd in many:
		if (-_away(gd)).dot(ax) < 0.92:
			return none
		var c := lane_offsets(edges[gd >> 1], 1 if (gd ^ 1 if into else gd) & 1 == 0 else -1).size()
		sum += c
		if gd != mine and _right_of(gd, mine, into):
			right += c
	var om := _places(n, de, into, tv)
	if sum != od.size():
		# Autobahn: Ein Streifen gehört zu beiden Fahrbahnen oder keiner führt weiter. Die Außenkanten bleiben trotzdem in der Flucht
		if mw_kind(edges[de >> 1]) == 0 or om.size() > od.size():
			return none
		right = 0 if right == 0 else od.size() - om.size()
	var r := PackedFloat32Array()
	for k in om.size():
		r.append(od[right + k] - om[k])
	return r


## Versatz am Ende (into) oder Anfang der Kante, auch wenn der Knoten erst hinter kurzen Zwischenstücken liegt.
## Ergebnis [Versatz je Streifen, Weg vom Kantenende bis zum Knoten]
func _shift_of(de: int, into: bool, depth := 0, reach := SHIFT_D) -> Array:
	var n := dir_node(de) if into else start_node(de)
	var r := _join_shift(n, de, into) if _measured(n) else _add_shift(n, de, into)
	if r.is_empty() and (reach > SHIFT_D or edges[de >> 1].has("ab")):
		r = _step_shift(n, de, into)
	if not r.is_empty() or depth > (7 if reach > SHIFT_D else 3) or inc[n].size() != 2:
		return [r, 0.0]
	var o := inc[n][0] if (inc[n][0] >> 1) != (de >> 1) else inc[n][1]
	var nx := o if into else o ^ 1
	if de_ok[nx] == 0 or de_ok[nx ^ 1] == 1 or float(edges[nx >> 1]["len"]) > reach:
		return [r, 0.0]
	if lane_offsets(edges[nx >> 1], 1 if nx & 1 == 0 else -1).size() != lane_offsets(edges[de >> 1], 1 if de & 1 == 0 else -1).size():
		return [r, 0.0]
	var q := _shift_of(nx, into, depth + 1, reach)
	return [q[0], float(q[1]) + float(edges[nx >> 1]["len"])]


## Knoten der gemessenen Strecke, an dem eine Rampe abgeht oder mündet: Dort liegen alle Fahrstreifen schon richtig zueinander
func _measured(n: int) -> bool:
	var li := inc[n]
	if li.size() < 3:
		return false
	var haupt := false
	for gd in li:
		if not edges[gd >> 1].has("ab") or de_ok[gd] == de_ok[gd ^ 1]:
			return false
		haupt = haupt or mw_kind(edges[gd >> 1]) == 1
	return haupt


const SAME := 1.9                            # so weit (m) dürfen zwei Streifen am Knoten auseinanderliegen und sind doch derselbe


func _main_dir(n: int) -> Vector2:
	for gd in inc[n]:
		if mw_kind(edges[gd >> 1]) == 1:
			return _away(gd) if de_ok[gd] == 1 else -_away(gd)
	return Vector2.RIGHT


## Lage aller Fahrstreifen auf einer Seite des Knotens: [gerichtete Kante, Streifen, Lage]
func _side_lanes(n: int, into: bool, tv: Vector2) -> Array:
	var res: Array = []
	for gd in inc[n]:
		var de := gd ^ 1 if into else gd
		if de_ok[de] == 1:
			var p := _places(n, de, into, tv)
			for k in p.size():
				res.append([de, k, p[k]])
	return res


## Versatz der Streifen von de an einem solchen Knoten: Jeder läuft in den weiter, der dort liegt. Wer keine Fortsetzung hat, beginnt oder
## endet auf seinem Nachbarn
func _join_shift(n: int, de: int, into: bool) -> PackedFloat32Array:
	var tv := _main_dir(n)
	var own := _places(n, de, into, tv)
	var r := PackedFloat32Array()
	r.resize(own.size())
	r.fill(INF)
	for q: Array in _side_lanes(n, not into, tv):
		for k in own.size():
			var d: float = q[2] - own[k]
			if absf(d) < SAME and absf(d) < absf(r[k]):
				r[k] = d
	for k in own.size():
		if r[k] == INF:
			var best := -1
			for j in own.size():
				if r[j] < SAME and r[j] > -SAME and (best < 0 or absi(j - k) < absi(best - k)):
					best = j
			if best < 0:
				return PackedFloat32Array()
			r[k] = own[best] + r[best] - own[k]
	return r


## Zuordnung der Fahrstreifen an einem solchen Knoten: [Streifen, Zielkante, Winkel, Zielstreifen], leer = nicht zu entscheiden
func _join_map(n: int, di: int, opts: Array) -> Array:
	var tv := _main_dir(n)
	var a := _places(n, di, true, tv)
	var all := _side_lanes(n, true, tv)
	var res: Array = []
	var used := PackedByteArray()
	used.resize(a.size())
	var ends: Array = []
	for o in opts:
		var b := _places(n, int(o[1]), false, tv)
		var feed := PackedInt32Array()
		feed.resize(b.size())
		feed.fill(-1)
		for k in b.size():
			var bd := SAME
			for q: Array in all:
				if absf(float(q[2]) - b[k]) < bd:
					bd = absf(float(q[2]) - b[k])
					feed[k] = int(q[1]) if int(q[0]) == di else -2
		for k in b.size():
			var j := feed[k]
			if j == -1:
				# beginnt hier: vom nächsten Nachbarn aus zu erreichen
				for w in range(1, b.size()):
					for t in [k - w, k + w]:
						if t >= 0 and t < b.size() and feed[t] != -1 and j == -1:
							j = feed[t]
			if j >= 0:
				res.append([j, o[1], o[0], k])
				used[j] = 1
			ends.append([o, k, b[k]])
	for j in a.size():
		if used[j] == 1:
			continue
		var best: Array = []
		for e: Array in ends:
			if best.is_empty() or absf(float(e[2]) - a[j]) < absf(float(best[2]) - a[j]):
				best = e
		if best.is_empty() or absf(float(best[2]) - a[j]) > 5.5:
			return []
		res.append([j, best[0][1], best[0][0], best[1]])
		l_end[de_lane[di] + j] = 1 if float(best[2]) < a[j] else 2
	return res


const SHIFT_D := 55.0
const SHIFT_MW := 110.0                      # auf der Autobahn länger, sonst rucken die Wagen bei 150 km/h zur Seite
const SHIFT_AB := 30.0                       # gemessene Strecke: So weit vor und hinter dem Knoten ist die Markierung verzogen (autobahn_bau.py)
const SHIFT_TAPER := 70.0                    # Verziehung am Anfang der Ausfädelungs- und am Ende der Einfädelungsstreifen


## Autobahn, Streifen kommt dazu oder fällt weg: Die Fahrbahn liegt mittig auf der Kartenachse, dadurch springen alle durchgehenden
## Streifen um einen halben. Beide Seiten kommen einander entgegen und treffen sich am Knoten in der Mitte.
func _step_shift(n: int, de: int, into: bool) -> PackedFloat32Array:
	var r := PackedFloat32Array()
	if inc[n].size() != 2:
		return r
	var o := inc[n][0] if (inc[n][0] >> 1) != (de >> 1) else inc[n][1]
	var nx := o if into else o ^ 1
	var ab: bool = edges[de >> 1].has("ab") and edges[nx >> 1].has("ab")
	if de_ok[nx] == 0 or de_ok[nx ^ 1] == 1 or mw_kind(edges[nx >> 1]) != 1 and not ab:
		return r
	var tv := _away(nx) if into else -_away(nx ^ 1)
	var a := _places(n, de, into, tv)
	var b := _places(n, nx, not into, tv)
	var d := b.size() - a.size()
	if d != 0 and _grows_left(n, de if into else nx, nx if into else de):
		d = 0
	# Streifen von de, die es auf der anderen Seite nicht gibt, beginnen (enden) auf ihrem Nachbarn und lösen sich dann von ihm
	var lo := maxi(-d, 0)
	var hi := mini(a.size(), b.size() - d) - 1
	var most := 0.0
	for k in a.size():
		var m := clampi(k, lo, hi)
		var q := (b[m + d] - a[m]) * 0.5
		r.append(q + a[m] - a[k])
		most = maxf(most, absf(r[k]))
	return r if most > 0.05 else PackedFloat32Array()


## Endet Autobahnstreifen l am Kartenrand?
func map_end(l: int) -> bool:
	return l_mw[l] == 1 and l_de[l] >= 0 and inc[l_node[l]].size() == 1


## 1 = Hauptfahrbahn der Autobahn, 2 = Rampe, 0 = keine Autobahn
static func mw_kind(e: Dictionary) -> int:
	var c := String(e["cls"])
	return 1 if c == "motorway" else (2 if c == "motorway_link" else 0)


const V_OPEN := 69.5                         # unbegrenzt: Es gilt nur, was Fahrer und Wagen wollen (250 km/h)


func mw_speed(lim: int) -> float:
	if lim == AutobahnTempo.VBA:
		lim = vba
	if lim == -2:
		return 22.3                              # Rampe ohne Schild: Die Kurve bestimmt das Tempo (l_slow)
	return V_OPEN if lim <= 0 else maxf(float(lim) / 3.6, 2.8)


## Neue Anzeige der Wechselverkehrszeichen
func set_vba(kmh: int) -> void:
	if kmh == vba:
		return
	vba = kmh
	for l in vba_l:
		l_v[l] = mw_speed(AutobahnTempo.VBA)
		for c in l_next[l]:
			l_v[c] = minf(l_v[l], l_v[c_to[c]])


## Verbindung, auf der ein Autobahnstreifen weitergeht: möglichst auf der Hauptfahrbahn. -1 = keine
func fwd(l: int) -> int:
	if l_fwd[l] > -2:
		return l_fwd[l]
	ensure_node(l_node[l])
	var best := -1
	var bk := 9
	for c in l_next[l]:
		var t := c_to[c]
		var k := 0 if l_mw[t] == 1 else (1 if l_mw[t] == 2 else 2)
		if k < bk or (k == bk and l_k[t] > l_k[c_to[best]]):
			bk = k
			best = c
	l_fwd[l] = best
	return best


## Weg von Stelle x auf Bahn l bis zum Ende dieses Streifens (Beschleunigungsstreifen), INF = er geht weiter. Die Seite, nach der er
## mündet, steht danach in end_side (-1 links, 1 rechts)
func to_end(l: int, x: float) -> float:
	var d := len_[l] - x
	for q in 6:
		if l_end[l] == 0:
			var c := fwd(l)                       # baut den Knoten am Ende und kennt danach l_end
			if l_end[l] == 0:
				if c < 0 or d > 700.0:
					return INF
				l = c_to[c]
				if l_mw[l] != 1:
					return INF
				d += len_[c] + len_[l]
				continue
		end_side = -1 if l_end[l] == 1 else 1
		return d
	return INF


## Mündet auf den nächsten reach Metern von rechts ein Beschleunigungsstreifen in diesen Fahrstreifen?
func merge_ahead(l: int, x: float, reach: float) -> bool:
	var at := -x                                      # Anfang von l, von mir aus gemessen
	for q in 6:
		var r := l_right[l]
		if r >= 0 and l_mw[r] == 1 and to_end(r, maxf(-at, 0.0)) < 420.0 and end_side < 0:
			return true
		var c := fwd(l)
		if c < 0:
			return false
		at += len_[l] + len_[c]
		l = c_to[c]
		if at > reach or l_mw[l] != 1:
			return false
	return false


var end_side := -1
var _thru := {}


## Rampe, die ohne Umweg über Stadtstraßen wieder auf eine Autobahn führt (Autobahndreieck)
func to_motorway(de: int, depth := 0) -> bool:
	if _thru.has(de):
		return _thru[de]
	var k := mw_kind(edges[de >> 1])
	if k != 2 or depth > 14:
		return k == 1
	_thru[de] = false
	var res := false
	for gd in inc[dir_node(de)]:
		if gd != de ^ 1 and de_ok[gd] == 1 and to_motorway(gd, depth + 1):
			res = true
	_thru[de] = res
	return res


## Bahn seitlich verziehen: am Anfang um s0, am Ende um s1 (rechts positiv), weich über SHIFT_D auslaufend
static func _warp(p: PackedVector3Array, s0: float, d0: float, s1: float, d1: float, reach := SHIFT_D, taper := false, ab := false) -> PackedVector3Array:
	# taper: Ein- und Ausfädelungsstreifen lösen sich schneller vom Nachbarn, als die durchgehenden sich verziehen
	var r0 := SHIFT_TAPER if taper and absf(s0) > 2.6 else reach
	var r1 := SHIFT_TAPER if taper and absf(s1) > 2.6 else reach
	reach = maxf(maxf(r0, r1), reach)
	var c := _cum_of(p)
	var L := c[c.size() - 1]
	if L < 1.0:
		return p
	var at := PackedFloat32Array()
	for i in p.size():
		if i > 0:
			var g := c[i] - c[i - 1]
			var m := (c[i] + c[i - 1]) * 0.5
			var near := (s0 != 0.0 and d0 + m < reach + g) or (s1 != 0.0 and d1 + L - m < reach + g)
			var k := int(g / 6.0) if near else 0
			for j in k:
				at.append(c[i - 1] + g * float(j + 1) / float(k + 1))
		at.append(c[i])
	var r := PackedVector3Array()
	for x in at:
		var a := _at(p, c, maxf(x - 1.5, 0.0))
		var b := _at(p, c, minf(x + 1.5, L))
		var t := Vector2(b.x - a.x, b.z - a.z).normalized()
		var w := s0 * _fade(d0 + x, r0, ab) + s1 * _fade(d1 + L - x, r1, ab)
		var q := _at(p, c, x)
		r.append(Vector3(q.x - t.y * w, q.y, q.z + t.x * w))
	return r


## Wie viel vom Versatz am Knoten nach d Metern noch übrig ist. Auf der gemessenen Strecke liegt der Knoten in der Mitte der Verziehung:
## Beide Seiten zusammen ergeben eine Kurve, und die Fahrlinie bleibt in der gezeichneten Markierung
static func _fade(d: float, r: float, ab: bool) -> float:
	if ab and r == SHIFT_AB:
		return 2.0 * smoothstep(0.0, 2.0 * r, r - d)
	return 1.0 - smoothstep(0.0, r, d)


## Bahn auf ihren Platz aus MOVED rücken
static func _moved(p: PackedVector3Array, line: Array) -> PackedVector3Array:
	var c := _cum_of(p)
	var nrm := Vector2(MOVED_AX.y, -MOVED_AX.x)     # nach Norden
	var r := PackedVector3Array()
	for i in p.size():
		var g := c[i] - c[i - 1] if i > 0 else 0.0
		var k := maxi(ceili(g / 3.0), 1)
		for j in range(1 if i > 0 else k, k + 1):
			var q := p[i - 1].lerp(p[i], float(j) / float(k)) if i > 0 else p[0]
			var d := nrm * _moved_by(line, (Vector2(q.x, q.z) - MOVED_AT).dot(MOVED_AX))
			r.append(Vector3(q.x + d.x, q.y, q.z + d.y))
	return r


static func _moved_by(line: Array, u: float) -> float:
	var n := line.size()
	if u <= line[0].x:
		return line[0].y
	for i in range(1, n):
		var b: Vector2 = line[i]
		if u < b.x:
			var a: Vector2 = line[i - 1]
			var pre: Vector2 = line[i - 2] if i > 1 else a - Vector2(10.0, 0.0)
			var post: Vector2 = line[i + 1] if i < n - 1 else b + Vector2(10.0, 0.0)
			return cubic_interpolate_in_time(a.y, b.y, pre.y, post.y, (u - a.x) / (b.x - a.x), b.x - a.x, pre.x - a.x, post.x - a.x)
	return line[n - 1].y


## Liegt die wegführende Kante a rechts von b, in Fahrtrichtung gesehen? Verglichen wird ein Stück vor dem Knoten, denn
## spitz zusammenlaufende Fahrbahnen haben unmittelbar am Knoten fast dieselbe Richtung.
func _right_of(a: int, b: int, into: bool) -> bool:
	var pa := _seq(a)
	var pb := _seq(b)
	var ca := _cum_of(pa)
	var cb := _cum_of(pb)
	var d := minf(35.0, minf(ca[ca.size() - 1], cb[cb.size() - 1]))
	var qa := _at(pa, ca, d)
	var qb := _at(pb, cb, d)
	var t := _away(b)
	if into:
		t = -t
	return (qa.x - qb.x) * -t.y + (qa.z - qb.z) * t.x > 0.0


func _split_dist(gd: int, other: int, want: float) -> float:
	var a := _seq(gd)
	var b := _seq(other)
	var ca := _cum_of(a)
	var s := 6.0
	while s < 70.0 and s < ca[ca.size() - 1]:
		var p := _at(a, ca, s)
		var best := INF
		for i in b.size() - 1:
			var q := Geometry2D.get_closest_point_to_segment(Vector2(p.x, p.z), Vector2(b[i].x, b[i].z), Vector2(b[i + 1].x, b[i + 1].z))
			best = minf(best, q.distance_to(Vector2(p.x, p.z)))
		if best >= want:
			return s
		s += 4.0
	return s


func _new_lane(p: PackedVector3Array, v := 8.0) -> int:
	var id := len_.size()
	var c := _cum_of(p)
	pts.append(p)
	cum.append(c)
	len_.append(maxf(c[c.size() - 1], 0.05))
	l_de.append(-1)
	l_k.append(0)
	l_v.append(13.9)
	l_node.append(-1)
	l_stop.append(0.0)
	l_ph.append(-1)
	l_ctl.append(null)
	l_grp.append(-1)
	l_lvl.append(2)
	l_sign.append(0)
	l_w.append(3.0)
	l_tight.append(0)
	l_mw.append(0)
	l_lim.append(0)
	l_grade.append(0.0)
	l_end.append(0)
	l_fwd.append(-2)
	l_al.append(0)
	l_all.append(0.0)
	l_from.append(0.0)
	l_hold.append(PackedFloat32Array())
	l_hold_y.append(0.0)
	l_slow.append(_slow_points(p, c, v))
	l_next.append(PackedInt32Array())
	l_prev.append(PackedInt32Array())
	l_left.append(-1)
	l_right.append(-1)
	c_from.append(-1)
	c_to.append(-1)
	c_rel.append(PackedInt32Array())
	c_rel_k.append(PackedByteArray())
	c_rel_a2.append(PackedFloat32Array())
	c_rel_b2.append(PackedFloat32Array())
	c_rel_a.append(PackedFloat32Array())
	c_rel_b.append(PackedFloat32Array())
	c_merge.append(PackedInt32Array())
	c_open.append(0)
	var bx := Rect2(p[0].x, p[0].z, 0.0, 0.0)
	for q in p:
		bx = bx.expand(Vector2(q.x, q.z))
	l_box.append(bx.grow(1.0))
	_index(id, p, c)
	c_hold.append(-1.0)
	c_jr.append(6.0)
	return id


func _set_tight(id: int, lvl: int) -> void:
	l_tight[id] = lvl
	if lvl >= 2:
		tight_l.append(id)


## Bahn ins Suchraster eintragen (für Hindernisse und zum Einordnen fremder Fahrzeuge)
func _index(id: int, p: PackedVector3Array, c: PackedFloat32Array) -> void:
	var last := Vector2i(1 << 30, 0)
	var s := 0.0
	var L := c[c.size() - 1]
	while true:
		var q := _at(p, c, minf(s, L))
		var k := Vector2i(floori(q.x / CELL), floori(q.z / CELL))
		if k != last:
			last = k
			var a: PackedInt32Array = cells.get(k, PackedInt32Array())
			if a.is_empty() or a[a.size() - 1] != id:
				a.append(id)
				cells[k] = a
		if s >= L:
			break
		s += 10.0


## Alle Bahnen in der Umgebung eines Punktes
func near(x: float, z: float, r: float) -> PackedInt32Array:
	var res := PackedInt32Array()
	for cx in range(floori((x - r) / CELL), floori((x + r) / CELL) + 1):
		for cz in range(floori((z - r) / CELL), floori((z + r) / CELL) + 1):
			var a = cells.get(Vector2i(cx, cz))
			if a != null:
				res.append_array(a)
	return res


static func _slow_points(p: PackedVector3Array, c: PackedFloat32Array, v: float, main := false) -> PackedFloat32Array:
	## Enge Stellen als (Bogenlänge, Radius). Gemessen wird die Richtungsänderung über gut 5 m und über die Strecke einer
	## knappen Sekunde, es zählt der größere Radius: Die Straßendaten sind Streckenzüge, und ein Knick von drei Grad auf der
	## Autobahn ist keine enge Kurve.
	var r := PackedFloat32Array()
	var L := c[c.size() - 1]
	if p.size() < 3 or L < 1.0:
		return r
	var h := clampf(L * 0.24, 0.6, 3.0)
	var w := clampf(v * 0.9, h, maxf(L * 0.48, h))
	var lim := maxf(150.0, v * v / 1.9)
	var s := h
	var run_s := -1.0
	var run_r := 1e9
	while s <= L - h + 0.01:
		var th := _bend(p, c, s, h)
		if th > 0.02:
			var rad := h / th
			if w > h + 0.5:
				var q := minf(w, minf(s, L - s))
				var turn := maxf(_bend(p, c, s, maxf(q, h)), 0.001)
				# Hauptfahrbahn einer Autobahn: Am Rand der Kante fehlt das Stück dahinter. Dort geht es gerade weiter, sonst bremste an
				# jedem Tunnelportal alles auf 60 km/h, nur weil die Achse auf den letzten Metern um zwei Grad abknickt.
				rad = maxf(rad, (v * 0.9 if main else maxf(q, h)) / turn)
			elif v > 10.0:
				rad = maxf(rad, v * 0.9 / th)
			if rad < lim and rad < run_r:
				run_r = rad
				run_s = s
		if run_s >= 0.0 and (s - run_s > 9.0 or th <= 0.02):
			r.append(run_s)
			r.append(run_r)
			run_s = -1.0
			run_r = 1e9
		s += h
	if run_s >= 0.0:
		r.append(run_s)
		r.append(run_r)
	return r


static func _bend(p: PackedVector3Array, c: PackedFloat32Array, s: float, h: float) -> float:
	var a := _at(p, c, s - h)
	var b := _at(p, c, s)
	var d := _at(p, c, s + h)
	return absf(Vector2(b.x - a.x, b.z - a.z).angle_to(Vector2(d.x - b.x, d.z - b.z)))


func ensure_edge(de: int) -> int:
	if de_lane[de] >= 0:
		return de_lane[de]
	var e: Dictionary = edges[de >> 1]
	var dir := 1 if de & 1 == 0 else -1
	var nb := dir_node(de)
	var na := start_node(de)
	var seq := _seq(de)
	var offs := lane_offsets(e, dir)
	var n := offs.size()
	de_n[de] = n
	var t0 := _trim(na, de)
	var t1 := _trim(nb, de ^ 1)
	var nd: Dictionary = nodes[nb]
	var ph := -1
	var stop_d := t1
	var lvl := 2
	var sign := 0
	var ctl = null
	for a in nd["app"]:
		if int(a[0]) == de >> 1 and int(a[1]) == dir:
			ph = int(a[5])
			stop_d = float(a[6])
			lvl = LVL[int(a[3])]
			sign = int(a[4])
			if ph >= 0 and not (a[7] as Array).is_empty():
				ctl = a[7]
			elif ph >= 0:
				ph = -1
			break
	var grp := -1
	if ctl != null:
		if not _grp_id.has(ctl):
			_grp_id[ctl] = _grp_id.size()
		grp = _grp_id[ctl]
	var first := -1
	if mw_kind(e) == 1:
		ph = -1                                       # Lichtzeichen vor Tunneln sperren nur im Notfall
		ctl = null
		stop_d = t1
		grp = -1
	var spd := maxf(float(e["speed"]) / 3.6, 2.8)
	if String(e["cls"]) == "service":
		spd = minf(spd, 5.0)
	var mw := mw_kind(e)
	var lim := 0
	if mw > 0:
		lim = AutobahnTempo.limit(int(e.get("wid", 0)))
		if lim == AutobahnTempo.UNKNOWN:
			# Tunnel tragen in den Kacheln keine OSM-Nummer. 80 steht dort zu Recht, 100 heißt wieder „keine Angabe“
			lim = -2 if mw == 2 else (int(e["speed"]) if float(e["speed"]) < 100.0 else AutobahnTempo.FREE)
		spd = mw_speed(lim)
	var sh0: Array = [PackedFloat32Array(), 0.0]
	var sh1: Array = sh0
	var ab := mw > 0 and e.has("ab")
	var reach := SHIFT_AB if ab else (SHIFT_MW if mw == 1 else SHIFT_D)
	if n < 6 and de_ok[de ^ 1] == 0:
		var over := maxf(reach, SHIFT_TAPER) if ab else reach      # so weit wirkt ein Streifenwechsel über kurze Kanten hinweg
		sh0 = _shift_of(de, false, 0, over)
		sh1 = _shift_of(de, true, 0, over)
	var alley := is_alley(e)
	if not alley and int(e["oneway"]) == 0 and offs.size() == 1 and float(e["width"]) - float(e.get("pl", 0.0)) - float(e.get("pr", 0.0)) < LaneLayout.LANE_ONLY:
		spd = minf(spd, 8.4)                          # so knapp aneinander vorbei fährt niemand schneller als 30
	var moved: Array = MOVED_WAYS.get(int(e.get("wid", 0)) * dir, [])
	for k in n:
		var p := _round(_offset(seq, offs[k]))
		if not (sh0[0] as PackedFloat32Array).is_empty() or not (sh1[0] as PackedFloat32Array).is_empty():
			p = _warp(p, sh0[0][k] if not (sh0[0] as PackedFloat32Array).is_empty() else 0.0, sh0[1], sh1[0][k] if not (sh1[0] as PackedFloat32Array).is_empty() else 0.0, sh1[1], reach, mw == 1 or ab, ab)
		if k < moved.size():
			p = _moved(p, MOVED[moved[k]])
		var c := _cum_of(p)
		var L := c[c.size() - 1]
		var a := minf(t0, L * 0.45)
		var b := maxf(L - minf(t1, L * (0.45 if t1 < 19.0 else 0.7)), a + 0.1)
		if b - a > L or b <= a:
			b = a + 0.1
		p = _cut(p, a, b)
		var id := _new_lane(p, spd)
		if k == 0:
			first = id
		l_de[id] = de
		l_k[id] = k
		l_v[id] = spd
		l_mw[id] = mw
		l_lim[id] = lim
		if ab and mw == 1:
			l_slow[id] = _slow_points(pts[id], cum[id], spd, true)
		if mw > 0 and len_[id] > 25.0:
			l_grade[id] = clampf((p[p.size() - 1].y - p[0].y) / len_[id], -0.07, 0.07)
		if lim == AutobahnTempo.VBA:
			vba_l.append(id)
		l_node[id] = nb
		l_stop[id] = maxf(len_[id] - maxf(stop_d - (L - b), 0.0), 0.0)
		l_ph[id] = ph
		l_ctl[id] = ctl
		l_grp[id] = grp
		l_lvl[id] = lvl
		l_sign[id] = sign
		_set_tight(id, int(TIGHT.get(int(e.get("wid", 0)) * dir, 0)))
		l_w[id] = absf(offs[k] - offs[k - 1]) if k > 0 else (absf(offs[1] - offs[0]) if n > 1 else 3.2)
		if k > 0:
			l_right[id] = id - 1
			l_left[id - 1] = id
		if alley:
			l_al[id] = 1
			l_all[id] = L
			l_from[id] = a
			l_w[id] = float(e["width"]) - float(e.get("pl", 0.0)) - float(e.get("pr", 0.0))
			var pull: Array = e.get("pull", [[], []])[0 if dir > 0 else 1]
			if not pull.is_empty():
				l_hold[id] = Alleys.holds(self, id, pull)
				l_hold_y[id] = pull[0]
	de_lane[de] = first
	return first


# --- Knoten: Verbindungen, Vorrang, Abbiegeanteile --------------------------------------------------------
func _unbuild_node(n: int) -> void:
	## Am Knoten kamen Kanten dazu (Nachbarkachel): Verbindungen lösen, sie entstehen beim nächsten Bedarf neu. Die alten
	## Bahnen bleiben bestehen, Fahrzeuge darauf fahren sie zu Ende.
	node_ok[n] = 0
	_thru.clear()
	for gd in inc[n]:
		var de := gd ^ 1
		if de < de_lane.size() and de_lane[de] >= 0:
			for k in de_n[de]:
				l_next[de_lane[de] + k] = PackedInt32Array()
				l_fwd[de_lane[de] + k] = -2
				l_end[de_lane[de] + k] = 0


func ensure_node(n: int) -> void:
	if node_ok[n] == 1:
		return
	node_ok[n] = 1
	var ins := PackedInt32Array()
	var outs := PackedInt32Array()
	for gd in inc[n]:
		if de_ok[gd ^ 1] == 1:
			ins.append(gd ^ 1)
		if de_ok[gd] == 1:
			outs.append(gd)
	if ins.is_empty() or outs.is_empty():
		return
	for d in ins:
		ensure_edge(d)
	for d in outs:
		ensure_edge(d)
	var ang_in := {}
	var ang_out := {}
	for d in ins:
		ang_in[d] = (-_away(d ^ 1)).angle()
	for d in outs:
		ang_out[d] = _away(d).angle()
	var conns := PackedInt32Array()
	var jr := float(nodes[n]["jr"])
	for di in ins:
		var opts: Array = []                      # [Abbiegewinkel (rechts positiv), Ziel]
		for do_ in outs:
			if do_ == di ^ 1:
				continue
			opts.append([wrapf(float(ang_out[do_]) - float(ang_in[di]), -PI, PI), do_])
		if opts.size() > 1:
			# keine Wende: weder am Knoten selbst noch auf die Gegenfahrbahn derselben Straße
			var nm := String(edges[di >> 1].get("name", ""))
			opts = opts.filter(func(o): return absf(o[0]) < (2.65 if nm == "" or nm != String(edges[int(o[1]) >> 1].get("name", "")) else 2.1))
		if opts.is_empty():
			# Nur Wenden möglich. Am Ende einer Sackgasse genauso: Hinein schickt niemand mehr, aber mancher Abbiegestreifen führt nur
			# dorthin, und wer drin ist, stünde sonst am Ende auf der Fahrbahn. Eine Hauptstraße endet nur am Rand der geladenen Kacheln.
			if de_ok[di ^ 1] == 1 and not is_alley(edges[di >> 1]) and (inc[n].size() > 1 or not String(edges[di >> 1]["cls"]) in SignalCtl.MAIN):
				opts.append([PI, di ^ 1])
			else:
				continue
		opts.sort_custom(func(x, y): return x[0] > y[0] if absf(x[0] - y[0]) > 0.08 else _right_of(int(x[1]), int(y[1]), false))
		var lm: Array = _join_map(n, di, opts) if _measured(n) else []
		if lm.is_empty():
			lm = _lane_map(di, opts, ins, ang_in, ang_out)
		for m in lm:
			var lo: int = de_lane[int(m[1])] + int(m[3])
			conns.append(_connect(de_lane[di] + int(m[0]), lo, float(m[2]), n, jr))
	_relations(n, conns, ang_in, ang_out)
	_turns(ins, outs, ang_in, ang_out)


## Welche Streifen wohin führen: Liste [Streifen, Ziel-de, Winkel, Zielstreifen]
func _lane_map(di: int, opts: Array, ins: PackedInt32Array, ang_in: Dictionary, ang_out: Dictionary) -> Array:
	var res: Array = []
	var n := de_n[di]
	var S: Array = []
	var R: Array = []
	var L: Array = []
	for o in opts:
		if float(o[0]) > 0.6:
			R.append(o)
		elif float(o[0]) < -0.6:
			L.append(o)
		else:
			S.append(o)
	if S.is_empty() and n >= 2 and not R.is_empty() and not L.is_empty():
		# Einmündung am Ende: rechts von der rechten Hälfte, links von der linken
		var h := (n + 1) / 2
		for o in R:
			_union(res, 0, h, o, 0)
		for o in L:
			_union(res, h, n - h, o, -1)
		return res
	for o in R:
		_union(res, 0, 1 if not (S.is_empty() and L.is_empty()) else n, o, 0)
	for o in L:
		var cnt := 1 if not (S.is_empty() and R.is_empty()) else n
		_union(res, n - cnt, cnt, o, -1)
	for i in S.size():
		var o: Array = S[i]
		var do_: int = o[1]
		var no := de_n[do_]
		# andere Zufahrten, die ebenfalls geradeaus in diese Fahrbahn laufen (Einfädeln)
		var right_in := 0
		var left_in := 0
		for d2 in ins:
			if d2 == di or d2 == do_ ^ 1:
				continue
			var w := wrapf(float(ang_out[do_]) - float(ang_in[d2]), -PI, PI)
			if absf(w) <= 0.6:
				if (w > float(o[0])) if absf(w - float(o[0])) > 0.08 else _right_of(d2 ^ 1, di ^ 1, true):
					right_in += de_n[d2]
				else:
					left_in += de_n[d2]
		var right_out := 0
		var left_out := 0
		for j in S.size():
			if j < i:
				right_out += de_n[int(S[j][1])]
			elif j > i:
				left_out += de_n[int(S[j][1])]
		var lo_in := 0
		var cnt_in := n
		if S.size() > 1:
			lo_in = clampi(n - no - left_out, 0, mini(right_out, n - 1))
			cnt_in = mini(no, n - lo_in)
			if i == S.size() - 1 and lo_in + cnt_in < n:
				cnt_in = n - lo_in
			if i == 0 and lo_in > 0:
				cnt_in += lo_in
				lo_in = 0
		else:
			var excess := n - no
			if excess > 0 and not L.is_empty() and n >= 2:
				cnt_in -= 1                      # linker Streifen gehört den Linksabbiegern
				excess -= 1
			if excess > 0 and not R.is_empty() and cnt_in >= 2:
				lo_in = 1
				cnt_in -= 1
		var lo_out := 0
		var cnt_out := no
		if right_in + left_in > 0:
			lo_out = clampi(no - cnt_in - left_in, 0, mini(right_in, no - 1))
			cnt_out = mini(cnt_in, no - lo_out)
		_match(res, di, lo_in, cnt_in, do_, lo_out, cnt_out, float(o[0]))
	return res


## Abbiegen: cnt Streifen ab lo in die Zielfahrbahn, side 0 = von rechts zählen, -1 = von links
func _union(res: Array, lo: int, cnt: int, o: Array, side: int) -> void:
	var no := de_n[int(o[1])]
	for j in cnt:
		if side == 0:
			res.append([lo + j, o[1], o[0], mini(j, no - 1)])
		else:
			res.append([lo + cnt - 1 - j, o[1], o[0], maxi(no - 1 - j, 0)])


## Geradeaus: Streifen nach ihrer Lage zuordnen, auch wenn sich die Zahl ändert. Jeder Zielstreifen bekommt einen Zubringer.
func _match(res: Array, di: int, li: int, ci: int, do_: int, lo: int, co: int, ang: float) -> void:
	if ci == co:
		for j in ci:
			res.append([li + j, do_, ang, lo + j])
		return
	if mw_kind(edges[di >> 1]) == 1 and mw_kind(edges[do_ >> 1]) == 1:
		# Autobahn: Der Streifen kommt rechts dazu und fällt rechts weg, wenn die Karte nichts anderes sagt. Nach der Lage ließe sich das
		# nicht entscheiden, beide Nachbarn sind gleich weit entfernt.
		var left := _grows_left(dir_node(di), di, do_)
		var d := absi(ci - co)
		for j in maxi(ci, co):
			var a := j if ci > co else (clampi(j, 0, ci - 1) if left else maxi(j - d, 0))
			var b := j if ci < co else (clampi(j, 0, co - 1) if left else maxi(j - d, 0))
			res.append([li + a, do_, ang, lo + b])
			if ci > co and (j >= co if left else j < d):
				l_end[de_lane[di] + li + a] = 2 if left else 1
		return
	var seen := {}
	for j in ci:
		var p := pts[de_lane[di] + li + j]
		var a := p[p.size() - 1]
		var best := 0
		var bd := INF
		for k in co:
			var b := pts[de_lane[do_] + lo + k][0]
			var d := _lateral(a, b, di)
			if d < bd - 0.05:
				bd = d
				best = k
		if ci < co:
			best = clampi(best, j, co - ci + j)
		seen[[j, best]] = true
	for k in co:
		var b := pts[de_lane[do_] + lo + k][0]
		var best := 0
		var bd := INF
		for j in ci:
			var p := pts[de_lane[di] + li + j]
			var d := _lateral(p[p.size() - 1], b, di)
			if d < bd - 0.05:
				bd = d
				best = j
		seen[[best, k]] = true
	for s in seen:
		res.append([li + int(s[0]), do_, ang, lo + int(s[1])])


func _lateral(a: Vector3, b: Vector3, di: int) -> float:
	var d := -_away(di ^ 1)
	return absf(d.x * (b.z - a.z) - d.y * (b.x - a.x))


func _tangent_end(p: PackedVector3Array) -> Vector2:
	var n := p.size()
	for i in range(n - 2, -1, -1):
		var d := Vector2(p[n - 1].x - p[i].x, p[n - 1].z - p[i].z)
		if d.length() > 0.3:
			return d.normalized()
	return Vector2.ZERO


func _tangent_start(p: PackedVector3Array) -> Vector2:
	for i in range(1, p.size()):
		var d := Vector2(p[i].x - p[0].x, p[i].z - p[0].z)
		if d.length() > 0.3:
			return d.normalized()
	return Vector2.ZERO


func _connect(li: int, lo: int, ang: float, n: int, jr: float) -> int:
	var pa := pts[li]
	var pb := pts[lo]
	var a := pa[pa.size() - 1]
	var b := pb[0]
	var ta := _tangent_end(pa)
	var tb := _tangent_start(pb)
	if ta == Vector2.ZERO:
		ta = -_away(l_de[li] ^ 1)
	if tb == Vector2.ZERO:
		tb = _away(l_de[lo])
	var d := Vector2(b.x - a.x, b.z - a.z).length()
	var p := PackedVector3Array()
	if d < 0.1:
		p.append(a)
		p.append(a + Vector3(ta.x, 0.0, ta.y) * 0.1)
	else:
		var th := absf(wrapf(ta.angle_to(tb), -PI, PI))
		# Hebel der kubischen Kurve so, dass sie einem Kreisbogen folgt
		var h := d * (0.36 if th < 0.2 else clampf(4.0 / 3.0 * tan(th * 0.25) / (2.0 * sin(maxf(th, 0.2) * 0.5)), 0.33, 0.7))
		var c1 := a + Vector3(ta.x, 0.0, ta.y) * h
		var c2 := b - Vector3(tb.x, 0.0, tb.y) * h
		var k := 2 if d < 2.5 and th < 0.1 else clampi(int(4.0 + th * 5.0 + d * 0.08), 4, 12)
		for j in k + 1:
			var t := float(j) / float(k)
			var u := 1.0 - t
			var q := a * u * u * u + c1 * 3.0 * u * u * t + c2 * 3.0 * u * t * t + b * t * t * t
			q.y = lerpf(a.y, b.y, t)
			p.append(q)
	var id := _new_lane(p, minf(l_v[li], l_v[lo]) if absf(ta.angle_to(tb)) < 0.35 else 8.0)
	c_from[id] = li
	c_to[id] = lo
	l_node[id] = n
	c_jr[id] = jr
	l_v[id] = minf(maxf(l_v[li], 5.0), maxf(l_v[lo], 5.0)) if absf(ang) > 0.6 else maxf(l_v[li], l_v[lo])
	l_k[id] = Move.STRAIGHT if absf(ang) <= 0.6 else (Move.UTURN if absf(ang) > 2.75 else (Move.RIGHT if ang > 0.0 else Move.LEFT))
	if l_mw[li] > 0 and l_mw[lo] > 0:
		l_mw[id] = maxi(l_mw[li], l_mw[lo])
		l_lim[id] = l_lim[lo]
		l_v[id] = minf(l_v[li], l_v[lo]) if absf(ang) < 0.6 else l_v[id]
		l_k[id] = Move.STRAIGHT if absf(ang) < 1.0 else l_k[id]
		if absf(ang) < 0.7:
			# Der Knick zweier Kartenlinien ist keine enge Kurve: Gelenkt wird dort über eine Wagenlänge davor und danach
			var th := absf(ta.angle_to(tb)) + absf((b.x - a.x) * ta.y - (b.z - a.z) * ta.x) / (d + 24.0)
			var rad := (d + 24.0) / maxf(th, 0.001)
			l_slow[id] = PackedFloat32Array([d * 0.5, rad]) if rad < 260.0 and ta != Vector2.ZERO and tb != Vector2.ZERO else PackedFloat32Array()
	l_lvl[id] = l_lvl[li]
	l_ph[id] = l_ph[li]
	_set_tight(id, maxi(l_tight[li], l_tight[lo]))
	var nx := l_next[li]
	nx.append(id)
	l_next[li] = nx
	l_next[id] = PackedInt32Array([lo])
	var pv := l_prev[lo]
	pv.append(id)
	l_prev[lo] = pv
	return id


func _relations(_n: int, conns: PackedInt32Array, ang_in: Dictionary, _ang_out: Dictionary) -> void:
	## Kreuzende Fahrlinien und wer dabei wartet
	var m := conns.size()
	if m == 0:
		return
	for i in m:
		var c := conns[i]
		for j in range(i + 1, m):
			var d := conns[j]
			if c_from[c] == c_from[d]:
				continue
			var same_out := c_to[c] == c_to[d]
			var de_c := l_de[c_from[c]]
			var de_d := l_de[c_from[d]]
			if not same_out and l_mw[c] > 0 and l_mw[d] > 0:
				continue                                 # auf der Autobahn kreuzt niemand, Einfädeln regelt der Fahrstreifenwechsel
			if de_c == de_d and not same_out:
				# Nachbarstreifen derselben Zufahrt laufen nebeneinander. Kommen sie sich zu nahe, gilt das Reißverschlussverfahren.
				if l_box[c].intersects(l_box[d]) and _zone(c, d, 2.9).x >= 0.0:
					_add(c_merge, c, d)
					_add(c_merge, d, c)
				continue
			if not same_out and not l_box[c].intersects(l_box[d]):
				continue
			var za := _zone(c, d)
			if za.x < 0.0:
				if not same_out:
					continue
				za = Vector2(len_[c], len_[c])
			var zb := _zone(d, c)
			if zb.x < 0.0:
				zb = Vector2(len_[d], len_[d])
			if same_out:
				za.y = len_[c]
				zb.y = len_[d]
			var rel := wrapf(float(ang_in[de_d]) - float(ang_in[de_c]), -PI, PI)
			if same_out and (de_c == de_d or (absf(rel) < 0.7 and l_ph[c] < 0 and l_ph[d] < 0)):
				_add(c_merge, c, d)
				_add(c_merge, d, c)
				continue
			var w := _who_waits(c, d, rel)
			var onc := REL_ONC if absf(rel) > 2.4 else 0
			_rel(c, d, (REL_FREE if w == 0 else (REL_YIELD if w > 0 else REL_PRIO)) | onc, za, zb)
			_rel(d, c, (REL_FREE if w == 0 else (REL_YIELD if w < 0 else REL_PRIO)) | onc, zb, za)
	_far_relations(conns)
	for c in conns:
		if c_rel[c].is_empty():
			c_open[c] = 1
			continue
		if l_k[c] != Move.LEFT or len_[c] < 9.0:
			continue
		# Wartepunkt der Linksabbieger: vor der ersten Gegenfahrlinie
		var h := INF
		for q in c_rel[c].size():
			if c_rel_k[c][q] == REL_YIELD | REL_ONC and c_to[c_rel[c][q]] != c_to[c]:
				h = minf(h, c_rel_a[c][q])
		if h < INF:
			h -= 0.6
			c_hold[c] = h if h > 2.5 else -1.0


## Große Kreuzungen bestehen aus mehreren Knoten mit kurzen Zwischenstücken. Eine Fahrlinie kreuzt dort auch Bahnen, die zu
## einem Nachbarknoten gehören.
func _far_relations(conns: PackedInt32Array) -> void:
	for c in conns:
		var f := c_from[c]
		var t := c_to[c]
		var fd := l_de[f]
		var td := l_de[t]
		var m := at(c, len_[c] * 0.5)
		var seen := {}
		for d in near(m.x, m.z, len_[c] * 0.5 + 1.0):
			if d == f or d == t or seen.has(d) or conns.has(d) or not l_box[c].intersects(l_box[d]) or (l_mw[c] > 0 and l_mw[d] > 0):
				continue
			seen[d] = true
			var dd := l_de[d]
			if dd >= 0:
				if dd == fd or dd == td or dd == td ^ 1:
					continue
			else:
				if l_de[c_from[d]] == td or l_de[c_to[d]] == fd or node_ok[l_node[d]] == 0:
					continue                          # davor oder dahinter in derselben Fahrtrichtung
				if l_node[d] == l_node[c]:
					continue                          # alte Verbindung vor dem Umbau des Knotens
			if absf(at(d, len_[d] * 0.5).y - m.y) > 2.5:
				continue
			var za := _zone(c, d)
			if za.x < 0.0:
				continue
			var zb := _zone(d, c)
			if zb.x < 0.0:
				continue
			var ang := absf(dir_at(c, (za.x + za.y) * 0.5).angle_to(dir_at(d, (zb.x + zb.y) * 0.5)))
			if dd >= 0 and len_[d] > 25.0 and (ang < 0.35 or ang > 2.8):
				continue                              # läuft nur nebenher
			# Die Gegenrichtung der eigenen Straße kreuzt nur, wer an einer schiefen Kreuzung um den Knoten herum links abbiegt.
			# Er muss dann wissen, dass dort noch das Heck eines Wartenden stehen kann (Albertplatz, Antonstraße).
			if dd == fd ^ 1 and (ang < 0.5 or ang > 2.6):
				continue
			var g := l_grp[f] >= 0 and dd < 0 and l_grp[f] == l_grp[c_from[d]]
			var w := 0
			if not g and dd < 0 and l_lvl[c] != l_lvl[d]:
				w = 1 if l_lvl[c] < l_lvl[d] else -1
			_rel(c, d, REL_FREE if w == 0 else (REL_YIELD if w > 0 else REL_PRIO), za, zb)
			_rel(d, c, REL_FREE if w == 0 else (REL_YIELD if w < 0 else REL_PRIO), zb, za)
			c_open[d] = 0


func _rel(c: int, d: int, kind: int, za: Vector2, zb: Vector2) -> void:
	var r := c_rel[c]
	r.append(d)
	c_rel[c] = r
	var k := c_rel_k[c]
	k.append(kind)
	c_rel_k[c] = k
	var a := c_rel_a[c]
	a.append(za.x)
	c_rel_a[c] = a
	a = c_rel_a2[c]
	a.append(za.y)
	c_rel_a2[c] = a
	a = c_rel_b[c]
	a.append(zb.x)
	c_rel_b[c] = a
	a = c_rel_b2[c]
	a.append(zb.y)
	c_rel_b2[c] = a


func _add(arr: Array[PackedInt32Array], i: int, v: int) -> void:
	var a := arr[i]
	a.append(v)
	arr[i] = a


## 1: c wartet, -1: d wartet, 0: keine Regel (wer zuerst da ist). rel = Fahrtrichtung von d gegenüber c
func _who_waits(c: int, d: int, rel: float) -> int:
	var sig := l_ph[c] >= 0 or l_ph[d] >= 0
	var onc := absf(rel) > 2.4
	var mc := l_k[c]
	var md := l_k[d]
	if l_ph[c] == -2 and l_ph[d] == -2:
		return 0
	if sig:
		if l_ph[c] >= 0 and l_ph[c] == l_ph[d]:
			if onc:
				if mc == Move.LEFT and md != Move.LEFT:
					return 1
				if md == Move.LEFT and mc != Move.LEFT:
					return -1
			return 0
		return 0                                  # feindliche Phasen: nur Räumen abwarten
	if l_lvl[c] != l_lvl[d]:
		return 1 if l_lvl[c] < l_lvl[d] else -1
	if onc:
		if mc == Move.LEFT and md != Move.LEFT:
			return 1
		if md == Move.LEFT and mc != Move.LEFT:
			return -1
		return 0
	# rechts vor links: d kommt von rechts, wenn seine Fahrtrichtung links von meiner zeigt
	if rel < -0.6:
		return 1
	if rel > 0.6:
		return -1
	return 0


## Abschnitt der Fahrlinie c, auf dem ein Wagen einem auf d in die Quere kommt (Mittellinien näher als eine Wagenbreite),
## als (Anfang, Ende) in Metern, (-1, -1) = nirgends
func _zone(c: int, d: int, r2 := 3.8) -> Vector2:
	var q := pts[d]
	var L := len_[c]
	var n := clampi(int(L / 1.1), 2, 40)
	var a0 := -1.0
	var a1 := -1.0
	for i in n + 1:
		var x := L * float(i) / float(n)
		var p3 := _at(pts[c], cum[c], x)
		var p := Vector2(p3.x, p3.z)
		for j in q.size() - 1:
			var e := Vector2(q[j].x, q[j].z)
			if Geometry2D.get_closest_point_to_segment(p, e, Vector2(q[j + 1].x, q[j + 1].z)).distance_squared_to(p) < r2:
				if a0 < 0.0:
					a0 = x
				a1 = x
				break
	return Vector2(a0, a1)


## Abbiegeanteile eines schon gebauten Knotens neu bestimmen, seine Fahrlinien bleiben, wie sie sind
func _turns_of(n: int) -> void:
	var ins := PackedInt32Array()
	var outs := PackedInt32Array()
	var ang_in := {}
	var ang_out := {}
	for gd in inc[n]:
		if de_ok[gd ^ 1] == 1 and de_lane[gd ^ 1] >= 0:
			ins.append(gd ^ 1)
			ang_in[gd ^ 1] = (-_away(gd)).angle()
		if de_ok[gd] == 1:
			outs.append(gd)
			ang_out[gd] = _away(gd).angle()
	if not ins.is_empty() and not outs.is_empty():
		_turns(ins, outs, ang_in, ang_out)


func _turns(ins: PackedInt32Array, outs: PackedInt32Array, ang_in: Dictionary, ang_out: Dictionary) -> void:
	## Abbiegeanteile: Ströme so auf die Ausfahrten verteilen, dass jede ihre Verkehrsstärke bekommt (Furness-Verfahren,
	## Zufahrten und Ausfahrten abwechselnd angleichen). Geradeaus wird bevorzugt.
	var ni := ins.size()
	var no := outs.size()
	var T: Array[PackedFloat32Array] = []
	var qo := PackedFloat32Array()
	var sin_ := 0.0
	var sout := 0.0
	for o in outs:
		var q := maxf(flow_day(o), 1.0)
		if no_way_out(o):
			q = 0.0
		elif _dead_end(o):
			q = minf(q * 0.3, 60.0)
		qo.append(q)
		sout += q
	for i in ins:
		sin_ += maxf(flow_day(i), 1.0)
	for i in ni:
		var row := PackedFloat32Array()
		var reach := {}
		for k in de_n[ins[i]]:
			for c in l_next[de_lane[ins[i]] + k]:
				reach[l_de[c_to[c]]] = true
		for o in no:
			if not reach.has(outs[o]):
				row.append(0.0)
				continue
			var a := absf(wrapf(float(ang_out[outs[o]]) - float(ang_in[ins[i]]), -PI, PI))
			var w := 3.0 if a < 0.6 else (1.0 if a < 2.0 else 0.45)
			row.append(w * maxf(flow_day(ins[i]), 1.0) * qo[o])
		T.append(row)
	for it in 6:
		for o in no:
			var s := 0.0
			for i in ni:
				s += T[i][o]
			if s > 0.0:
				var f := qo[o] * sin_ / maxf(sout, 1.0) / s
				for i in ni:
					T[i][o] *= f
		for i in ni:
			var s := 0.0
			for o in no:
				s += T[i][o]
			if s > 0.0:
				var f := maxf(flow_day(ins[i]), 1.0) / s
				for o in no:
					T[i][o] *= f
	for i in ni:
		var tt := PackedInt32Array()
		var tp := PackedFloat32Array()
		var s := 0.0
		for o in no:
			s += T[i][o]
		var acc := 0.0
		if s > 0.0:
			for o in no:
				if T[i][o] > 0.0:
					acc += T[i][o] / s
					tt.append(outs[o])
					tp.append(acc)
		turn_to[ins[i]] = tt
		turn_p[ins[i]] = tp


var _dead := {}
var _trap := {}
var _trap_wide := {}
var cells := {}                              # Vector2i -> Bahnen


## Nebenstraße ohne Ausgang: Wer hineinfährt, stünde am Ende auf der Fahrbahn herum, bis niemand hinsieht. Hauptstraßen enden nur
## am Rand der geladenen Kacheln, dort bleibt es beim schwachen Strom.
func no_way_out(de: int) -> bool:
	return _trapped(de, 0)


## Kommt man von hier aus irgendwo wieder heraus? Auch Wohnhöfe mit mehreren Stichwegen haben keinen Ausgang, deshalb alle Abzweige
## verfolgen. Ein Kreis gilt als Ausgang, darin bleibt niemand stehen.
func _trapped(de: int, depth: int) -> bool:
	if _trap.has(de):
		return _trap[de]
	if depth > 30 or mw_kind(edges[de >> 1]) == 1 or String(edges[de >> 1]["cls"]) in SignalCtl.MAIN:
		return false                                  # die Autobahn führt am Kartenrand weiter, dort fährt man hinaus
	_trap[de] = false
	var res := true
	for gd in inc[dir_node(de)]:
		if gd != de ^ 1 and de_ok[gd] == 1 and not _trapped(gd, depth + 1):
			res = false
			break
	_trap[de] = res
	return res


## Dasselbe für Lkw: Gassen sind für sie zu, und damit auch jede Nebenstraße, die nur in Gassen weiterführt
func no_way_wide(de: int, depth := 0) -> bool:
	if _trap_wide.has(de):
		return _trap_wide[de]
	if is_alley(edges[de >> 1]):
		return true
	if depth > 30 or mw_kind(edges[de >> 1]) == 1 or String(edges[de >> 1]["cls"]) in SignalCtl.MAIN:
		return false                                  # die Autobahn führt am Kartenrand weiter, dort fährt man hinaus
	_trap_wide[de] = false
	var res := true
	for gd in inc[dir_node(de)]:
		if gd != de ^ 1 and de_ok[gd] == 1 and not no_way_wide(gd, depth + 1):
			res = false
			break
	_trap_wide[de] = res
	return res


func _dead_end(de: int) -> bool:
	## Führt die Kante (auch über Ketten ohne Abzweig) in eine Sackgasse?
	if _dead.has(de):
		return _dead[de]
	var res := false
	var d := de
	for step in 5:
		var n := dir_node(d)
		var outs := 0
		var nxt := -1
		for gd in inc[n]:
			if gd != d ^ 1 and de_ok[gd] == 1:
				outs += 1
				nxt = gd
		if outs == 0:
			res = true
			break
		if outs > 1:
			break
		d = nxt
	_dead[de] = res
	return res


## Punkt (und Richtung) auf einer Bahn
func at(l: int, s: float) -> Vector3:
	return _at(pts[l], cum[l], s)


func dir_at(l: int, s: float) -> Vector2:
	var p := pts[l]
	var c := cum[l]
	for i in range(1, p.size()):
		if c[i] >= s or i == p.size() - 1:
			var d := Vector2(p[i].x - p[i - 1].x, p[i].z - p[i - 1].z)
			if d.length_squared() > 0.0001:
				return d.normalized()
	return Vector2(0, -1)


## Lotpunkt auf einer Bahn: (Bogenlänge, seitlicher Abstand, rechts positiv)
func project(l: int, x: float, z: float) -> Vector2:
	var p := pts[l]
	var c := cum[l]
	var best := INF
	var res := Vector2.ZERO
	for i in p.size() - 1:
		var dx := p[i + 1].x - p[i].x
		var dz := p[i + 1].z - p[i].z
		var l2 := dx * dx + dz * dz
		if l2 < 0.0001:
			continue
		var t := clampf(((x - p[i].x) * dx + (z - p[i].z) * dz) / l2, 0.0, 1.0)
		var ex := x - p[i].x - dx * t
		var ez := z - p[i].z - dz * t
		var d := ex * ex + ez * ez
		if d < best:
			best = d
			var ln := sqrt(l2)
			res = Vector2(c[i] + ln * t, (dx * ez - dz * ex) / ln)
	return res


## Gibt es am Knoten eine Verbindung von gerichteter Kante a nach b?
func linked(a: int, b: int) -> bool:
	if de_lane[a] < 0:
		return false
	for k in de_n[a]:
		for c in l_next[de_lane[a] + k]:
			if l_de[c_to[c]] == b:
				return true
	return false


## Bahn unter einem Punkt mit passender Fahrtrichtung, auch auf Kreuzungen: [Bahn, s, seitlich] oder []
func under(x: float, z: float, dir: Vector2, max_lat: float) -> Array:
	var best := max_lat
	var res: Array = []
	for l in near(x, z, max_lat):
		var q := project(l, x, z)
		var w := absf(q.y) + (0.5 if l_de[l] < 0 else 0.0)
		if w < best and q.x > 0.02 and q.x < len_[l] - 0.02 and dir_at(l, q.x).dot(dir) > 0.7:
			best = w
			res = [l, q.x, q.y]
	return res


## Fahrstreifen unter einem Punkt mit passender Fahrtrichtung: [Bahn, s, seitlich] oder []. des = Kandidaten.
func locate(x: float, z: float, dir: Vector2, des: PackedInt32Array, max_lat: float) -> Array:
	var best := max_lat
	var res: Array = []
	for de in des:
		if de_lane[de] < 0:
			continue
		for k in de_n[de]:
			var l := de_lane[de] + k
			var q := project(l, x, z)
			if absf(q.y) < best and q.x > 0.01 and q.x < len_[l] - 0.01 and dir_at(l, q.x).dot(dir) > 0.4:
				best = absf(q.y)
				res = [l, q.x, q.y]
	return res
