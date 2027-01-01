class_name Traffic
extends Node3D
## Verkehr in drei Stufen: TrafficFlow rechnet im Hintergrund alle Fahrzeuge im Umkreis von knapp einem Kilometer und
## hält ihre Zahl nach Straßenklasse und Uhrzeit. TrafficFar zeichnet die fernen als Instanzen. Nahe an der Kamera wird aus
## einem solchen Platz ein AICar mit vollem Modell, Fahrwerk und Kollisionskörper, das sich beim Entfernen wieder einreiht.
## Busse und Einsatzfahrten sind immer AICar und wählen ihren Weg selbst.

const MODELS := ["kompakt_modern.glb", "suv_kompakt.glb", "kleinwagen_modern.glb", "kombi_nord.glb",
	"limousine_ober.glb", "suv_gross.glb", "elektro_limo.glb", "transporter_modern.glb"]
# Anteil der Fahrzeugarten im Straßenbild einer deutschen Großstadt; nicht genannte Modelle: 0,1
const MODEL_SHARE := {"kompakt_modern.glb": 0.24, "suv_kompakt.glb": 0.18, "kleinwagen_modern.glb": 0.16,
	"kombi_nord.glb": 0.12, "limousine_ober.glb": 0.09, "transporter_modern.glb": 0.08, "suv_gross.glb": 0.07,
	"elektro_limo.glb": 0.06}
const LENGTHS := {"kombi_nord.glb": 4.95, "limousine_ober.glb": 4.95, "suv_kompakt.glb": 4.5, "suv_gross.glb": 4.95,
	"kompakt_modern.glb": 4.3, "kleinwagen_modern.glb": 4.05, "elektro_limo.glb": 4.7, "transporter_modern.glb": 5.15,
	"bus_solo.glb": 12.0, "bus_articulated.glb": 18.1}
# Lackfarben wie bei heutigen Neuwagen: rund 30 % Grau/Silber, 25 % Schwarz, 20 % Weiß, 11 % Blau, 7 % Rot,
# Rest Grün/Beige/Orange (Mehrfachnennung = höherer Anteil; 28 Einträge)
const COLORS := [
	Color(0.36, 0.37, 0.39), Color(0.36, 0.37, 0.39), Color(0.27, 0.28, 0.30), Color(0.27, 0.28, 0.30),
	Color(0.50, 0.52, 0.55), Color(0.50, 0.52, 0.55), Color(0.72, 0.73, 0.75), Color(0.72, 0.73, 0.75),
	Color(0.62, 0.63, 0.64),
	Color(0.05, 0.05, 0.06), Color(0.05, 0.05, 0.06), Color(0.05, 0.05, 0.06), Color(0.09, 0.09, 0.10),
	Color(0.09, 0.09, 0.10), Color(0.12, 0.12, 0.14), Color(0.07, 0.08, 0.10),
	Color(0.87, 0.87, 0.86), Color(0.87, 0.87, 0.86), Color(0.87, 0.87, 0.86), Color(0.85, 0.86, 0.87),
	Color(0.85, 0.86, 0.87),
	Color(0.10, 0.16, 0.34), Color(0.14, 0.26, 0.48), Color(0.20, 0.30, 0.42),
	Color(0.55, 0.07, 0.09), Color(0.68, 0.10, 0.10),
	Color(0.16, 0.27, 0.21), Color(0.80, 0.42, 0.10),
]
const LVL := [2, 1, 3]       # pri aus junctions.py (0 gleichrangig, 1 wartepflichtig, 2 Vorfahrt) -> Rang

var terrain                # World oder Terrain (height_at)
var dressing: Dressing
var player: Node3D
var walker: Node3D = null      # zu Fuß unterwegs: Um die Figur herum lebt der Verkehr, das Taxi bleibt Hindernis (main.gd)
var cam: Camera3D
var nodes: Array = []
var edges: Array = []
var _node_keys := {}
var _graph_keys := {}
var edge_cells := {}
var edge_near_cells := {}                      # wie edge_cells, aber jede Kante in allen Feldern, durch die sie läuft (Autobahnkanten sind über 1 km lang)
var out_edges := {}        # node_id -> [[edge_idx, dir], ...]
var cars: Array = []       # AICar (inkl. Busse)
var target_count := 100        # Verkehrsmenge in Prozent der gezählten Wirklichkeit (0 = leer)
var bus_target := 7
var spawn_timer := 0.0
var bus_timer := 2.0
var rng := RandomNumberGenerator.new()
var _total_len := 0.0
var enabled := true
var trams: Trams:
	set(v):
		trams = v
		if v != null:
			v.traffic = self
var night := 0.0
var rain := 0.0
var bus_routes: Array = []
var _bus_cells := {}       # Vector2i (200 m) -> Array[[route_idx, s]]
var _next_id := 1
var ignore_player := false     # Prüfstand: Spieler zählt nicht als Verkehrsteilnehmer
var stats := {"spawn": 0, "bus_spawn": 0}
# Sonderfahrzeuge und Fremdunfälle
var way_asked := {}            # Hindernis -> [Ort, Fahrtrichtung des Wartenden, gültig bis, nächste Bitte ab, spätestens bis]
var emergency: Array = []      # ServiceCar auf Einsatzfahrt (Blaulicht) – die anderen machen Platz
var accident := {}             # laufender Unfall: {"pos", "t", "cars", "units", "name"}
var accident_timer := 150.0    # bis zum nächsten Fremdunfall (s)
var accidents_enabled := true
var radio := ""                # Verkehrsmeldung für das HUD (main.gd holt sie ab)
# Verkehrsfluss
const NEAR_IN := 78.0          # ab hier wird aus einem fernen Fahrzeug ein AICar
const NEAR_OUT := 98.0
const MAKE_PER_FRAME := 2      # höchstens so viele Modelle je Bild aufbauen
const VAN := ["transporter_modern.glb", "van.glb"]
## Lkw: [Modell, Art]. Wie viele es sind, bestimmt MotorwayFlow nach Straße und Uhrzeit. Fehlt eine Datei, fährt diese Art nicht mit.
const TRUCKS := [["lkw_koffer_12t.glb", TrafficFlow.TRUCK], ["lkw_sattelzug.glb", TrafficFlow.TRAIN]]
## Lackfarben der Fahrerhäuser und Aufbauten: Speditionen fahren überwiegend Weiß, dazu Blau, Rot, Gelb, Grün und Silber
const TRUCK_COLORS := [Color(0.86, 0.87, 0.87), Color(0.86, 0.87, 0.87), Color(0.82, 0.83, 0.84), Color(0.07, 0.17, 0.38), Color(0.5, 0.05, 0.05),
	Color(0.78, 0.5, 0.04), Color(0.05, 0.24, 0.15), Color(0.5, 0.52, 0.54), Color(0.1, 0.11, 0.12)]
const RADIUS := 950.0
var flow := TrafficFlow.new()
var far: TrafficFar
var parking := TrafficParking.new(self)
var _plat := {}                # 10-m-Zelle -> Punkte der Bahnsteigkanten
var solids: Array = []         # [Objekt, x, z, y, Richtung x, Richtung z, halbe Länge, halbe Breite, Tempo x, Tempo z]
var player_still := 0.0         # so lange steht der Spieler schon ohne erkennbaren Grund im Weg (s)
var prof_main := 0             # Rechenzeit im Hauptthread (Mikrosekunden, Prüfstand)
var prof_flow := 0             # im Hintergrund
var prof_steps := 0
var _task := -1
var _dt := 0.0
var _leaving: Array = []       # AICar, deren fernes Abbild erst mit dem nächsten Puffer erscheint
var _solid_t := 0.0
var _mission_t := 90.0
var _level_was := -1
var _seen_out := 0


func setup(t, dress: Dressing, player_node: Node3D, camera: Camera3D) -> void:
	terrain = t
	dressing = dress
	player = player_node
	cam = camera
	rng.seed = 20261109
	_load_bus_routes()
	flow.rng.seed = 20261110
	flow.colors = COLORS
	flow.radius = RADIUS
	flow.models = _flow_models()
	far = TrafficFar.new()
	far.name = "Fern"
	add_child(far)
	far.setup(flow.models)


## Fahrzeugarten für den Verkehrsfluss: [Modell, Länge, Breite, Anteil, Art (TrafficFlow.CAR ..), Dienst (-1 keiner),
## Farbe, bei Lkw dazu die Achsen]. Anteile der Dienste: 3 % Taxis, 0,7 % Streifenwagen, 0,5 % Rettungswagen, 0,25 % Feuerwehr.
func _flow_models() -> Array:
	var res: Array = []
	for m in MODELS:
		res.append([m, float(LENGTHS.get(m, 4.4)), 2.0 if m in VAN else 1.82, float(MODEL_SHARE.get(m, 0.1)), 1 if m in VAN else 0, -1, Color.WHITE])
	for d in [[ServiceCar.Service.TAXI, 0.03], [ServiceCar.Service.POLICE, 0.007], [ServiceCar.Service.AMBULANCE, 0.005], [ServiceCar.Service.FIRE, 0.0025]]:
		var f := ServiceCar.model_for(int(d[0]))
		res.append([f, float(LENGTHS.get(f, 4.7)), 2.0 if f in VAN else 1.85, float(d[1]), 1 if f in VAN else 0, int(d[0]), ServiceCar.PAINT[int(d[0])]])
	var man: Variant = JSON.parse_string(FileAccess.get_file_as_string(CarModel.DIR + "MANIFEST.json"))
	for t in TRUCKS:
		var file := String(t[0])
		if not (man is Dictionary and man.has(file) and ResourceLoader.exists(CarModel.DIR + file)):
			continue
		var e: Dictionary = man[file]
		res.append([file, float(e["length"]), float(e.get("width", 2.55)), 0.0, int(t[1]), -1, Color.WHITE, _truck_axles(e)])
	flow.truck_colors = TRUCK_COLORS
	return res


## Achsen eines Lkw für das Fernbild, Wege ab Stoßfänger: f = Überhang vorn, b = Radstand, o = Vorderachse bis Ursprung. Mit
## Auflieger dazu j = Ursprung bis Drehpunkt, t = Stoßfänger bis Aufliegerachse
static func _truck_axles(e: Dictionary) -> Dictionary:
	var ax: Dictionary = e["axle_z"]
	var af := -float(ax["front"])
	var fe := -float(e["bbox_min"][2])
	var r := {"f": fe - af, "b": af + float(ax.get("middle", ax.get("rear", af))), "o": af}
	if e.has("joint_z"):
		r["j"] = float(e["joint_z"])
		r["t"] = fe + float(e["joint_z"]) + float(e["joint_to_rear_axle"])
	return r


func next_id() -> int:
	_next_id += 1
	return _next_id


## Hängt den Graphen einer geladenen Kachel an (Knoten gleicher Position werden verschmolzen).
## Ampeln mit Haltelinie für die Straßenbahn: Zelle (50 m) -> [[Ort, Fahrtrichtung, Phase, Umlauf], ...]
var _sig_cells := {}


func signals_at(p: Vector2) -> Array:
	return _sig_cells.get(Vector2i(floori(p.x / 50.0), floori(p.y / 50.0)), [])


func _index_signals(first_edge: int, ids: Array) -> void:
	for id in ids:
		for a in nodes[id]["app"]:
			if int(a[0]) < first_edge or int(a[5]) < 0 or (a[7] as Array).is_empty() or int(a[0]) >= edges.size():
				continue
			var pts: Array = edges[int(a[0])]["pts"]
			var end: Array = pts[pts.size() - 1] if int(a[1]) > 0 else pts[0]
			var d := Vector2.from_angle(float(a[2]))
			var at := Vector2(float(end[0]), float(end[1])) - d * float(a[6])
			var item := [at, d, int(a[5]), a[7]]
			for ix in range(floori((at.x - 22.0) / 50.0), floori((at.x + 22.0) / 50.0) + 1):
				for iz in range(floori((at.y - 22.0) / 50.0), floori((at.y + 22.0) / 50.0) + 1):
					var ck := Vector2i(ix, iz)
					if not _sig_cells.has(ck):
						_sig_cells[ck] = []
					_sig_cells[ck].append(item)


## 100-m-Felder, durch die eine Kante läuft, jedes einmal
static func _felder(pts: Array) -> Dictionary:
	var aus := {}
	for i in pts.size() - 1:
		var qa := Vector2(pts[i][0], pts[i][1])
		var qb := Vector2(pts[i + 1][0], pts[i + 1][1])
		var teile := maxi(1, ceili(qa.distance_to(qb) / 50.0))
		for k in teile + 1:
			var q := qa.lerp(qb, float(k) / teile)
			aus[Vector2i(floori(q.x / 100.0), floori(q.y / 100.0))] = true
	return aus


## Im Kachelfaden vorab (tile.gd): Auf dem Hauptfaden hielt das Anhängen eines Kartenteils das Bild bis 25 ms an
static func vorrechnen(graph: Dictionary) -> void:
	for e: Dictionary in graph.get("edges", []):
		e["felder"] = _felder(e["pts"])


func add_graph(graph: Dictionary, key: String = "") -> void:
	if key != "":
		if _graph_keys.has(key):
			return          # Kachel erneut geladen: Graph ist schon da
		_graph_keys[key] = true
	_add_platforms(graph.get("platforms", PackedVector2Array()))
	_wait_flow()
	_dead_cache.clear()
	SignalCtl.tune(graph)                               # im Spiel schon beim Laden der Kachel geschehen (tile.gd)
	var remap := {}
	var ctls: Array = graph.get("ctls", [])
	var base := edges.size()
	for n in graph["nodes"]:
		var p: Array = n["pos"]
		var k := Vector2i(roundi(p[0] * 2.0), roundi(p[2] * 2.0))
		var gid: int
		if _node_keys.has(k):
			gid = _node_keys[k]
			if n.get("signal", false):
				nodes[gid]["signal"] = true
		else:
			gid = nodes.size()
			_node_keys[k] = gid
			nodes.append({"id": gid, "pos": p, "signal": n.get("signal", false), "app": [], "rbl": 0, "jr": 6.0})
		remap[int(n["id"])] = gid
		var nd: Dictionary = nodes[gid]
		if n.has("app"):
			for a in n["app"]:
				var ci := int(a[7])
				var ctl: Array = ctls[ci] if ci >= 0 and ci < ctls.size() else []
				# [globale Kante, d, ang, pri, sign, ph, stop_d, ctl-Array]
				(nd["app"] as Array).append([base + int(a[0]), int(a[1]), float(a[2]), int(a[3]), int(a[4]), int(a[5]), float(a[6]), ctl])
			nd["rbl"] = int(n.get("rbl", 0))
			nd["jr"] = float(n.get("jr", 6.0))
	var no_tun := OS.has_environment("DRESDEN_NOTUNEDGES")
	for e in graph["edges"]:
		if no_tun and e.get("tunnel", false):
			continue
		var ge: Dictionary = e
		ge["a"] = remap[int(e["a"])]
		ge["b"] = remap[int(e["b"])]
		var ei := edges.size()
		edges.append(ge)
		var ow := int(ge["oneway"])
		if ow >= 0:
			_add_out(int(ge["a"]), ei, 1)
		if ow <= 0:
			_add_out(int(ge["b"]), ei, -1)
		_total_len += float(ge["len"])
		var pts: Array = ge["pts"]
		var mid: Array = pts[pts.size() / 2]
		var ck := Vector2i(floori(mid[0] / 100.0), floori(mid[1] / 100.0))
		if not edge_cells.has(ck):
			edge_cells[ck] = []
		edge_cells[ck].append(ei)
		for cq: Vector2i in (ge["felder"] if ge.has("felder") else _felder(pts)):
			if not edge_near_cells.has(cq):
				edge_near_cells[cq] = []
			edge_near_cells[cq].append(ei)
		ge.erase("felder")
	flow.grow(nodes, edges, base)
	_index_signals(base, remap.values())


func _add_out(n: int, ei: int, dir: int) -> void:
	if not out_edges.has(n):
		out_edges[n] = []
	out_edges[n].append([ei, dir])


func degree(n: int) -> int:
	var c := 0
	for o in out_edges.get(n, []):
		c += 1
	return c


## Zufahrt-Eintrag am Knoten für Kante ei in Richtung dir (oder leeres Array)
func approach(node_id: int, ei: int, dir: int) -> Array:
	for a in nodes[node_id]["app"]:
		if int(a[0]) == ei and int(a[1]) == dir:
			return a
	return []


## Querschnitt einer Autobahn-Richtungsfahrbahn (Pipeline: Breite = Streifen × 3,75 m + Standstreifen 2,5 m +
## Randstreifen 0,5 m): (Randstreifen links, Streifenbreite, Standstreifen rechts) oder ZERO, wenn die Breite keinen
## Standstreifen hergibt. Markierung (roads.gd), Spurlage und Spurwechsel der KI richten sich danach.
static func mw_layout(e: Dictionary) -> Vector3:
	if e.has("ab"):
		return e["ab"]                     # gemessen, auch für Rampen (autobahn.gd)
	if not (String(e["cls"]) in ["motorway", "trunk"]) or int(e["oneway"]) == 0:
		return Vector3.ZERO
	var n := maxi(int(e.get("lanes", 1)), 1)
	var dw := float(e["width"]) - float(e.get("pl", 0.0)) - float(e.get("pr", 0.0))
	var sh := dw - float(n) * 3.75 - 0.5
	if sh < 1.5:
		return Vector3.ZERO
	return Vector3(0.5, 3.75, sh)


## Seitlicher Versatz der Fahrspur (rechts der Fahrtrichtung) für Kante e in Richtung dir.
## Berücksichtigt Parkstreifen (pl/pr) und mehrstreifige Straßen (rechte Spur).
func lane_offset(e: Dictionary, dir: int) -> float:
	var w: float = e["width"]
	var pl: float = e.get("pl", 0.0)
	var pr: float = e.get("pr", 0.0)
	# Fahrbahnband in Wegrichtung: [a, b] (positiv = rechts der Wegrichtung)
	var a := -w * 0.5 + pl
	var b := w * 0.5 - pr
	if dir == -1:
		var t := a
		a = -b
		b = -t
	var mwl := mw_layout(e)
	if mwl.y > 0.0:
		# rechter Fahrstreifen links neben dem Standstreifen
		return a + mwl.x + (float(maxi(int(e.get("lanes", 1)), 1)) - 0.5) * mwl.y
	var two_way := int(e["oneway"]) == 0
	if _narrow(e):
		return (a + b) * 0.5          # Gasse: in der Mitte
	if two_way:
		var m := (a + b) * 0.5
		var half := b - m
		if half > 3.6:
			return b - 1.75            # mehrere Spuren: rechte Spur
		return m + half * 0.5
	var width_d := b - a
	if width_d > 4.6:
		return b - 1.75
	return (a + b) * 0.5


## Punkte einer Kante in Fahrtrichtung, auf die Fahrspur versetzt. Rückgabe: Array von Vector3 (x, y, z).
func edge_points(ei: int, dir: int) -> Array:
	var e: Dictionary = edges[ei]
	var pts: Array = e["pts"]
	var seq: Array = []
	if dir == 1:
		seq = pts.duplicate()
	else:
		for i in range(pts.size() - 1, -1, -1):
			seq.append(pts[i])
	var off := lane_offset(e, dir)
	var res: Array = []
	for i in seq.size():
		var t: Vector2
		if i == 0:
			t = Vector2(seq[1][0] - seq[0][0], seq[1][1] - seq[0][1])
		elif i == seq.size() - 1:
			t = Vector2(seq[i][0] - seq[i - 1][0], seq[i][1] - seq[i - 1][1])
		else:
			t = Vector2(seq[i + 1][0] - seq[i - 1][0], seq[i + 1][1] - seq[i - 1][1])
		t = t.normalized()
		var r := Vector2(-t.y, t.x)
		res.append(Vector3(seq[i][0] + r.x * off, seq[i][2], seq[i][1] + r.y * off))
	return res


## Fahrtrichtung beim Verlassen des Knotens entlang Kante ei/dir (Winkel atan2(dz, dx))
func exit_angle(ei: int, dir: int) -> float:
	var pts: Array = edges[ei]["pts"]
	var n := pts.size()
	var p0: Array = pts[0] if dir == 1 else pts[n - 1]
	var acc := 0.0
	var q: Array = p0
	if dir == 1:
		for i in range(1, n):
			acc += Vector2(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]).length()
			q = pts[i]
			if acc > 8.0:
				break
	else:
		for i in range(n - 2, -1, -1):
			acc += Vector2(pts[i][0] - pts[i + 1][0], pts[i][1] - pts[i + 1][1]).length()
			q = pts[i]
			if acc > 8.0:
				break
	return atan2(float(q[1]) - float(p0[1]), float(q[0]) - float(p0[0]))


## Fahrtrichtung beim Einfahren in den Knoten über Kante ei/dir
func entry_angle(ei: int, dir: int) -> float:
	return wrapf(exit_angle(ei, -dir) + PI, -PI, PI)


func _wait_flow() -> void:
	## Hintergrundrechnung abwarten, danach darf der Hauptthread Straßennetz und Fahrzeuglisten ändern
	if _task >= 0:
		WorkerThreadPool.wait_for_task_completion(_task)
		_task = -1


## Läuft die Hintergrundrechnung noch? Dann müsste add_graph auf sie warten (main.gd hängt neue Kacheln dann etwas später an)
func rechnet() -> bool:
	return _task >= 0 and not WorkerThreadPool.is_task_completed(_task)


func _exit_tree() -> void:
	_wait_flow()


func _process(delta: float) -> void:
	if not enabled:
		return
	var t0 := Time.get_ticks_usec()
	_dt += delta
	# Der Rechenschritt läuft, während das Bild entsteht. Ist er noch nicht fertig, wird nur bei größerem Rückstand gewartet.
	if _task < 0 or _dt > 0.2 or WorkerThreadPool.is_task_completed(_task):
		_wait_flow()
		_exchange(_dt)
		var lights := night > 0.3 or rain > 0.5
		_task = WorkerThreadPool.add_task(_work.bind(_dt, cam.global_position if cam else center_pos(), flow.cam_f, lights), true, "Verkehr")
		_dt = 0.0
	prof_main += Time.get_ticks_usec() - t0


## Im Hintergrund: Verkehr weiterrechnen und die Puffer der fernen Fahrzeuge füllen
func _work(dt: float, c: Vector3, fwd: Vector2, lights: bool) -> void:
	var t0 := Time.get_ticks_usec()
	var n := clampi(ceili(dt / 0.05), 1, 4)
	for k in n:
		flow.step(minf(dt, 0.2) / float(n))
	far.fill(flow, c, fwd, lights)
	prof_flow += Time.get_ticks_usec() - t0
	prof_steps += 1


## Mittelpunkt des Verkehrs: der Wagen oder, wer ausgestiegen ist
func center_pos() -> Vector3:
	return walker.global_position if walker else player.global_position


## Zwischen zwei Rechenschritten: Wege der AICar melden, Entscheidungen abholen, Fahrzeuge zwischen nah und fern wechseln
func _exchange(dt: float) -> void:
	var ppos := center_pos()
	var cpos := cam.global_position if cam else ppos
	# Abbilder der zuletzt entlassenen Fahrzeuge stehen jetzt im Puffer
	for c in _leaving:
		(c as Node).queue_free()
	_leaving.clear()
	# Eingaben
	var ct := Vector2(ppos.x, ppos.z)
	if flow.center.distance_to(ct) > 250.0 and flow.settled:
		flow.refill_next = true                         # versetzt (Laden, Neustart an anderer Stelle): Umkreis neu besetzen
	flow.center = ct
	flow.cam_p = Vector2(cpos.x, cpos.z)
	if cam:
		var f3 := -cam.global_transform.basis.z
		var f2 := Vector2(f3.x, f3.z)
		flow.cam_f = f2.normalized() if f2.length() > 0.05 else Vector2(0, -1)
		flow.cam_cos = cos(clampf(deg_to_rad(cam.fov) * 0.95, 1.15, 1.45))
	flow.hour = Timetable.hours
	flow.mw.rain = rain
	flow.net.set_vba(AutobahnTempo.shown(Timetable.hours, rain))
	flow.sig_t = SignalCtl.clock
	flow.level = float(target_count) / 100.0
	if target_count != _level_was:
		if target_count == 0 or (_level_was > 0 and target_count < _level_was):
			flow.clear_all()                            # Menüwahl wirkt sofort, der Bestand baut sich neu auf
			flow.refill()
		_level_was = target_count
	if flow.refill_next:
		flow.refill_next = false
		flow.clear_all()
		flow.refill()
	_solids_update(dt)
	_ped_motion(dt)
	# AICar abgleichen
	for i in range(cars.size() - 1, -1, -1):
		var c: AICar = cars[i]
		if c.slot >= 0:
			if c.wrecked or c.dead or c.standing():
				flow.remove(c.slot)
				c.slot = -1
			elif flow.mode[c.slot] != TrafficFlow.GUIDED:
				c.slot = -1
				c.dead = true
				c.death = "patt"
			else:
				c.sync(flow, dt)
		elif not c.wrecked and not c.dead and not c.standing():
			_reenter(c, dt)
	parking.update(dt)
	_retire(ppos, cpos)
	_bestand_t += dt
	_promote_near(cpos, ppos)
	# Busse, Einsatzfahrten, Fremdunfälle
	spawn_timer -= dt
	bus_timer -= dt
	var n_bus := 0
	emergency.clear()
	for c in cars:
		if (c as AICar).is_bus:
			n_bus += 1
		elif c is ServiceCar and (c as ServiceCar).mission and not (c as ServiceCar).on_scene:
			emergency.append(c)
	if accidents_enabled and target_count > 0:
		_accident_tick(dt, ppos)
	if OS.has_environment("DRESDEN_SERVICE_SHOW") and int(stats.get("show", 0)) == 0 and flow.settled:
		# Diagnose: je ein Streifenwagen, Rettungswagen und Feuerwehrfahrzeug in der Nähe aufstellen
		stats["show"] = 1
		for k in [ServiceCar.Service.POLICE, ServiceCar.Service.AMBULANCE, ServiceCar.Service.FIRE]:
			_spawn_service_near(k, ppos, 40.0, 160.0, Vector2(ppos.x + 2500.0, ppos.z))
	if target_count > 0:
		_mission_t -= dt * day_factor(Timetable.hours)
		if _mission_t <= 0.0:
			# jedes fünfte Einsatzfahrzeug ist mit Blaulicht unterwegs, am Tag also etwa alle zwei bis vier Minuten eines
			_mission_t = rng.randf_range(100.0, 230.0)
			var kind: int = [ServiceCar.Service.POLICE, ServiceCar.Service.POLICE, ServiceCar.Service.AMBULANCE, ServiceCar.Service.AMBULANCE, ServiceCar.Service.FIRE][rng.randi() % 5]
			if _spawn_service_near(kind, ppos, 180.0, 330.0, Vector2(ppos.x, ppos.z) + Vector2.from_angle(rng.randf() * TAU) * rng.randf_range(1500.0, 3000.0)) == null:
				_mission_t = 3.0
	if (n_bus < bus_target or (_bus_tt and bus_target > 0 and n_bus < 20)) and bus_timer <= 0.0 and not bus_routes.is_empty():
		bus_timer = 1.5 if not _bus_tt else 0.6
		_try_spawn_bus(ppos)
	far.push()
	if stat_on:
		_stat(dt)


## AICar entfernen: verunglückt, verirrt oder zu weit weg. Normale Fahrzeuge verschwinden nicht, sie fahren als fernes
## Abbild weiter.
func _retire(ppos: Vector3, cpos: Vector3) -> void:
	for i in range(cars.size() - 1, -1, -1):
		var c: AICar = cars[i]
		var cp := c.world_pos()
		var sc := c as ServiceCar
		if c is BusCar and (c as BusCar).mitfahrt:
			continue                                 # der Spieler sitzt darin, mitfahrt.gd lässt ihn erst aussteigen
		if c.dead and sc != null and sc.mission and not sc.on_scene and c.death in ["routenende", "festgefahren", "patt"]:
			# Einsatzfahrzeug kommt nicht weiter (Sackgasse, Stau): bleibt mit Blaulicht stehen, statt zu verschwinden
			c.dead = false
			sc.arrive()
			continue
		# waagerecht gemessen wie beim Hereinholen, sonst wechselt ein Wagen unter einer hohen Kamera jedes Bild hin und her
		var d := minf(Vector2(cp.x - cpos.x, cp.z - cpos.z).length(), Vector2(cp.x - ppos.x, cp.z - ppos.z).length())
		if not c.dead and c.slot >= 0 and flow.ext[c.slot] == 0 and not c.pinned:
			if d > NEAR_OUT + minf(c.speed, 25.0) * 0.6 and not _near_siren(cp):
				_demote(c)
				cars.remove_at(i)
			continue
		var far_r := 560.0 if c.is_bus else 460.0
		if sc != null and sc.mission:
			far_r = 1000.0                           # Einsatzfahrzeuge auf dem Weg zur Unfallstelle bleiben
		var gone := d > far_r
		if c.dead or gone or (terrain.has_method("has_ground") and not terrain.has_ground(cp.x, cp.z)):
			var why := c.death if c.dead else ("weit" if gone else "kein_boden")
			stats[why] = int(stats.get(why, 0)) + 1
			if sc != null and OS.has_environment("DRESDEN_UNFALL"):
				print("EINSATZ entfernt: %s (%s), Einsatz %s" % [str(sc.service), why, str(sc.mission)])
			c.release()
			c.queue_free()
			cars.remove_at(i)


## Fahrzeug auf Platz i der Szene, null = nur fernes Abbild
func car_at(i: int) -> AICar:
	for c in cars:
		if (c as AICar).slot == i:
			return c
	return null


## Fahrzeug auf Platz i ganz aus dem Verkehr nehmen (eingeparkt)
func take_out(i: int) -> void:
	var c := car_at(i)
	if c == null:
		far.hide_slot(i)
		flow.remove(i)
		return
	c.release()
	c.queue_free()
	cars.erase(c)


func _near_siren(p: Vector3) -> bool:
	for e in emergency:
		if is_instance_valid(e) and (e as AICar).pos.distance_squared_to(p) < 80.0 * 80.0:
			return true
	return false


var _bestand_t := 0.0              # Spielzeit, in der ersten Sekunde entsteht der nahe Verkehr auf einmal
var _bestand_ort := Vector3.ZERO   # Kamera beim letzten Holen, ein Sprung füllt neu


func _promote_near(cpos: Vector3, ppos: Vector3) -> void:
	## Nahe Fahrzeuge des Verkehrsflusses als AICar in die Szene holen, die nächsten zuerst
	var pv := Vector3.ZERO
	if player is RigidBody3D and walker == null:
		pv = (player as RigidBody3D).linear_velocity
	var best: Array = []
	var sirens: Array = []
	for e in emergency:
		if is_instance_valid(e) and (e as AICar).pos.distance_to(cpos) < 260.0:
			sirens.append((e as AICar).pos)
	for i in flow.hi:
		if flow.mode[i] != TrafficFlow.FLOW:
			continue
		var p := flow.net.at(flow.lane[i], flow.s[i])
		var dx := p.x - cpos.x
		var dz := p.z - cpos.z
		var d := sqrt(dx * dx + dz * dz)
		if d > 190.0:
			for q in sirens:
				if (q as Vector3).distance_squared_to(p) < 60.0 * 60.0:
					best.append([d, i])
			continue
		# schnell Entgegenkommende früher
		var dir := flow.net.dir_at(flow.lane[i], flow.s[i]) * flow.v[i]
		var clo := -((dir.x - pv.x) * dx + (dir.y - pv.z) * dz) / maxf(d, 1.0)
		if d < NEAR_IN + clampf(clo, 0.0, 70.0) * 0.55:
			best.append([d, i])
	if best.is_empty():
		return
	best.sort_custom(func(a, b): return a[0] < b[0])
	var n := MAKE_PER_FRAME
	if _bestand_t < 1.0 or cpos.distance_to(_bestand_ort) > 60.0:
		# Neustart oder Kamerasprung: hinter dem Ladebild alles auf einmal (65 ms). Ist das Bild schon zu sehen, stehen bis dahin die fernen Abbilder da
		n = 3 if Ladetakt.an else 12
	elif float(best[0][0]) > 60.0:
		n = 1                                           # weit genug weg, ein Modell kostet 3 bis 6 ms
	_bestand_ort = cpos
	for k in mini(n, best.size()):
		_promote(int(best[k][1]))


func _promote(i: int) -> AICar:
	## Aus dem Platz i des Verkehrsflusses wird ein AICar an genau derselben Stelle
	var m: Array = flow.models[flow.model[i]]
	var col := flow.color[i]
	far.hide_slot(i)
	flow.mode[i] = TrafficFlow.GUIDED
	var car: AICar
	if int(m[5]) >= 0:
		var sc := ServiceCar.new()
		car = sc
		add_child(sc)
		sc.setup_service(self, int(m[5]), 0, 1, 0.0, false, Vector2.INF, i)
	else:
		car = TruckCar.new() if int(m[4]) >= TrafficFlow.TRUCK else AICar.new()
		add_child(car)
		car.setup(self, String(m[0]), col, 0, 1, 0.0, i)
	car.reset_physics_interpolation()
	cars.append(car)
	return car


func _demote(c: AICar) -> void:
	c.leave_to_flow(flow)
	c.set_physics_process(false)
	c.collision_layer = 0
	_leaving.append(c)


## Bus oder Einsatzfahrzeug auf Kante edge in Richtung dir bei Bogenlänge s einordnen. Rückgabe Platz oder -1
func enter(car: AICar, edge: int, dir: int, s: float) -> int:
	var de := edge * 2 + (0 if dir == 1 else 1)
	var net := flow.net
	net.ensure_node(net.dir_node(de))
	net.ensure_edge(de)
	flow._fit()
	var p := _point_at(edge_points(edge, dir), s)
	for k in net.de_n[de]:
		var l := net.de_lane[de] + k
		var q := net.project(l, p.x, p.z)
		var i := flow.put(l, q.x + car.front_ext, car.length, car.width, car.flow_kind(), 5.0)
		if i >= 0:
			car.slot = i
			car.give_driver(i)
			if flow.ext[i] == 0:
				flow.refresh(i)
			else:
				car._extend_plan(flow)
			return i
	return -1


## Ist auf der Fahrbahn Platz für ein Fahrzeug der Länge L? Vor dem Aufbau eines Modells prüfen, das kostet Zeit.
func room(edge: int, dir: int, s: float, L: float) -> bool:
	var de := edge * 2 + (0 if dir == 1 else 1)
	var net := flow.net
	net.ensure_edge(de)
	flow._fit()
	var p := _point_at(edge_points(edge, dir), s)
	for k in net.de_n[de]:
		var l := net.de_lane[de] + k
		var x := net.project(l, p.x, p.z).x + L * 0.5
		var f := flow._first_ahead(l, x)
		var r := flow.behind[f] if f >= 0 else flow.l_last[l]
		if (f < 0 or flow.s[f] - flow.ln[f] - x > 5.5) and (r < 0 or x - L - flow.s[r] > 5.5):
			return true
	return false


## Fußgänger auf der Fahrbahn mit ihrer Gehrichtung. Peds nennt nur die Orte. Die Bewegung ergibt sich aus dem vorigen Stand:
## Autofahrer müssen wissen, ob jemand auf ihre Spur zugeht oder sie schon verlassen hat.
var ped_p := PackedVector3Array()
var ped_v := PackedVector2Array()
var _ped_age := 0.0


func _ped_motion(dt: float) -> void:
	_ped_age += dt
	if _ped_age < 0.2:
		return
	var now := Peds.on_road_pts.duplicate()
	var vel := PackedVector2Array()
	vel.resize(now.size())
	for i in now.size():
		var best := 0.36 + _ped_age * _ped_age * 4.0
		for j in ped_p.size():
			var d := Vector2(now[i].x - ped_p[j].x, now[i].z - ped_p[j].z)
			if d.length_squared() < best:
				best = d.length_squared()
				vel[i] = d / _ped_age
	ped_p = now
	ped_v = vel
	_ped_age = 0.0


## Der Wrack-Modus von AICar meldet sich hierüber ab. Kreuzungen führt jetzt der Verkehrsfluss, es ist nichts zu tun.
func unregister(_node_id: int, _c: AICar) -> void:
	pass


func _reenter(c: AICar, _d: float) -> void:
	## Nach einem Unfall wieder fahrbereit: auf der Bahn einordnen, auf der es steht
	var fw := Vector2(-sin(c.heading), -cos(c.heading))
	var net := flow.net
	var hit := net.under(c.pos.x, c.pos.z, fw, 4.5)
	if hit.is_empty():
		c.lost_t += _d
		if c.lost_t > 20.0 and flow.hidden(c.pos.x, c.pos.z):       # bis dahin bleibt er stehen, wo er ist
			c.dead = true
			c.death = "verirrt"
		return
	var l: int = hit[0]
	var i := flow.put(l, float(hit[1]) + c.front_ext, c.length, c.width, c.flow_kind(), 0.5)
	if i < 0:
		return                                          # dort steht jemand: kurz warten
	c.lost_t = 0.0
	flow.lat[i] = float(hit[2])
	c.give_driver(i)
	if flow.ext[i] == 0:
		flow.refresh(i)
	else:
		c._extend_plan(flow)
	c.slot = i
	c.attach(true)


var _pl_at := Vector3.INF      # dort war der Spieler (Wagen oder zu Fuß) beim letzten Mal


# --- Hindernisse außerhalb des Verkehrsflusses ----------------------------------------------------
func _solids_update(dt: float) -> void:
	## Spieler, Wracks, stehende Einsatzfahrzeuge und Straßenbahnen für AICar (jedes Bild) und Verkehrsfluss (alle 0,2 s)
	solids.clear()
	var fl := not ignore_player and player is RigidBody3D
	flow.player_in = []
	if not fl:
		_pl_at = Vector3.INF
	if fl:
		var b := player.global_transform.basis
		var fw := Vector2(-b.z.x, -b.z.z).normalized()
		var v := (player as RigidBody3D).linear_velocity
		var q := player.global_position
		var me := center_pos()
		if _pl_at == Vector3.INF or me.distance_to(_pl_at) > 8.0 + v.length() * dt * 2.0:
			flow.fresh = true                            # geladen oder versetzt: Niemand darf so dicht hinter ihm sein, dass er auffährt
			_solid_t = 0.0
		_pl_at = me
		solids.append([player, q.x, q.z, q.y, fw.x, fw.y, 2.35, 0.95, v.x, v.z])
		player_still = player_still + dt if v.length() < 0.4 and not flow.pl_queue else 0.0
		var along := v.x * fw.x + v.z * fw.y
		if along > -0.5:
			flow.player_in = [q.x, q.z, fw.x, fw.y, along, 2.35, 0.95, player_still]
	for c in cars:
		var a := c as AICar
		if a.slot >= 0 and not a.wrecked:
			continue
		var q := a.world_pos()
		var v := a.velocity()
		var h := a.heading
		if a.wrecked and a.wreck != null and is_instance_valid(a.wreck):
			var bz := a.wreck.global_transform.basis.z
			h = atan2(bz.x, bz.z)
		solids.append([a, q.x, q.z, q.y, -sin(h), -cos(h), a.length * 0.5, a.width * 0.5, v.x, v.z])
	_solid_t -= dt
	var full := _solid_t <= 0.0
	var list: Array = []
	if full:
		_solid_t = 0.2
		for o in solids:
			list.append([o[1], o[2], o[4], o[5], o[6], o[7], Vector2(o[8], o[9]).dot(Vector2(o[4], o[5])), 0, 0, 0.0, o[3]])
	if trams:
		for t in trams.trams:
			var tu := t as TramUnit
			if tu.dead or tu.bodies.is_empty():
				continue
			var hp := (tu.bodies[0] as Node3D).global_position
			var d := hp.distance_to(center_pos())
			if d > 420.0:
				continue
			if d < 200.0 or _near_siren(hp):              # Einsatzfahrten sind auch weiter weg eigene Fahrzeuge und fahren an Schlangen vorbei
				for i in tu.bodies.size():
					var n := tu.bodies[i] as Node3D
					var bz := n.global_transform.basis.z
					var q := n.global_position
					solids.append([n, q.x, q.z, q.y, -bz.x, -bz.z, tu.sec_half[i], LaneLayout.BODY, -bz.x * tu.speed, -bz.z * tu.speed])
			if full:
				var id := tu.get_instance_id()
				tu.sees(flow.tram_gap.get(id, []))
				for i in tu.bodies.size():
					var n := tu.bodies[i] as Node3D
					var bz := n.global_transform.basis.z
					list.append([n.global_position.x, n.global_position.z, -bz.x, -bz.z, tu.sec_half[i], LaneLayout.BODY, tu.speed, 0, id, 0.0, n.global_position.y])
				if tu.boarding():
					if tu.island < 0.0:
						tu.island = _island_beside(tu)
					for i in tu.bodies.size():
						var n := tu.bodies[i] as Node3D
						var bz := n.global_transform.basis.z
						list.append([n.global_position.x, n.global_position.z, -bz.x, -bz.z, tu.sec_half[i] + 1.5, 1.35, 0.0, 2, id, tu.island, n.global_position.y])
				# Fahrweg der nächsten Sekunden freihalten: Bahnen haben Vorrang und bremsen schlecht. Bis zum Ende ihres
				# Bremswegs sieht sie außerdem nach, ob vor ihr jemand auf dem Gleis steht. Wartet sie auf Querverkehr, fährt
				# niemand neu davor ein, sonst käme sie bei dichtem Verkehr nie los.
				var keep := tu.speed * 3.2 + 5.0 if tu.speed > 0.5 else (10.0 if tu.waits_cross() else 0.0)
				var ahead := trams.path_ahead(tu, maxf(keep, tu.speed * tu.speed / 2.4 + 16.0), 4.0)
				for k in ahead.size():
					var f: Array = ahead[k]
					var gone := float(k + 1) * 4.0
					var half := 2.2
					if k == 0:
						f = [f[0] - f[2], f[1] - f[3], f[2], f[3], f[4]]      # das erste Stück beginnt schon an der Front
						gone = 3.0
						half = 3.2
					var k0 := maxi(k - 1, 0)
					var k1 := mini(k + 1, ahead.size() - 1)
					var bend := Vector2(ahead[k0][2], ahead[k0][3]).angle_to(Vector2(ahead[k1][2], ahead[k1][3])) / (4.0 * float(maxi(k1 - k0, 1)))
					list.append([f[0], f[1], f[2], f[3], half, 1.5, gone / maxf(tu.speed, 1.5), 1 if gone < keep + 4.0 else 3, id, tu.dist + gone, f[4], bend])
	if full:
		for q in Peds.on_road_pts:
			list.append([q.x, q.z, 0.0, 1.0, 0.4, 1.0, 0.0, TrafficFlow.PERSON, 0, 0.0, q.y])
		flow.new_blk = list


## Bahnsteigkanten einer Kachel, um Inseln neben dem Gleis zu erkennen
func _add_platforms(pts: PackedVector2Array) -> void:
	for p in pts:
		var k := Vector2i(floori(p.x / 10.0), floori(p.y / 10.0))
		if not _plat.has(k):
			_plat[k] = PackedVector2Array()
		_plat[k].append(p)


## Seitlicher Abstand (m, ab Gleismitte nach rechts) der nächsten Bahnsteigkante neben der haltenden Bahn, 99 ohne Bahnsteig
func _island_beside(tu: TramUnit) -> float:
	var res := 99.0
	for i in tu.bodies.size():
		var n := tu.bodies[i] as Node3D
		var bz := n.global_transform.basis.z
		var d := Vector2(-bz.x, -bz.z).normalized()
		var c := Vector2(n.global_position.x, n.global_position.z)
		for cx in range(floori(c.x / 10.0) - 1, floori(c.x / 10.0) + 2):
			for cz in range(floori(c.y / 10.0) - 1, floori(c.y / 10.0) + 2):
				for p in _plat.get(Vector2i(cx, cz), PackedVector2Array()):
					var y := d.cross(p - c)
					if absf(d.dot(p - c)) < tu.sec_half[i] + 1.0 and y > 0.9:
						res = minf(res, y)
	return res


# --- Übersicht für andere Skripte -------------------------------------------------------------------
## Kennung eines Fahrzeugs im Verkehrsfluss: Platz und Zeitpunkt des Einsetzens (Plätze werden wieder vergeben)
func vehicle_id(i: int) -> int:
	return i * 100000 + int(flow.born[i] * 10.0) % 100000


## Alle Fahrzeuge als [Kennung, Ort (x, z), Tempo, Straßenklasse]
func all_vehicles() -> Array:
	_wait_flow()
	var res: Array = []
	var near := {}
	for c in cars:
		if (c as AICar).slot >= 0:
			near[(c as AICar).slot] = c
	for i in flow.hi:
		var m := flow.mode[i]
		if m != TrafficFlow.FLOW and m != TrafficFlow.GUIDED:
			continue
		var l := flow.lane[i]
		var de := flow.net.l_de[l] if flow.net.l_de[l] >= 0 else flow.net.l_de[flow.net.c_to[l]]
		var p := flow.net.at(l, flow.s[i])
		res.append([vehicle_id(i), Vector2(p.x, p.z), flow.v[i], String(edges[de >> 1]["cls"])])
	return res


## Längste Schlange stehender Fahrzeuge
func longest_queue() -> int:
	_wait_flow()
	var best := 0
	for i in flow.hi:
		if flow.mode[i] == TrafficFlow.FREE or flow.v[i] > 1.0 or flow.why[i] != 1:
			continue
		var j := flow.lead[i]
		var n := 1
		while j >= 0 and n < 80 and flow.v[j] < 1.0:
			n += 1
			j = flow.lead[j] if flow.why[j] == 1 else -1
		best = maxi(best, n)
	return best


## Fahrzeuge als Punkte auf der Minikarte zeichnen: cp Mitte (Welt), sc Bildpunkte je Meter, rot Drehung
func draw_dots(on: CanvasItem, cp: Vector3, sc: float, col: Color) -> void:
	## Punkte in Kartenmetern um cp, sc sind Bildpunkte je Meter
	if far == null:
		return
	if _dot_tex == null:
		# Kleine Scheibe als Bild: Gleiche Bilder fasst Godot zu einem Aufruf zusammen, jeder Kreis wäre einer für sich
		var img := Image.create_empty(16, 16, false, Image.FORMAT_RGBA8)
		for y in 16:
			for x in 16:
				img.set_pixel(x, y, Color(1, 1, 1, clampf(8.0 - Vector2(x - 7.5, y - 7.5).length(), 0.0, 1.0)))
		_dot_tex = ImageTexture.create_from_image(img)
	var reach := 400.0 / sc
	var r := 2.1 / sc
	for k in range(0, far.dots.size(), 2):
		var x: float = far.dots[k]
		var z: float = far.dots[k + 1]
		if absf(x - cp.x) < reach and absf(z - cp.z) < reach:
			on.draw_texture_rect(_dot_tex, Rect2(x - r, z - r, r * 2.0, r * 2.0), false, col)


var _dot_tex: ImageTexture


# --- Verkehrsstatistik (Prüfstand): Umgebungsvariable DRESDEN_TRAFFICSTAT=1 ------------------------------
var stat_on := OS.has_environment("DRESDEN_TRAFFICSTAT")
var _stat_t := 0.0
var _stat_rep := 0.0
var _stat_b := {}          # Limit-Klasse -> [n, Summe v, Summe v frei, n frei, Summe Wunsch]
var _stat_x := {"n": 0, "links": 0, "brems": 0, "hart": 0, "luecke_n": 0, "luecke_s": 0.0, "luecke_min": 9.0, "dicht": 0}
var _stat_seen := {}


func _stat(delta: float) -> void:
	## Stichprobe alle 0,5 s: Geschwindigkeit je Tempolimit-Klasse (alle / frei fahrende), Zeitlücken beim Folgen,
	## Bremsanteile, Anteil links fahrender; alle 60 s eine Zeile. Dazu einmal je Fahrzeug die Fahrer-Eigenart.
	_stat_t += delta
	_stat_rep += delta
	if _stat_t >= 0.5:
		_stat_t = 0.0
		for c in cars:
			var ac := c as AICar
			if ac.wrecked or ac.dead:
				continue
			if not _stat_seen.has(ac.uid):
				_stat_seen[ac.uid] = [ac.kind, ac.drive_fac, ac.t_gap, ac.accel, ac.brake_comf, ac.a_lat, ac.react_t, ac.v_free * 3.6]
			var want: float = ac.v_cruise * 3.6
			var k := "≤20" if want < 24.0 else ("30" if want < 40.0 else ("50" if want < 62.0 else ("60–80" if want < 92.0 else ("100" if want < 112.0 else "120+"))))
			if not _stat_b.has(k):
				_stat_b[k] = [0, 0.0, 0.0, 0, 0.0]
			var b: Array = _stat_b[k]
			b[0] += 1
			b[1] += ac.speed * 3.6
			b[4] += want
			if ac._limit == "" and ac.speed > 2.0:
				b[2] += ac.speed * 3.6
				b[3] += 1
			_stat_x["n"] += 1
			if ac.lane_shift > 1.0:
				_stat_x["links"] += 1
			if ac._acc < -0.9:
				_stat_x["brems"] += 1
			if ac._acc < -4.4:
				_stat_x["hart"] += 1
			if ac._lead_ok and ac.speed > 5.0 and ac._lead_gap < ac.speed * 3.0:
				var tg: float = ac._lead_gap / ac.speed
				_stat_x["luecke_n"] += 1
				_stat_x["luecke_s"] += tg
				_stat_x["luecke_min"] = minf(float(_stat_x["luecke_min"]), tg)
				if tg < 0.6:
					_stat_x["dicht"] += 1
	if _stat_rep >= 60.0:
		_stat_rep = 0.0
		var line := "VERKEHRSSTAT Tempo je Wunschklasse (n, Ø alle, Ø frei, Ø Wunsch km/h):"
		for k in ["≤20", "30", "50", "60–80", "100", "120+"]:
			if _stat_b.has(k):
				var b: Array = _stat_b[k]
				line += " [%s: %d, %.0f, %.0f, %.0f]" % [k, b[0], b[1] / maxf(b[0], 1), b[2] / maxf(b[3], 1), b[4] / maxf(b[0], 1)]
		print(line)
		var n := maxf(float(_stat_x["n"]), 1.0)
		print("VERKEHRSSTAT links %.1f %% · bremst %.1f %% · hart (>4,4 m/s²) %.2f %% · Zeitlücke Ø %.2f s, min %.2f s, unter 0,6 s: %.1f %% von %d" % [
			100.0 * _stat_x["links"] / n, 100.0 * _stat_x["brems"] / n, 100.0 * _stat_x["hart"] / n,
			float(_stat_x["luecke_s"]) / maxf(float(_stat_x["luecke_n"]), 1.0), float(_stat_x["luecke_min"]),
			100.0 * _stat_x["dicht"] / maxf(float(_stat_x["luecke_n"]), 1.0), int(_stat_x["luecke_n"])])
		var fac: Array = []
		var kinds := [0, 0, 0, 0]
		var sums := [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
		for u in _stat_seen:
			var d: Array = _stat_seen[u]
			kinds[int(d[0])] += 1
			fac.append(float(d[1]))
			for j in 6:
				sums[j] += float(d[2 + j])
		fac.sort()
		var m := fac.size()
		if m > 0:
			var slow := 0
			var fast := 0
			for f in fac:
				if f < 0.93:
					slow += 1
				elif f > 1.08:
					fast += 1
			print("VERKEHRSSTAT Fahrer %d (Pkw %d, Transporter %d, Lkw %d, Bus %d): Faktor 5/50/95 %% = %.2f/%.2f/%.2f, unter 0,93: %.0f %%, über 1,08: %.0f %% · Ø Zeitlücke %.2f s, Beschl. %.2f, Bremsen %.2f, quer %.2f m/s², Reaktion %.2f s, Wunsch frei %.0f km/h" % [
				m, kinds[0], kinds[1], kinds[2], kinds[3], fac[int(m * 0.05)], fac[m / 2], fac[mini(int(m * 0.95), m - 1)],
				100.0 * slow / m, 100.0 * fast / m, sums[0] / m, sums[1] / m, sums[2] / m, sums[3] / m, sums[4] / m, sums[5] / m])


## Verkehrsstärke im Tagesgang als Anteil der Spitzenstunde
static func day_factor(h: float) -> float:
	var hh := fposmod(h, 24.0)
	var i := int(hh)
	return lerpf(float(TrafficFlow.DAY_CURVE[i]), float(TrafficFlow.DAY_CURVE[(i + 1) % 24]), hh - float(i))


func _spawn_service_near(kind: int, at: Vector3, r0: float, r1: float, target: Vector2) -> ServiceCar:
	## Einsatzfahrzeug auf einer Straße im Abstand r0..r1 um at, Ziel target
	var routes := 0
	var target_d := Vector2(at.x, at.z).distance_to(target)
	for attempt in 80:
		var ang := rng.randf() * TAU
		var rad := rng.randf_range(r0, r1)
		var ck := Vector2i(floori((at.x + cos(ang) * rad) / 100.0), floori((at.z + sin(ang) * rad) / 100.0))
		var cell: Array = edge_cells.get(ck, [])
		if cell.is_empty():
			continue
		var ei: int = cell[rng.randi_range(0, cell.size() - 1)]
		var e: Dictionary = edges[ei]
		if float(e["len"]) < 30.0 or String(e["cls"]) in ["footway", "path", "service", "living_street"] or _narrow(e):
			continue
		var pts1 := edge_points(ei, 1)
		var mid := _point_at(pts1, float(e["len"]) * 0.5)
		var ow := int(e["oneway"])
		# Richtung zum Einsatzort
		var a0 := _point_at(pts1, 2.0)
		var toward := Vector2(target.x - mid.x, target.y - mid.z).dot(Vector2(mid.x - a0.x, mid.z - a0.z)) >= 0.0
		var dir := 1 if toward else -1
		if (dir == 1 and ow < 0) or (dir == -1 and ow > 0):
			dir = -dir
		var pts := edge_points(ei, dir)
		var s := float(e["len"]) * 0.5
		var p := _point_at(pts, s)
		var pos := Vector3(p.x, p.y, p.z)
		if not _spawn_ok(pos, player.global_position, 14.0) or not room(ei, dir, s, 6.0):
			continue
		# nur dort starten, von wo ein Weg zum Einsatzort führt, sonst endet die Fahrt in einer Sackgasse
		# (ferne Ziele liegen oft außerhalb der geladenen Kacheln: dort genügt ein Weg in die Richtung, ein Versuch je Aufruf)
		routes += 1
		if routes > (4 if target_d < 600.0 else 1):
			return null
		route_to(int(e["b"]) if dir == 1 else int(e["a"]), target, 3500, ei)
		if route_rest > maxf(90.0, target_d * 0.5):
			continue
		var sc := ServiceCar.new()
		add_child(sc)
		sc.setup_service(self, kind, ei, dir, s, true, target)
		if sc.dead:
			sc.queue_free()                          # gerade kein Platz
			continue
		cars.append(sc)
		return sc
	return null


func _edge_at(p: Vector3, fwd: Vector3) -> Array:
	## Kante, Fahrtrichtung und Bogenlänge an einem Punkt auf der Fahrbahn: [kante, richtung, s] oder []
	var best := 9.0
	var res: Array = []
	var ck := Vector2i(floori(p.x / 100.0), floori(p.z / 100.0))
	for dx in range(-1, 2):
		for dz in range(-1, 2):
			for ei in edge_near_cells.get(ck + Vector2i(dx, dz), []):
				var e: Dictionary = edges[int(ei)]
				for dir in [1, -1]:
					var ow := int(e["oneway"])
					if (dir == 1 and ow < 0) or (dir == -1 and ow > 0):
						continue
					var pts := edge_points(int(ei), dir)
					var acc := 0.0
					for i in pts.size() - 1:
						var a3: Vector3 = pts[i]
						var b3: Vector3 = pts[i + 1]
						var ab := Vector2(b3.x - a3.x, b3.z - a3.z)
						var l := ab.length()
						if l < 0.01:
							continue
						var t := clampf(Vector2(p.x - a3.x, p.z - a3.z).dot(ab) / (l * l), 0.0, 1.0)
						var q := Vector2(a3.x, a3.z) + ab * t
						var d := q.distance_to(Vector2(p.x, p.z))
						if d < best and (ab / l).dot(Vector2(fwd.x, fwd.z)) > 0.5:
							best = d
							res = [int(ei), dir, acc + l * t]
						acc += l
	return res


func _spawn_service_behind(kind: int, ei: int, dir: int, s_acc: float, target: Vector2) -> ServiceCar:
	## Einsatzfahrzeug auf derselben Fahrbahn 60–150 m vor der Unfallstelle (in Fahrtrichtung dahinter) einsetzen
	var pts := edge_points(ei, dir)
	for back in [120.0, 90.0, 150.0, 60.0, 40.0]:
		var s := maxf(s_acc - float(back), 6.0)
		if s_acc - s < 25.0:
			continue
		var p := _point_at(pts, s)
		var pos := Vector3(p.x, p.y, p.z)
		if not _spawn_ok(pos, player.global_position, 9.0) or not room(ei, dir, s, 6.0):
			continue
		var sc := ServiceCar.new()
		add_child(sc)
		sc.setup_service(self, kind, ei, dir, s, true, target)
		if sc.dead:
			sc.queue_free()                          # gerade kein Platz
			continue
		cars.append(sc)
		return sc
	return null


func _accident_tick(delta: float, ppos: Vector3) -> void:
	## Fremdunfälle: alle paar Minuten verunglücken zwei Fahrzeuge in der weiteren Umgebung. Sie bleiben liegen,
	## der Verkehr staut sich und umfährt die Stelle, Polizei und Rettungswagen rücken mit Blaulicht an.
	if not accident.is_empty():
		accident["t"] = float(accident["t"]) + delta
		var apos: Vector3 = accident["pos"]
		if OS.has_environment("DRESDEN_UNFALL_SHOT") and not accident.has("shot"):
			# Diagnose: Kamera an die Unfallstelle, Bilder nach 6, 30 und 60 s
			var t_acc := float(accident["t"])
			var stage := int(accident.get("stage", 0))
			if stage < 3 and t_acc > [12.0, 50.0, 75.0][stage]:
				var cam3 := get_node_or_null("AccCam") as Camera3D
				if cam3 == null:
					cam3 = Camera3D.new()
					cam3.name = "AccCam"
					cam3.fov = 60.0
					cam3.far = 1500.0
					add_child(cam3)
				cam3.global_position = apos + Vector3(11.0, 6.0, 11.0)
				cam3.look_at(apos + Vector3(0, 0.8, 0), Vector3.UP)
				cam3.make_current()
				accident["stage"] = stage + 1
				accident["shot_frame"] = Engine.get_process_frames() + 6
			if accident.has("shot_frame") and Engine.get_process_frames() >= int(accident["shot_frame"]):
				get_viewport().get_texture().get_image().save_png("%s/unfall_%d.png" % [OS.get_environment("DRESDEN_UNFALL_SHOT"), int(accident["stage"])])
				accident.erase("shot_frame")
				if int(accident["stage"]) >= 3:
					get_tree().quit()
		var gone := apos.distance_to(ppos) > 700.0
		var qu: Array = accident.get("queue", [])
		if not qu.is_empty() and float(accident["t"]) >= float(qu[0][0]):
			var due: Array = qu.pop_front()
			var at: Array = accident.get("at", [])
			var un: ServiceCar = null
			if at.size() == 3:
				un = _spawn_service_behind(int(due[1]), int(at[0]), int(at[1]), float(at[2]), Vector2(apos.x, apos.z))
			if un == null:
				un = _spawn_service_near(int(due[1]), apos, 120.0, 300.0, Vector2(apos.x, apos.z))
			if un != null:
				(accident["units"] as Array).append(un)
			elif int(accident.get("tries", 0)) < 12:
				# gerade kein geeigneter Startplatz: gleich noch einmal versuchen
				accident["tries"] = int(accident.get("tries", 0)) + 1
				qu.push_front([float(accident["t"]) + 1.0, due[1]])
		if OS.has_environment("DRESDEN_UNFALL") and int(float(accident["t"]) / 10.0) != int((float(accident["t"]) - delta) / 10.0):
			for u in accident["units"]:
				if is_instance_valid(u):
					var su: ServiceCar = u
					print("EINSATZ t=%.0f %s Abstand %.0f m, v %.1f, vor Ort %s, Weg %d, Grenze %s" % [float(accident["t"]), str(su.service),
						Vector2(su.pos.x, su.pos.z).distance_to(Vector2(apos.x, apos.z)), su.speed, str(su.on_scene), su._path.size(), su._limit + (" Versatz %.1f Überhol %.1f" % [su.lane_shift, su._pass_t])])
		if gone or float(accident["t"]) > 210.0 and flow.hidden(apos.x, apos.z):    # nie vor den Augen des Spielers räumen
			for c in accident["cars"]:
				if is_instance_valid(c) and not (c as AICar).dead:
					(c as AICar).dead = true
					(c as AICar).death = "unfall"
			for u in accident["units"]:
				if is_instance_valid(u):
					(u as ServiceCar).end_mission()
			if not gone:
				radio = "Verkehrsfunk: Unfallstelle %s geräumt" % String(accident["name"])
			accident = {}
			accident_timer = rng.randf_range(240.0, 540.0)
		return
	if OS.has_environment("DRESDEN_UNFALL") and int(stats.get("unfall", 0)) == 0 and accident_timer > 30.0:
		accident_timer = 25.0                   # Diagnose: erster Unfall bald
	accident_timer -= delta
	if accident_timer > 0.0:
		return
	accident_timer = 20.0                       # kein geeignetes Fahrzeug: gleich noch einmal versuchen
	var cand := PackedInt32Array()
	for i in flow.hi:
		if flow.mode[i] != TrafficFlow.FLOW or flow.v[i] < 5.0 or flow.net.l_de[flow.lane[i]] < 0 or int(flow.models[flow.model[i]][5]) >= 0 or flow.knd[i] >= TrafficFlow.TRUCK:
			continue
		var p := flow.net.at(flow.lane[i], flow.s[i])
		var d := p.distance_to(ppos)
		if d > 170.0 and d < 420.0:
			cand.append(i)
	if cand.is_empty():
		return
	var sa := cand[rng.randi_range(0, cand.size() - 1)]
	var sb := flow.behind[sa]
	if sb >= 0 and (flow.mode[sb] != TrafficFlow.FLOW or flow.s[sa] - flow.s[sb] > 30.0 or int(flow.models[flow.model[sb]][5]) >= 0 or flow.knd[sb] >= TrafficFlow.TRUCK):
		sb = -1
	var a := _promote(sa)
	var other: AICar = _promote(sb) if sb >= 0 else null
	a.pinned = true
	if other != null:
		other.pinned = true
	var fwd := Vector3(-sin(a.heading), 0.0, -cos(a.heading))
	var hit := a.pos + fwd * a.front_ext + Vector3(0, 0.6, 0)
	a.player_impact(-fwd * rng.randf_range(6.0, 8.5) + Vector3(fwd.z, 0, -fwd.x) * rng.randf_range(-2.0, 2.0), rng.randf_range(-1.6, 1.6), hit, fwd)
	var involved: Array = [a]
	if other != null:
		var of := Vector3(-sin(other.heading), 0.0, -cos(other.heading))
		other.player_impact(of * rng.randf_range(-5.8, -5.2), rng.randf_range(-1.0, 1.0), other.pos + of * other.front_ext + Vector3(0, 0.6, 0), of)
		involved.append(other)
	var nm := ""
	if a.cur_edge >= 0 and a.cur_edge < edges.size():
		nm = String(edges[a.cur_edge].get("name", ""))
	if nm == "":
		nm = "in der Nähe"
	# Einsatzkräfte rücken zeitversetzt auf der Unfallstraße an (von hinten an die Unfallstelle heran)
	var units: Array = []
	var queue: Array = [[rng.randf_range(18.0, 30.0), ServiceCar.Service.POLICE], [rng.randf_range(32.0, 48.0), ServiceCar.Service.AMBULANCE]]
	if rng.randf() < 0.4:
		queue.append([rng.randf_range(45.0, 65.0), ServiceCar.Service.FIRE])
	accident = {"pos": a.pos, "t": 0.0, "cars": involved, "units": units, "name": nm, "queue": queue,
		"at": _edge_at(a.pos, fwd)}
	radio = "Verkehrsfunk: Unfall %s – mit Behinderungen rechnen" % nm
	stats["unfall"] = int(stats.get("unfall", 0)) + 1
	if OS.has_environment("DRESDEN_UNFALL"):
		print("UNFALL %s bei (%.0f, %.0f), %d Fahrzeuge, %d Einsatzfahrzeuge" % [nm, a.pos.x, a.pos.z, involved.size(), units.size()])


func _spawn_ok(pos: Vector3, ppos: Vector3, clear: float) -> bool:
	var d := pos.distance_to(ppos)
	if d < 70.0 or d > 340.0:
		return false
	if cam and d < 220.0:
		var to_p := (pos - cam.global_position).normalized()
		if to_p.dot(-cam.global_transform.basis.z) > 0.45:
			return false
	for c in cars:
		if (c as AICar).world_pos().distance_to(pos) < clear:
			return false
	return true


func _point_at(pts: Array, s: float) -> Vector3:
	var acc := 0.0
	for i in pts.size() - 1:
		var a: Vector3 = pts[i]
		var b: Vector3 = pts[i + 1]
		var l := Vector2(b.x - a.x, b.z - a.z).length()
		if acc + l >= s:
			return a.lerp(b, (s - acc) / maxf(l, 0.001))
		acc += l
	return pts[pts.size() - 1]


## Wer hinter einem stehenden Hindernis keine Lücke im Gegenverkehr findet, bittet darum. Danach hat der Gegenverkehr eine
## Weile Vorrang, damit nicht statt der einen Richtung die andere steht.
func ask_way(o: Object, at: Vector3, fwd: Vector3) -> void:
	var k := o.get_instance_id()
	var now := flow.time
	if way_asked.has(k) and float(way_asked[k][3]) > now:
		return
	way_asked[k] = [Vector2(at.x, at.z), Vector2(fwd.x, fwd.z), now + 7.0, now + 17.0, now + 14.0, 0.0]
	for q in way_asked.keys():
		if float(way_asked[q][3]) < now - 5.0:
			way_asked.erase(q)


func way_open(o: Object) -> bool:
	var g: Array = way_asked.get(o.get_instance_id(), [])
	return not g.is_empty() and float(g[2]) > flow.time and float(g[4]) > flow.time + 4.0


## Ein Wagen fährt gerade auf der Gegenspur am Hindernis vorbei: Der Gegenverkehr wartet, bis er wieder eingeschert ist
func hold_way(o: Object, at: Vector3, fwd: Vector3) -> void:
	var k := o.get_instance_id()
	var now := flow.time
	if not way_asked.has(k):
		way_asked[k] = [Vector2(at.x, at.z), Vector2(fwd.x, fwd.z), now, now + 6.0, now, 0.0]
	var g: Array = way_asked[k]
	g[2] = maxf(float(g[2]), now + 1.0)
	g[5] = now + 0.6


var route_cost := 0.0          # Fahrzeit (s) des zuletzt mit route_to berechneten Wegs
var route_rest := 0.0          # Luftlinie vom Ende dieses Wegs bis zum Ziel (m)


func route_to(from_node: int, target: Vector2, max_nodes: int = 3500, came_edge: int = -1) -> Array:
	## Schnellster Weg (Fahrzeit) vom Knoten zu dem Knoten, der target am nächsten liegt: [[kante, richtung], …].
	## A*-Suche über den Fahrgraphen (für Einsatzfahrzeuge, die gezielt zu einer Unfallstelle fahren).
	## came_edge = Kante, auf der das Fahrzeug ankommt: dort kann es am ersten Knoten nicht wenden.
	var dist := {from_node: 0.0}
	var prev := {}
	var open: Array = [[0.0, 0.0, from_node]]            # [f, g, knoten]
	var done := {}
	var best_n := from_node
	var best_d := INF
	while not open.is_empty() and done.size() < max_nodes:
		# Binärer Heap nach f (vorher lineare Suche: bei 3500 Knoten rund 95 ms im Hauptthread)
		var cur: Array = open[0]
		var last: Array = open.pop_back()
		if not open.is_empty():
			var hi := 0
			var hn := open.size()
			while true:
				var c1 := hi * 2 + 1
				if c1 >= hn:
					break
				if c1 + 1 < hn and float(open[c1 + 1][0]) < float(open[c1][0]):
					c1 += 1
				if float(open[c1][0]) >= float(last[0]):
					break
				open[hi] = open[c1]
				hi = c1
			open[hi] = last
		var n: int = cur[2]
		if done.has(n) or n < 0 or n >= nodes.size():
			continue
		done[n] = true
		var np: Array = nodes[n]["pos"]
		var d := Vector2(float(np[0]), float(np[2])).distance_to(target)
		if d < best_d:
			best_d = d
			best_n = n
		if d < 25.0:
			break
		for o in out_edges.get(n, []):
			var e: Dictionary = edges[int(o[0])]
			var m: int = int(e["b"]) if int(o[1]) == 1 else int(e["a"])
			if m < 0 or m >= nodes.size() or done.has(m) or (n == from_node and int(o[0]) == came_edge):
				continue
			# Zufahrten und Spielstraßen nur, wenn es nicht anders geht
			var slow: bool = e["cls"] in ["service", "living_street"]
			var g := float(cur[1]) + float(e["len"]) / (3.0 if slow else maxf(float(e["speed"]) / 3.6, 6.0))
			if not dist.has(m) or g < float(dist[m]):
				dist[m] = g
				prev[m] = [n, int(o[0]), int(o[1])]
				var mp: Array = nodes[m]["pos"]
				var it: Array = [g + Vector2(float(mp[0]), float(mp[2])).distance_to(target) / 22.0, g, m]
				open.append(it)
				var ci := open.size() - 1
				while ci > 0:
					var pi := (ci - 1) / 2
					if float(open[pi][0]) <= float(it[0]):
						break
					open[ci] = open[pi]
					ci = pi
				open[ci] = it
	var path: Array = []
	var k := best_n
	# bleibt der Weg vor dem Ziel stecken, zählt der Rest als langsamer Umweg
	route_cost = float(dist[best_n]) + (best_d / 5.0 if best_d > 40.0 else 0.0)
	route_rest = best_d
	while prev.has(k):
		var pv: Array = prev[k]
		path.push_front([pv[1], pv[2]])
		k = pv[0]
	return path


func pick_next(node_id: int, from_edge: int, last_tangent: Vector2, goal: Vector2 = Vector2.INF, goal_k: float = 0.0) -> Array:
	## Wählt eine ausgehende Kante (ohne Wende, bevorzugt geradeaus, größere Straßen), Rückgabe [edge, dir] oder [].
	## Mit goal (Fahrtziel, x/z) werden Ausfahrten in Zielrichtung bevorzugt (goal_k = Zielstrebigkeit).
	var to_goal := Vector2.ZERO
	if goal_k > 0.0 and goal != Vector2.INF:
		var np: Array = nodes[node_id]["pos"]
		to_goal = goal - Vector2(float(np[0]), float(np[2]))
		to_goal = to_goal.normalized() if to_goal.length() > 60.0 else Vector2.ZERO
	var opts: Array = out_edges.get(node_id, [])
	var cand: Array = []
	var weights: Array = []
	for o in opts:
		var ei: int = o[0]
		if ei == from_edge and opts.size() > 1:
			continue
		var e: Dictionary = edges[ei]
		var pts: Array = e["pts"]
		var t: Vector2
		if o[1] == 1:
			t = Vector2(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]).normalized()
		else:
			var n := pts.size()
			t = Vector2(pts[n - 2][0] - pts[n - 1][0], pts[n - 2][1] - pts[n - 1][1]).normalized()
		var dotv := t.dot(last_tangent)
		if dotv < -0.75 and opts.size() > 1:
			continue                        # keine Wende auf der Kreuzung
		var wgt := 1.0
		if dotv > 0.8:
			wgt = 3.0
		elif dotv > 0.0:
			wgt = 1.4
		else:
			wgt = 0.7
		if String(e["cls"]) in ["primary", "secondary", "tertiary"]:
			wgt *= 1.6
		if String(e["cls"]) == "service":
			wgt *= 0.25
		if _narrow(e):
			# Gasse: Beide Richtungen wechseln sich ab (Alleys), schmale Zufahrten nutzt die KI nur in einer festen Richtung
			if not LaneNet.is_alley(e) and int(o[1]) != narrow_dir(ei):
				continue
			wgt *= 0.3
		if to_goal != Vector2.ZERO:
			wgt *= exp(goal_k * Vector2.from_angle(exit_angle(ei, int(o[1]))).dot(to_goal))
		if _dead_end(ei, int(o[1])):
			wgt *= 0.004                    # Sackgasse (auch über mehrere Kanten): praktisch nie hineinfahren
		cand.append(o)
		weights.append(wgt)
	if cand.is_empty():
		for o in opts:
			cand.append(o)
			weights.append(1.0)
	if cand.is_empty():
		return []
	var tot := 0.0
	for w in weights:
		tot += w
	var r := rng.randf() * tot
	for i in cand.size():
		r -= weights[i]
		if r <= 0.0:
			return cand[i]
	return cand[cand.size() - 1]


var _dead_cache := {}


func _dead_end(ei: int, dir: int) -> bool:
	## Führt die Kante (über Ketten von Knoten mit nur einer Fortsetzung) in eine Sackgasse?
	var key := ei * 2 + (1 if dir == 1 else 0)
	if _dead_cache.has(key):
		return _dead_cache[key]
	var res := false
	var e_cur := ei
	var d_cur := dir
	for step in 4:
		var e: Dictionary = edges[e_cur]
		var n := int(e["b"]) if d_cur == 1 else int(e["a"])
		var outs: Array = []
		for o in out_edges.get(n, []):
			if int(o[0]) != e_cur:
				outs.append(o)
		if outs.is_empty():
			res = true
			break
		if outs.size() > 1:
			break
		e_cur = int(outs[0][0])
		d_cur = int(outs[0][1])
	_dead_cache[key] = res
	return res


func narrow_dir(ei: int) -> int:
	return 1 if ei % 2 == 0 else -1


func _narrow(e: Dictionary) -> bool:
	return LaneNet.is_narrow(e)


const GRID := 25.0
var _grid := {}            # Vector2i -> Array[AICar], je Physikschritt neu
var _grid_frame := -1


func _rebuild_grid() -> void:
	var f := Engine.get_physics_frames()
	if f == _grid_frame:
		return
	_grid_frame = f
	_grid.clear()
	for c in cars:
		var p: Vector3 = (c as AICar).world_pos()
		var k := Vector2i(floori(p.x / GRID), floori(p.z / GRID))
		if not _grid.has(k):
			_grid[k] = []
		(_grid[k] as Array).append(c)


func nearby_obstacles(pos: Vector3, radius: float) -> Array:
	_rebuild_grid()
	var res: Array = []
	var r2 := radius * radius
	var c0 := Vector2i(floori((pos.x - radius) / GRID), floori((pos.z - radius) / GRID))
	var c1 := Vector2i(floori((pos.x + radius) / GRID), floori((pos.z + radius) / GRID))
	for gx in range(c0.x, c1.x + 1):
		for gz in range(c0.y, c1.y + 1):
			for c in _grid.get(Vector2i(gx, gz), []):
				var cc: AICar = c
				if cc.world_pos().distance_squared_to(pos) < r2:
					res.append(cc)
	if trams:
		for b in trams.section_bodies():
			if (b as Node3D).global_position.distance_squared_to(pos) < r2:
				res.append(b)
	return res


# --- Beleuchtung ---------------------------------------------------------------------------------
func set_night(n: float) -> void:
	night = n
	# Altbestand (geteilte Leuchtmaterialien): nur noch für Fahrzeuge ohne eigenes Licht-Material
	for nm in CarModel.shared_emit:
		var v := 0.0
		match nm:
			"HeadlightEmit": v = 3.0 * n
			"TaillightEmit": v = 1.0 * n
			"BrakeLightEmit": v = 0.5 * n
		for m in CarModel.shared_emit[nm]:
			(m as StandardMaterial3D).emission_energy_multiplier = v
	if CarModel.ai_emit.has("InteriorEmit"):
		(CarModel.ai_emit["InteriorEmit"] as StandardMaterial3D).emission_energy_multiplier = 1.8 * n


# --- Busse ---------------------------------------------------------------------------------------
func _load_bus_routes() -> void:
	var p := DataPaths.file("bus_routes.json")
	if not FileAccess.file_exists(p):
		return
	var j = JSON.parse_string(FileAccess.get_file_as_string(p))
	if not (j is Dictionary):
		return
	for r in j.get("routes", []):
		var pts := PackedVector2Array()
		for q in r["pts"]:
			pts.append(Vector2(float(q[0]), float(q[1])))
		if pts.size() < 2:
			continue
		var cum := PackedFloat32Array()
		cum.append(0.0)
		for i in range(1, pts.size()):
			cum.append(cum[i - 1] + pts[i].distance_to(pts[i - 1]))
		# Die PlusBus-Linien heißen in OSM "+261", im Fahrplan und an der Anzeige des Busses "261"
		var ref := String(r.get("ref", "")).strip_edges().trim_prefix("+")
		if ref == "":
			continue                 # ohne Liniennummer (z. B. Stadtrundfahrt mit Doppeldeckern): nicht als Linienbus
		var to := String(r.get("to", "")).strip_edges()
		var nm := String(r.get("name", ""))
		if to == "":
			# Ziel fehlt in OSM: aus dem Namen ("Bus 209: Pirna ZOB/Bahnhof => Ottendorf Bahre")
			for sep in ["=>", "->", "→", " - "]:
				if nm.contains(sep):
					to = nm.get_slice(sep, nm.count(sep)).strip_edges()
					break
		var ri := bus_routes.size()
		bus_routes.append({"ref": ref, "to": to, "name": nm,
			"pts": pts, "cum": cum, "stops": r.get("stops", []), "dvb": String(r.get("operator", "")).contains("DVB")})
		Timetable.attach(bus_routes[ri])
		if (bus_routes[ri]["tt"] as Array).is_empty() and not Timetable.by_ref.has(ref):
			# Stadtlinien der Umgebung stehen im Fahrplan mit Ortszusatz, zum Beispiel "H/S (Pirna)"
			for k in Timetable.by_ref:
				if String(k).begins_with(ref + " ("):
					var alias := {"ref": k, "pts": pts, "cum": cum}
					Timetable.attach(alias)
					bus_routes[ri]["tt"] = alias["tt"]
					break
		if not (bus_routes[ri]["tt"] as Array).is_empty():
			_bus_tt = true
		# Zellindex für die Suche nach Linien nahe dem Spieler
		var s := 0.0
		var L := cum[cum.size() - 1]
		while s < L:
			var q := route_point(ri, s)
			var ck := Vector2i(floori(q.x / 200.0), floori(q.y / 200.0))
			if not _bus_cells.has(ck):
				_bus_cells[ck] = []
			_bus_cells[ck].append([ri, s])
			s += 60.0
	print("Traffic: %d Buslinien geladen" % bus_routes.size())


## Punkt auf Linie ri bei Bogenlänge s
func route_point(ri: int, s: float) -> Vector2:
	var r: Dictionary = bus_routes[ri]
	var pts: PackedVector2Array = r["pts"]
	var cum: PackedFloat32Array = r["cum"]
	s = clampf(s, 0.0, cum[cum.size() - 1])
	var lo := 0
	var hi := cum.size() - 1
	while hi - lo > 1:
		var mid := (lo + hi) >> 1
		if cum[mid] <= s:
			lo = mid
		else:
			hi = mid
	var seg := maxf(cum[hi] - cum[lo], 0.001)
	return pts[lo].lerp(pts[hi], (s - cum[lo]) / seg)


## Bogenlänge der Projektion von p auf Linie ri im Fenster [s0, s1]
func route_project(ri: int, p: Vector2, s0: float, s1: float) -> Array:
	var r: Dictionary = bus_routes[ri]
	var pts: PackedVector2Array = r["pts"]
	var cum: PackedFloat32Array = r["cum"]
	var best_d := INF
	var best_s := s0
	for i in pts.size() - 1:
		if cum[i + 1] < s0 or cum[i] > s1:
			continue
		var a := pts[i]
		var b := pts[i + 1]
		var ab := b - a
		var t := clampf((p - a).dot(ab) / maxf(ab.length_squared(), 0.0001), 0.0, 1.0)
		var q := a + ab * t
		var d := q.distance_to(p)
		if d < best_d:
			best_d = d
			best_s = cum[i] + (cum[i + 1] - cum[i]) * t
	return [best_s, best_d]


var _bus_tt := false               # Fahrplan vorhanden -> Busse nach Fahrplan
var _bus_served := {}


func _spawn_bus_scheduled(ppos: Vector3) -> void:
	## Busse erscheinen dort, wo laut Soll-Fahrplan gerade einer unterwegs ist (jede Fahrt einmal).
	var now_s := Timetable.now()
	var pc := Vector2i(floori(ppos.x / 200.0), floori(ppos.z / 200.0))
	var near := {}
	for dx in range(-3, 4):
		for dz in range(-3, 4):
			for it in _bus_cells.get(pc + Vector2i(dx, dz), []):
				near[int(it[0])] = true
	var seen := {}
	var pp := Vector2(ppos.x, ppos.z)
	for ri in near:
		for a in Timetable.active(bus_routes[ri], now_s):
			var key: String = a[0]
			var s: float = a[1]
			var q := route_point(ri, s)
			if q.distance_to(pp) > 650.0:
				continue
			seen[key] = true
			if _bus_served.has(key):
				continue
			# Genau an der Sollposition ist im dichten Verkehr fast nie Platz. Ein paar Sekunden früher oder später fällt nicht auf,
			# deshalb längs der Linie suchen. Findet sich keine Lücke, macht ein Pkw Platz, den noch niemand sehen kann.
			for force in 2:
				for off in BUS_SHIFT:
					if _place_bus(ri, s + off, ppos, force == 1):
						_bus_served[key] = true
						stats["bus_spawn"] = int(stats["bus_spawn"]) + 1
						return
	if OS.has_environment("DRESDEN_TTDBG"):
		print("TTDBG Bus: Linien nah %d, Fahrten in 650 m %d, bedient %d, Uhr %.0f s" % [near.size(), seen.size(), _bus_served.size(), now_s])
	for key in _bus_served.keys():
		if not seen.has(key):
			_bus_served.erase(key)


const BUS_SHIFT := [0.0, -15.0, 15.0, -30.0, 30.0, -50.0, 50.0, -75.0, 75.0]
const BUS_FAR := 450.0


## Bus der Linie ri an Stelle s ihres Wegs einsetzen, nur außer Sicht. force = Fahrzeuge, die dort ungesehen fahren, entfernen
func _place_bus(ri: int, s: float, ppos: Vector3, force: bool) -> bool:
	var cum: PackedFloat32Array = bus_routes[ri]["cum"]
	if s < 0.0 or s > cum[cum.size() - 1] - 30.0:
		return false
	var q := route_point(ri, s)
	var dist := q.distance_to(Vector2(ppos.x, ppos.z))
	if dist < 90.0 or dist > BUS_FAR or not flow.hidden(q.x, q.y):
		return false
	var hit := _edge_near(q, (route_point(ri, s + 6.0) - q).normalized(), 8.0)
	if hit.is_empty():
		return false
	var pos := _point_at(edge_points(hit[0], hit[1]), hit[2])
	for c in cars:
		if (c as AICar).world_pos().distance_to(pos) < 18.0:
			return false
	if not room(hit[0], hit[1], hit[2], 18.0) and not (force and _clear_for(hit[0], hit[1], hit[2], pos, 18.0)):
		return false
	var art := ResourceLoader.exists(CarModel.DIR + "bus_articulated.glb") and rng.randf() < 0.45
	var bus := BusCar.new()
	add_child(bus)
	bus.setup_bus(self, "bus_articulated.glb" if art else "bus_solo.glb", ri, s, hit[0], hit[1], hit[2])
	if bus.dead:
		bus.queue_free()
		return false
	cars.append(bus)
	return true


## Rechten Streifen auf Buslänge frei machen. Geht nur, wenn dort niemand fährt, den man sehen kann oder der als AICar nah ist.
func _clear_for(edge: int, dir: int, s: float, pos: Vector3, L: float) -> bool:
	var l := flow.net.de_lane[edge * 2 + (0 if dir == 1 else 1)]
	if l < 0:
		return false
	var x := flow.net.project(l, pos.x, pos.z).x + L * 0.5
	var out := PackedInt32Array()
	var j := flow.l_first[l]
	while j >= 0:
		if flow.s[j] > x - L - 7.0 and flow.s[j] - flow.ln[j] < x + 7.0:
			if flow.mode[j] != TrafficFlow.FLOW or not flow.hidden_at(j):
				return false
			out.append(j)
		j = flow.ahead[j]
	for i in out:
		flow.remove(i)
	return room(edge, dir, s, L)


func _try_spawn_bus(ppos: Vector3) -> void:
	if not ResourceLoader.exists(CarModel.DIR + "bus_solo.glb"):
		return
	if _bus_tt:
		_spawn_bus_scheduled(ppos)
		return
	var pc := Vector2i(floori(ppos.x / 200.0), floori(ppos.z / 200.0))
	var cand: Array = []
	for dx in range(-2, 3):
		for dz in range(-2, 3):
			for it in _bus_cells.get(pc + Vector2i(dx, dz), []):
				cand.append(it)
	if cand.is_empty():
		return
	for attempt in 10:
		var it: Array = cand[rng.randi() % cand.size()]
		var ri: int = it[0]
		var s: float = float(it[1]) + rng.randf_range(0.0, 60.0)
		var q := route_point(ri, s)
		var q2 := route_point(ri, s + 6.0)
		var dir2 := (q2 - q).normalized()
		# passende Graphkante in Linienrichtung suchen
		var hit := _edge_near(q, dir2, 6.0)
		if hit.is_empty():
			continue
		var pts := edge_points(hit[0], hit[1])
		var p := _point_at(pts, hit[2])
		var pos := Vector3(p.x, p.y, p.z)
		if not _spawn_ok(pos, ppos, 22.0) or not room(hit[0], hit[1], hit[2], 18.0):
			continue
		var art := ResourceLoader.exists(CarModel.DIR + "bus_articulated.glb") and rng.randf() < 0.45
		var bus := BusCar.new()
		add_child(bus)
		bus.setup_bus(self, "bus_articulated.glb" if art else "bus_solo.glb", ri, s, hit[0], hit[1], hit[2])
		if bus.dead:
			bus.queue_free()
			continue
		cars.append(bus)
		stats["bus_spawn"] = int(stats["bus_spawn"]) + 1
		return


## Nächste befahrbare Kante zu p mit Richtung dirv: [ei, dir, s auf der Kante] oder []
func _edge_near(p: Vector2, dirv: Vector2, maxd: float) -> Array:
	var ck := Vector2i(floori(p.x / 100.0), floori(p.y / 100.0))
	var best := []
	var best_d := maxd
	for dx in range(-1, 2):
		for dz in range(-1, 2):
			for ei in edge_near_cells.get(ck + Vector2i(dx, dz), []):
				var e: Dictionary = edges[ei]
				if LaneNet.closed(e):
					continue                     # Linienwege können noch über eine abgesperrte Fahrbahn führen
				var pts: Array = e["pts"]
				var acc := 0.0
				for i in pts.size() - 1:
					var a := Vector2(pts[i][0], pts[i][1])
					var b := Vector2(pts[i + 1][0], pts[i + 1][1])
					var ab := b - a
					var l := ab.length()
					if l < 0.01:
						continue
					var t := clampf((p - a).dot(ab) / (l * l), 0.0, 1.0)
					var d := (a + ab * t).distance_to(p)
					if d < best_d:
						var dd := ab.normalized().dot(dirv)
						var ow := int(e["oneway"])
						if dd > 0.6 and ow >= 0:
							best_d = d
							best = [ei, 1, acc + l * t]
						elif dd < -0.6 and ow <= 0:
							best_d = d
							best = [ei, -1, float(e["len"]) - (acc + l * t)]
					acc += l
	return best
