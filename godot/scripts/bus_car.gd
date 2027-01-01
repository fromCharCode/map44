class_name BusCar
extends AICar
## Linienbus: folgt einer echten OSM-Buslinie (godot/data/bus_routes.json) über den Straßengraphen, hält an den
## Haltestellen (Türen auf/zu), zeigt Linie und Ziel. Gelenkbus: Nachläufer folgt kinematisch (Deichselmodell).

const DWELL_MIN := 8.0
const DWELL_MAX := 15.0

var line := -1                 # Index in traffic.bus_routes
var line_s := 0.0              # Bogenlänge der Busmitte auf der Linie
var weg: Linienweg             # geplanter Weg, endet an cur_node
var stops: Array = []
var next_stop := 0
var at_stop := false
var dwell_t := 0.0
var door_open := 0.0           # 0 zu .. 1 offen
var doors: Array = []          # [Node3D, Transform3D zu, Seite]
var rear: Node3D
var rear_yaw := 0.0            # Knickwinkel (rad)
var rear_len := 5.6            # Gelenk -> Hinterachse des Nachläufers
var joint_z := 2.4             # Gelenk hinter dem Ursprung (lokales +Z)
var bellows: Node3D
var labels: Array = []
var mitfahrt := false          # der Spieler fährt mit (mitfahrt.gd)
var _tueren: Array = []


## Türen: [[Elternknoten, Mitte der Türschwelle dort], …], alle rechts
func tueren() -> Array:
	if _tueren.is_empty():
		var je := {}
		for d in doors:
			var nr := String((d[0] as Node).name).get_slice("_", 1)
			if not je.has(nr):
				je[nr] = []
			(je[nr] as Array).append(d)
		for nr: String in je:
			var m := Vector3.ZERO
			for d in je[nr]:
				m += (d[1] as Transform3D).origin / float((je[nr] as Array).size())
			_tueren.append([(je[nr][0][0] as Node).get_parent(), m])
	return _tueren


func setup_bus(t: Traffic, model: String, ri: int, s_line: float, ei: int, dir: int, s_edge: float) -> void:
	is_bus = true
	line = ri
	line_s = s_line
	weg = Linienweg.new(ri, s_line)
	var r: Dictionary = t.bus_routes[ri]
	stops = r["stops"]
	next_stop = 0
	while next_stop < stops.size() and float(stops[next_stop][0]) < s_line + 20.0:
		next_stop += 1
	setup(t, model, Color(0.79, 0.575, 0.07), ei, dir, s_edge)
	_find_parts()
	_make_labels(String(r["ref"]), String(r["to"]))
	Mitfahrt.bus_besetzen(self)


var _man := {}
var rear_shape: CollisionShape3D
var _rear_shape_xf := Transform3D.IDENTITY
var hold_t := 0.0
var _am_rand := -1             # Kante, nach der es gerade nicht weitergeht
var _seit := 0                 # seit wann (ms)
var _naechster_blick := 0
var _neben_t := 0.0            # so lange liegt der Linienweg schon nicht mehr unter dem Bus


func _configure() -> void:
	_man = _manifest()
	if _man.is_empty():
		return
	length = float(_man.get("length", length))
	var bmin: Array = _man.get("bbox_min", [-1.3, 0.0, -length * 0.5])
	var bmax: Array = _man.get("bbox_max", [1.3, 3.0, length * 0.5])
	front_ext = -float(bmin[2])
	rear_ext = float(bmax[2])
	width = float(_man.get("width", 2.55))
	var ax: Dictionary = _man.get("axle_z", {})
	axle_f = -float(ax.get("front", -2.92))
	axle_r = float(ax.get("middle", ax.get("rear", 2.92)))
	if _man.has("joint_to_rear_axle"):
		rear_len = float(_man["joint_to_rear_axle"])
	if _man.has("joint_z"):
		joint_z = float(_man["joint_z"])
	_box_size = Vector3(width - 0.1, float(_man.get("height", 3.05)) - 0.45, length)


func _make_shapes() -> void:
	if not _man.has("joint_z"):
		super._make_shapes()
		return
	# Gelenkbus: Vorderwagen fest, Nachläufer-Box knickt im Gelenk mit
	var h := _box_size.y
	var front_len := joint_z + front_ext
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(_box_size.x, h, front_len)
	cs.shape = bs
	cs.position = Vector3(0, 0.35 + h * 0.5, (joint_z - front_ext) * 0.5)
	add_child(cs)
	var rl := rear_ext - joint_z
	rear_shape = CollisionShape3D.new()
	var rb := BoxShape3D.new()
	rb.size = Vector3(_box_size.x, h, rl - 0.2)
	rear_shape.shape = rb
	_rear_shape_xf = Transform3D(Basis(), Vector3(0, 0.35 + h * 0.5, rl * 0.5 + 0.1))
	rear_shape.transform = Transform3D(Basis(), Vector3(0, 0, joint_z)) * _rear_shape_xf
	add_child(rear_shape)


func player_impact(_dv: Vector3, _w_y: float, _at: Vector3 = Vector3.INF, _n: Vector3 = Vector3.ZERO) -> void:
	# 11 t: der Bus bleibt stehen (kein Wrack), Warnblinker, kurze Pause
	hold_t = 5.0
	_hazard_t = 5.0
	speed = 0.0
	hold_t = crash_hold(_at, _n, _dv.length())      # SCHADEN: Beule, Warnblinker; nach schwerem Aufprall bleibt er liegen (ai_car.gd)


func _fetch(f: TrafficFlow) -> void:
	## Linienbus: knapp unter dem Limit (Eigenart des Fahrers 0,90–0,98), in der Stadt höchstens 60 km/h, auf
	## Autobahn und Kraftfahrstraße höchstens 80 km/h. Busspuren sind oft als service mit 15 km/h erfasst: dort 30 km/h.
	super(f)
	var l := way[way_i]
	var cls := ""
	if cur_edge >= 0:
		var de := f.net.l_de[l] if f.net.l_de[l] >= 0 else f.net.l_de[f.net.c_to[l]]
		cls = String(traffic.edges[de >> 1]["cls"])
	f.vmax[slot] = v_max if cls in ["motorway", "trunk"] else 16.7
	f.fac[slot] = drive_fac * (maxf(8.3 / maxf(f.net.l_v[l], 1.0), 1.0) if cls == "service" else 1.0)
	v_cruise = minf(f.net.l_v[l] * f.fac[slot], f.vmax[slot])


func _find_parts() -> void:
	var stack: Array = [model_root]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		for c in n.get_children():
			stack.append(c)
		var nm := String(n.name)
		if nm.begins_with("Door_") and n is Node3D:
			var side := 1.0 if nm.ends_with("_R") else -1.0
			var off := Vector3(0.1, 0.0, -0.64 if nm.ends_with("_R") else 0.64)
			for dd in _man.get("doors", []):
				var lv: Dictionary = dd.get("leaves", {})
				if lv.has(nm):
					var oo: Array = lv[nm].get("open_offset", [off.x, off.y, off.z])
					off = Vector3(float(oo[0]), float(oo[1]), float(oo[2]))
			doors.append([n, (n as Node3D).transform, side, off])
		elif nm == "Rear" and n is Node3D:
			rear = n
			joint_z = (n as Node3D).position.z
		elif nm == "Bellows" and n is Node3D:
			bellows = n
	var man := _manifest()
	if man.has("rear_axle_from_joint"):
		rear_len = float(man["rear_axle_from_joint"])


func _manifest() -> Dictionary:
	var p := CarModel.DIR + "MANIFEST.json"
	if not FileAccess.file_exists(p):
		return {}
	var j = JSON.parse_string(FileAccess.get_file_as_string(p))
	if j is Dictionary and j.has(model_file) and j[model_file] is Dictionary:
		return j[model_file]
	return {}


func _make_labels(ref: String, to: String) -> void:
	## LED-Zielanzeigen (LedSign): vorn und an der Seite Nummer + Ziel, hinten nur die Nummer. Die Texte schweben
	## 2 cm vor der Anzeigefläche (vorn zusätzlich um die Wölbung "bulge" aus dem Manifest).
	var dest := LedSign.clean_dest(to)
	if ref == "" and dest == "":
		return
	var disp: Array = _man.get("destination_displays", [])
	if disp.is_empty():
		disp = [{"name": "front", "center": [0.0, 2.55, -front_ext - 0.03], "width": 1.6, "height": 0.25, "normal": [0, 0, -1]}]
	for dsp in disp:
		var nm := String(dsp.get("name", ""))
		var c: Array = dsp.get("center_local", dsp.get("center", [0, 2.5, 0]))
		var nrm: Array = dsp.get("normal", [0, 0, -1])
		var nv := Vector3(float(nrm[0]), float(nrm[1]), float(nrm[2])).normalized()
		var basis := Basis(Vector3.UP, atan2(nv.x, nv.z))
		var center := Vector3(float(c[0]), float(c[1]), float(c[2])) + nv * (0.02 + float(dsp.get("bulge", 0.0)))
		var parent: Node3D = model_root
		var pn := String(dsp.get("parent", ""))
		if pn != "":
			var pnode := model_root.find_child(pn, true, false)
			if pnode is Node3D:
				parent = pnode
		labels.append_array(LedSign.make(parent, ref, dest, basis, center, float(dsp.get("width", 1.5)),
			float(dsp.get("height", 0.25)), nm == "rear"))


# --- Linienwahl an Knoten ------------------------------------------------------------------------
func _choose_next() -> Array:
	if line < 0:
		return super._choose_next()
	# Am Rand des geladenen Netzes endet die Straße nur vorläufig: Die Kachel dahinter kommt noch, solange bleibt der geplante Weg kurz
	var jetzt := Time.get_ticks_msec()
	if jetzt < _naechster_blick:
		return []
	var last := cur_edge * 2 + (0 if cur_dir == 1 else 1)
	var de := weg.naechste(traffic, last)
	if de < 0 and _am_rand != last:
		_am_rand = last
		_seit = jetzt
	if de < 0 and jetzt - _seit < 20000:
		_naechster_blick = jetzt + 2000
		return []
	if de < 0:
		line = -1                 # Linie verloren: als normales Fahrzeug weiter
		return super._choose_next()
	return [de >> 1, 1 if de & 1 == 0 else -1]


func _on_edge_added(de: int) -> void:
	if line >= 0:
		weg.dazu(traffic, de)


## Weg eines Busses entlang seiner Linie über die Straßenkanten. Der Linienweg stammt aus der Karte und führt manchmal dorthin, wo
## hier keine Spur liegt: über eine Busschleuse, falsch herum durch eine Einbahnstraße oder von einem Streifen, der nicht abbiegen darf.
## Dann fährt er außen herum und kehrt an der nächsten möglichen Stelle auf den Linienweg zurück.
class Linienweg extends RefCounted:
	const UMWEG := 900.0          # weiter fährt er nicht außen herum
	var ri := 0
	var s := 0.0                   # Bogenlänge am Ende der letzten geplanten Kante
	var umweg: Array = []          # gerichtete Kanten, die noch zu fahren sind, bis er wieder auf der Linie ist
	var _zurueck := false          # die nächste Kante endet wieder auf dem Linienweg

	func _init(linie: int, ort: float) -> void:
		ri = linie
		s = ort

	## Gerichtete Kante nach last oder −1
	func naechste(t: Traffic, last: int) -> int:
		var net := t.flow.net
		var n := net.dir_node(last)
		net.ensure_node(n)
		if not umweg.is_empty():
			var u: int = umweg.pop_front()
			if net.linked(last, u):
				_zurueck = umweg.is_empty()
				return u
			umweg.clear()
		var opts: Array = t.out_edges.get(n, [])
		# Führt nur eine Straße weiter, gibt es nichts zu wählen. Dann darf der Linienweg weiter weg liegen, etwa auf der
		# abgesperrten Fahrbahn der Nossener Brücke, deren Verkehr auf der anderen Seite fährt.
		var ways := 0
		for o: Array in opts:
			if int(o[0]) != last >> 1:
				ways += 1
		var best := -1
		var best_d := 14.0 if ways != 1 else 40.0
		for o: Array in opts:
			var ei: int = o[0]
			if ei == last >> 1 and opts.size() > 1:
				continue
			var q := _bei(t.edge_points(ei, int(o[1])), minf(14.0, float(t.edges[ei]["len"])))
			var pr := t.route_project(ri, q, s - 5.0, s + 60.0)
			if float(pr[1]) < best_d:
				best_d = float(pr[1])
				best = ei * 2 + (0 if int(o[1]) == 1 else 1)
		if best >= 0 and net.linked(last, best):
			return best
		umweg = _suchen(t, last)
		if umweg.is_empty():
			return best
		var erste: int = umweg.pop_front()
		_zurueck = umweg.is_empty()
		return erste

	## Kante de ist geplant: wo auf der Linie endet sie?
	func dazu(t: Traffic, de: int) -> void:
		if not umweg.is_empty():
			return
		var np: Array = t.nodes[t.flow.net.dir_node(de)]["pos"]
		var weit := UMWEG if _zurueck else float(t.edges[de >> 1]["len"]) + 40.0
		_zurueck = false
		s = float(t.route_project(ri, Vector2(float(np[0]), float(np[2])), s - 5.0, s + weit)[0])

	## Kürzeste Folge von Kanten, deren letzte wieder dem Linienweg folgt. Nur alle paar hundert Meter einmal nötig, deshalb wird der
	## Linienweg vorher auf das Stück vor dem Bus gekürzt
	func _suchen(t: Traffic, last: int) -> Array:
		var net := t.flow.net
		var pts: PackedVector2Array = t.bus_routes[ri]["pts"]
		var cum: PackedFloat32Array = t.bus_routes[ri]["cum"]
		var lp := PackedVector2Array()
		var lc := PackedFloat32Array()
		for i in cum.size():
			if cum[mini(i + 1, cum.size() - 1)] >= s - 5.0 and cum[maxi(i - 1, 0)] <= s + UMWEG:
				lp.append(pts[i])
				lc.append(cum[i])
		var offen: Array = [[0.0, last, []]]          # [Länge, letzte Kante, Kanten bis dorthin]
		var gesehen := {last: true}
		for _runde in 60:
			if offen.is_empty():
				break
			var k := 0
			for i in offen.size():
				if float(offen[i][0]) < float(offen[k][0]):
					k = i
			var p: Array = offen.pop_at(k)
			var a: int = p[1]
			if not (p[2] as Array).is_empty() and _folgt(t.edge_points(a >> 1, 1 if a & 1 == 0 else -1), float(t.edges[a >> 1]["len"]), lp, lc):
				return p[2]
			if float(p[0]) > UMWEG:
				continue
			net.ensure_node(net.dir_node(a))
			for b: int in net.turn_to[a]:
				if not gesehen.has(b):
					gesehen[b] = true
					offen.append([float(p[0]) + float(t.edges[b >> 1]["len"]), b, (p[2] as Array) + [b]])
		return []

	## Läuft die Kante in Fahrtrichtung auf dem Linienweg?
	func _folgt(kante: Array, lang: float, lp: PackedVector2Array, lc: PackedFloat32Array) -> bool:
		var vorher := -INF
		for anteil: float in [0.15, 0.5, 0.9]:
			var q := _bei(kante, lang * anteil)
			var best_d := 12.0
			var best_s := -INF
			for i in lp.size() - 1:
				var g := Geometry2D.get_closest_point_to_segment(q, lp[i], lp[i + 1])
				var d := g.distance_to(q)
				if d < best_d:
					best_d = d
					best_s = lc[i] + g.distance_to(lp[i])
			if best_s < s - 5.0 or best_s < vorher + 0.15 * lang:
				return false
			vorher = best_s
		return true

	static func _bei(pts: Array, weit: float) -> Vector2:
		var acc := 0.0
		for i in pts.size() - 1:
			var p := Vector2(pts[i].x, pts[i].z)
			var q := Vector2(pts[i + 1].x, pts[i + 1].z)
			var l := p.distance_to(q)
			if acc + l >= weit and l > 0.001:
				return p.lerp(q, (weit - acc) / l)
			acc += l
		return Vector2(pts[-1].x, pts[-1].z)


## Nach einem Unfall länger liegengeblieben: Dann gehört er nicht mehr zum Verkehrsfluss, sondern ist ein Hindernis, an dem
## die anderen vorbeifahren. Kurz vor der Weiterfahrt reiht er sich wieder ein.
func standing() -> bool:
	return hold_t > 8.0


# --- Haltestellen ---------------------------------------------------------------------------------
func _special_limit(delta: float) -> float:
	if hold_t > 0.0:
		hold_t -= delta
		return 0.0
	if line < 0:
		if not mitfahrt:
			return INF
		# Vom Linienweg abgekommen, während der Spieler mitfährt: anhalten und die Türen öffnen, statt ihn irgendwohin zu bringen
		at_stop = speed < 0.35
		dwell_t = 5.0
		return 0.0
	var pr := traffic.route_project(line, Vector2(pos.x, pos.z), line_s - 6.0, line_s + 30.0)
	if float(pr[1]) < 12.0:
		line_s = float(pr[0])
		_neben_t = 0.0
	else:
		# auf einem Umweg: jede Sekunde nachsehen, ob er den Linienweg weiter vorn wieder erreicht hat. Die Halte dazwischen entfallen
		_neben_t += delta
		if _neben_t > 1.0:
			_neben_t = 0.0
			var hin := Vector2(pos.x, pos.z) + Vector2(-sin(heading), -cos(heading)) * 8.0
			var wieder := traffic.route_project(line, Vector2(pos.x, pos.z), line_s, line_s + Linienweg.UMWEG)
			var davor := traffic.route_project(line, hin, float(wieder[0]), float(wieder[0]) + 20.0)
			if float(wieder[1]) < 8.0 and float(davor[1]) < 8.0 and float(davor[0]) > float(wieder[0]) + 5.0:
				line_s = float(wieder[0])
				while next_stop < stops.size() and float(stops[next_stop][0]) < line_s:
					next_stop += 1
	var cap := INF
	if at_stop:
		dwell_t -= delta
		if dwell_t <= 0.0 and door_open < 0.02:
			at_stop = false
			next_stop += 1
		return 0.0
	if next_stop < stops.size():
		var st: Array = stops[next_stop]
		# Fahrzeugfront an den Haltestellenmast
		var ds := float(st[0]) - (line_s + length * 0.5) + 1.0
		if ds < -6.0:
			next_stop += 1
		elif ds < 95.0:
			cap = 0.0 if ds < 0.8 else maxf(sqrt(2.0 * 1.1 * maxf(ds - 0.8, 0.0)), 0.6)
			if ds < 1.5 and speed < 0.35:
				at_stop = true
				dwell_t = traffic.rng.randf_range(DWELL_MIN, DWELL_MAX)
	return cap


func _animate_doors(delta: float, open: bool) -> void:
	var target := 1.0 if open else 0.0
	var prev := door_open
	door_open = move_toward(door_open, target, delta / 1.6)
	if is_equal_approx(prev, door_open):
		return
	var k1 := clampf(door_open / 0.3, 0.0, 1.0)
	var k2 := clampf((door_open - 0.3) / 0.7, 0.0, 1.0)
	for d in doors:
		var n: Node3D = d[0]
		var xf0: Transform3D = d[1]
		var off: Vector3 = d[3]
		n.transform = xf0.translated(Vector3(off.x * k1, off.y * k1, off.z * k2))


func _drive(delta: float) -> void:
	if slot < 0 and hold_t > 0.0 and not wrecked:
		# steht außerhalb des Verkehrsflusses: Zeit läuft weiter, Warnblinker bleiben an (hold_t = INF: für immer)
		hold_t -= delta
		speed = 0.0
		_hazard_t = maxf(_hazard_t - delta, 0.0)
		_update_lights(delta)
		return
	var h0 := heading
	super._drive(delta)
	_animate_doors(delta, at_stop and dwell_t > 1.2)
	if rear == null or delta <= 0.0 or wrecked:
		return
	# Nachläufer (Anhängermodell): Knickwinkel phi = Gier hinten - Gier vorn,
	# Gierrate hinten = -(v/L) sin(phi) - (h * Gierrate vorn / L) cos(phi), h = Gelenk hinter dem Ursprung
	var yr := wrapf(heading - h0, -PI, PI) / delta
	var phi := rear_yaw
	var thr_dot := -(speed / maxf(rear_len, 1.0)) * sin(phi) - (joint_z * yr / maxf(rear_len, 1.0)) * cos(phi)
	rear_yaw = clampf(phi + (thr_dot - yr) * delta, -0.8, 0.8)
	rear.transform.basis = Basis(Vector3.UP, rear_yaw)
	if bellows:
		bellows.transform.basis = Basis(Vector3.UP, rear_yaw * 0.5)
	if rear_shape:
		rear_shape.transform = Transform3D(Basis(Vector3.UP, rear_yaw), Vector3(0, 0, joint_z)) * _rear_shape_xf
