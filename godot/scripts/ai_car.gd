class_name AICar
extends AnimatableBody3D
## Fahrzeug des Verkehrs in Spielernähe, mit vollem Modell und Kollisionskörper. Es fährt auf den Bahnen von LaneNet.
## Abstand, Ampeln, Vorfahrt, Fahrstreifenwahl und Weg kommen aus TrafficFlow (sync), hier passiert, was nur in der Nähe
## zählt: Bewegung mit Lenkung, Nicken und Wanken, Reaktion auf Spieler, Fußgänger, Bahnen, Wracks und Blaulicht.
## Bei einem Zusammenstoß mit dem Spieler wird das Auto zu einem echten Physikkörper (Wrack-Modus) und fährt danach,
## wenn es wieder ordentlich steht, weiter.

const MASS := 1300.0

var traffic: Traffic
var uid := 0
var model_file := "kompakt_modern.glb"
var length := 4.3
var width := 1.8
var is_bus := false
var front_ext := 2.2          # Ursprung -> Frontstoßfänger (m)
var rear_ext := 2.2           # Ursprung -> Heckstoßfänger (m)
var axle_f := 1.4             # Ursprung -> Vorderachse
var axle_r := 1.4
var route: Array = []         # Vector3, Fahrlinie voraus (nur im Wrack-Modus gefüllt, zum Zurückfinden)
var route_i := 0
var markers: Array = []       # leer, Kreuzungen regelt TrafficFlow
var cur_edge := 0             # letzte Kante des geplanten Wegs (Bus, Einsatzfahrt), sonst die befahrene
var cur_dir := 1
var cur_node := -1
var last_tangent := Vector2(0, -1)
var heading := 0.0            # Gier: Vorwärtsvektor = (-sin, 0, -cos)
var speed := 0.0
var v_cruise := 11.0
# Fahrerprofil (fest je Fahrzeug, siehe _make_driver)
enum Kind { CAR, VAN, TRUCK, BUS }
var kind := Kind.CAR
var drive_fac := 1.0          # Wunschgeschwindigkeit als Faktor aufs Tempolimit (0,80 .. 1,20)
var v_free := 36.0            # Wunschtempo ohne Limit (Autobahn-Richtgeschwindigkeit), m/s
var v_max := 50.0             # Obergrenze des Fahrzeugs bzw. der Fahrzeugart, m/s
var accel := 2.4              # größte Beschleunigung, m/s²
var brake_comf := 2.6         # angenehme Bremsverzögerung, m/s²
var t_gap := 1.5              # Zeitlücke zum Vordermann, s
var s0 := 2.0                 # Abstand im Stand, m
var a_lat := 2.6              # hingenommene Querbeschleunigung in Kurven, m/s²
var react_t := 1.0            # Reaktionszeit beim Anfahren (Ampel, Kolonne), s
var patience := 10.0          # Geduld hinter einem stehenden Hindernis, bis gehupt/umfahren wird, s
var yellow_b := 3.5           # Verzögerung, die der Fahrer bei Gelb noch in Kauf nimmt (klein = fährt eher durch), m/s²
var honker := false           # hupt, wenn er aufgehalten wird
var goal := Vector2.INF       # Fahrtziel (x, z), nur Einsatzfahrt und verirrte Busse
var goal_k := 1.0
# Bahn im Fahrstreifennetz
var slot := -1                # Platz in TrafficFlow, -1 = nicht eingeordnet
var way := PackedInt32Array() # Bahnen unter dem Heck, unter der Front und voraus
var way_i := 0                # Bahn unter der Front
var way_s := 0.0              # Front auf dieser Bahn (m)
var _rev := -1
var _lcrev := 0
var _geo: Array = []          # Verlauf der Bahnen rund ums Fahrzeug: [Punkte, Bogenlängen, Länge]
var _geo0 := 0                # Stelle in way, zu der _geo[0] gehört
var _moved := 0.0             # Weg seit dem letzten Abgleich
var _flow_a := 0.0
var _flow_why := 0
var _flow_ind := 0
var _flow_lead := -1          # Vordermann im Verkehrsfluss, -2 = Hindernis von außen, -3 = nahende Straßenbahn
var _rear := Vector3.ZERO     # Hinterachse (läuft der Vorderachse nach)
var _wt := Vector2(0, -1)     # Bahnrichtung am zuletzt abgefragten Punkt
var lane_shift := 0.0         # Versatz beim Fahrstreifenwechsel, links positiv
var lane_tgt := 0             # nur für den Wrack-Modus (setzt beides zurück)
var _lat_v := 0.0
var _side := 0.0              # Ausweichen, Vorbeifahren, Platzmachen: Versatz nach rechts
var _side_v := 0.0
var _dodge := 0.0             # Ausweichziel vor dem Spieler (rechts positiv)
var _dodge_t := 0.0
var _dodge_max := 2.6         # so weit reicht der Platz neben der Fahrbahn
# Umfahren eines stehenden Hindernisses (Spieler, Wrack): Versatz nach links, solange _evade_o voraus ist
var _evade := 0.0
var _evade_dir := 1.0         # 1 links vorbei, -1 rechts
var _evade_o: Object = null
var _evade_t := 0.0           # Standzeit während des Umfahrens (Abbruch, wenn es klemmt)
var _back_d := 0.0            # noch zurückzusetzende Strecke vor dem Umfahren (m)
var _yield_shift := 0.0       # Platz machen für Blaulicht (links positiv)
var _honk_t := 0.0
var _honk: AudioStreamPlayer3D
var _near_t := 0.0
var _near_a := INF            # Beschleunigung, die Hindernisse im Nahbereich zulassen
var _near_cap := INF          # Tempo, das sie zulassen
var _lead_ok := false
var _lead_gap := 0.0
var _lead_v := 0.0
var _acc := 0.0               # aktuelle Längsbeschleunigung
var _go_t := 0.0              # verstrichene Reaktionszeit beim Anfahren
var _flee_t := 0.0            # Unfallflucht: so lange noch Vollgas
var _hazard_t := 0.0          # Warnblinker nach Schreck oder Rempler
var _flash_t := 0.0           # Lichthupe
var _ahead := PackedVector2Array()   # Bahn voraus ab der Front
var _ahead_step := 3.0
var _reach := 45.0
var _rp_dir := Vector2.ZERO
var wheels := {}
var _wheel_xf := {}           # Rad -> [Lage im Modell, Umrechnung in den Elternknoten]
var wheel_roll := 0.0
var wheel_r := 0.32
var steer := 0.0
var _yaw_rate := 0.0
var _tilt := Vector2.ZERO     # Nicken, Wanken (rad)
var _tilt_v := Vector2.ZERO
var lights: Array = []        # MeshInstance3D mit Instanz-Uniforms (car_lights.gdshader)
var _light_state := -1
var _chk_t := 0.0             # nur für den Wrack-Modus
var lane_w := 3.25
var model_root: Node3D
var dead := false
var death := ""               # Grund fürs Entfernen (Statistik)
var pos := Vector3.ZERO
var ghost_t := 0.0
var blocked_t := 0.0
var circles := 0
var blocker: Object = null    # Hindernis im Nahbereich, das mich zuletzt begrenzt hat
var _limit := ""              # was die Geschwindigkeit zuletzt begrenzt hat ("", "junction", "obstacle")
var _brake := false
var _ind := 0                 # -1 links, 1 rechts, 2 Warnblinker
var _light_t := 0.0
const THINK := 0.1
var paint := Color.WHITE
var seed_ := -1.0
# Wrack-Modus
var wreck: RigidBody3D
var wreck_t := 0.0
var wrecked := false
var _box_size := Vector3(1.8, 1.3, 4.3)


## Fahrzeug anlegen. from_slot >= 0: übernimmt ein Fahrzeug des Verkehrsflusses mit Fahrer, Weg und Lage.
func setup(t: Traffic, model: String, color: Color, edge: int, dir: int, s: float, from_slot := -1) -> void:
	traffic = t
	uid = t.next_id()
	model_file = model
	paint = color
	length = Traffic.LENGTHS.get(model, 4.4)
	collision_layer = 4
	collision_mask = 0
	sync_to_physics = sync_phys
	if from_slot >= 0:
		seed_ = TrafficFar.seed_of(from_slot)
	var made := CarModel.make_ai(model, color, seed_)
	model_root = made["root"]
	add_child(model_root)
	wheels = made["wheels"]
	lights = made["lights"]
	if made.has("size"):
		_box_size = made["size"]
	width = _box_size.x
	front_ext = length * 0.5
	rear_ext = length * 0.5
	axle_f = length * 0.32
	axle_r = length * 0.32
	if not made.get("wheels", {}).is_empty():
		_wheel_setup()
	_configure()
	_make_shapes()
	_near_t = float(uid % 6) * THINK / 6.0
	if from_slot >= 0:
		_take_driver(from_slot)
		slot = from_slot
	else:
		_make_driver()
		slot = traffic.enter(self, edge, dir, s)
	if slot < 0:
		dead = true
		death = "kein_platz"
		return
	attach(false)


func _wheel_setup() -> void:
	## Radlagen im Modell merken: Die Achsen kommen aus dem Modell, und beim Nicken bleiben die Räder auf der Straße.
	for k in wheels:
		var w := wheels[k] as Node3D
		var xf := w.transform
		var up := Transform3D.IDENTITY
		var p := w.get_parent()
		while p != null and p != model_root and p is Node3D:
			up = (p as Node3D).transform * up
			p = p.get_parent()
		_wheel_xf[k] = [up * xf, up.affine_inverse()]
	if _wheel_xf.has("FL") and _wheel_xf.has("RL"):
		axle_f = -(_wheel_xf["FL"][0] as Transform3D).origin.z
		axle_r = (_wheel_xf["RL"][0] as Transform3D).origin.z
		wheel_r = clampf((_wheel_xf["FL"][0] as Transform3D).origin.y, 0.27, 0.55)


## Nach dem Einordnen in den Verkehrsfluss: Lage und Bahnverlauf übernehmen. keep = der Wagen steht schon, nur die Bahn ist neu
func attach(keep: bool) -> void:
	var f := traffic.flow
	_rev = -1
	_moved = 0.0
	_lcrev = f.lc_rev[slot]
	lane_shift = -f.lat[slot]
	_lat_sent = lane_shift
	_side = 0.0
	_near_a = INF
	_near_cap = INF
	speed = f.v[slot]
	_acc = f.acc[slot]
	_go_t = minf(f.go_t[slot], 0.0)
	_fetch(f)
	var fp := _way_pt(way_s - (front_ext - axle_f), -lane_shift)
	var rp := _way_pt(way_s - (front_ext + axle_r), -lane_shift)
	if keep:
		_rear = pos + Vector3(sin(heading), 0.0, cos(heading)) * axle_r
	else:
		_rear = rp
		heading = atan2(-(fp.x - rp.x), -(fp.z - rp.z))
	_place(0.0)


func _configure() -> void:
	pass                           # Busse: Maße aus dem Manifest


func _make_shapes() -> void:
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = _box_size
	cs.shape = bs
	cs.position = Vector3(0, 0.35 + _box_size.y * 0.5, (rear_ext - front_ext) * 0.5)
	add_child(cs)


func _take_driver(i: int) -> void:
	var f := traffic.flow
	var mf := model_file.to_lower()
	kind = Kind.VAN if mf.contains("van") or mf.contains("transporter") else Kind.CAR
	drive_fac = f.fac[i]
	t_gap = f.tgap[i]
	accel = f.amax[i]
	brake_comf = f.bcomf[i]
	a_lat = f.alat[i]
	react_t = f.react[i]
	yellow_b = f.yel[i]
	v_max = f.vmax[i]
	v_free = v_max
	s0 = f.gap0[i]
	var r := traffic.rng
	patience = lerpf(17.0, 4.0, f.temper[i]) * r.randf_range(0.8, 1.25)
	honker = r.randf() < lerpf(0.35, 0.9, f.temper[i])


func _make_driver() -> void:
	## Feste Eigenart des Fahrers. Wunschgeschwindigkeit als Faktor aufs Limit: 12 % Schleicher (0,80–0,90),
	## 79 % Normalfahrer (um 1,01, Streuung 0,035, begrenzt auf 0,95–1,08), 9 % Raser (1,08–1,20).
	## Das Temperament (aus dem Faktor, mit Streuung) bestimmt Zeitlücke 2,2–1,0 s, Beschleunigung, angenehme
	## Bremsverzögerung 2,0–3,4 m/s² und Querbeschleunigung in Kurven 2,0–3,5 m/s². Transporter, Lkw und Busse
	## sind träger und langsamer.
	var r := traffic.rng
	var mf := model_file.to_lower()
	if is_bus:
		kind = Kind.BUS
	elif mf.contains("truck") or mf.contains("lkw") or mf.contains("lorry"):
		kind = Kind.TRUCK
	elif mf.contains("van") or mf.contains("transporter"):
		kind = Kind.VAN
	else:
		kind = Kind.CAR
	var u := r.randf()
	if u < 0.12:
		drive_fac = r.randf_range(0.80, 0.90)
	elif u < 0.91:
		drive_fac = clampf(r.randfn(1.01, 0.035), 0.95, 1.08)
	else:
		drive_fac = r.randf_range(1.08, 1.20)
	var temper := clampf((drive_fac - 0.85) / 0.3 + r.randf_range(-0.3, 0.3), 0.0, 1.0)
	var brisk := mf.contains("limo")                # Limousine/Elektro-Limousine: eher zügig unterwegs
	if brisk:
		temper = minf(temper + 0.12, 1.0)
		if drive_fac >= 0.95:
			drive_fac = minf(drive_fac + 0.02, 1.20)
	react_t = r.randf_range(0.6, 1.4)
	if r.randf() < 0.05:
		react_t = r.randf_range(2.0, 3.2)             # Träumer: merkt spät, dass es weitergeht
	# Geduld 4–17 s (Eilige kürzer), Gelb: Vorsichtige bremsen noch bei 4,6 m/s², Eilige nur bis 3,0 m/s² (so reicht die Gelbzeit noch bis zur Haltelinie)
	patience = lerpf(17.0, 4.0, temper) * r.randf_range(0.8, 1.25)
	yellow_b = lerpf(4.6, 3.0, temper)
	honker = r.randf() < lerpf(0.35, 0.9, temper)
	goal_k = r.randf_range(0.6, 2.4)
	s0 = r.randf_range(1.8, 2.5)
	t_gap = lerpf(2.2, 1.0, temper)
	brake_comf = lerpf(2.0, 3.4, temper)
	match kind:
		Kind.CAR:
			var small := mf.contains("citycar") or mf.contains("kleinwagen")
			accel = lerpf(1.7, 3.0, temper) * (0.88 if small else 1.0)
			if mf.contains("elektro"):
				accel *= 1.15                              # E-Antrieb: kräftiger Antritt
			elif mf.contains("suv_gross"):
				accel *= 0.95
			a_lat = lerpf(2.0, 3.5, temper)
			v_free = lerpf(110.0, 170.0, temper) / 3.6
			v_max = (150.0 if small else 190.0) / 3.6
			if brisk:
				v_free = minf(v_free + 10.0 / 3.6, v_max)
		Kind.VAN:
			drive_fac = minf(drive_fac, 1.10) * 0.98
			accel = lerpf(1.3, 1.9, temper)
			a_lat = lerpf(2.0, 2.8, temper)
			v_free = lerpf(100.0, 140.0, temper) / 3.6
			v_max = 150.0 / 3.6
			t_gap = minf(t_gap + 0.15, 2.2)
		Kind.TRUCK:
			drive_fac = minf(drive_fac, 1.03)
			accel = lerpf(0.7, 1.1, temper)
			a_lat = lerpf(2.0, 2.4, temper)
			v_free = lerpf(80.0, 89.0, temper) / 3.6     # Lkw-Limit 80 (Tacho-Toleranz)
			v_max = v_free
			t_gap = maxf(t_gap, 1.6)
			brake_comf = minf(brake_comf, 2.6)
		Kind.BUS:
			drive_fac = r.randf_range(0.90, 0.98)
			accel = r.randf_range(1.1, 1.3)
			a_lat = 2.0
			v_free = 80.0 / 3.6
			v_max = v_free
			t_gap = maxf(t_gap, 1.6)
			brake_comf = minf(brake_comf, 2.4)             # stehende Fahrgäste
	v_free = minf(v_free, v_max)


func release() -> void:
	## Beim Entfernen: Platz im Verkehrsfluss freigeben, Wrack-Körper aufräumen.
	if slot >= 0:
		traffic.flow.remove(slot)
		slot = -1
	if wreck != null and is_instance_valid(wreck):
		wreck.queue_free()
	wreck = null


# --- Abgleich mit dem Verkehrsfluss ---------------------------------------------------------------
## Einmal je Bild, während TrafficFlow nicht rechnet: gefahrenen Weg melden, neue Entscheidungen abholen.
func sync(f: TrafficFlow, dt: float) -> void:
	var i := slot
	if f.lc_rev[i] != _lcrev:
		# Fahrstreifen gewechselt: die Bahn springt, der Wagen nicht. Der Unterschied wird als Versatz abgebaut.
		_lcrev = f.lc_rev[i]
		lane_shift -= f.lat[i] + _lat_sent
		_lat_v = 0.0
	var went := absf(_moved)
	if _moved != 0.0:
		f.s[i] += _moved
		if f.s[i] < 0.0 and f.al_back[i] > 0.0:
			f.step_back(i)
		f.s[i] = maxf(f.s[i], 0.0)
		f.odo[i] += maxf(_moved, 0.0)
		f.check_red(i, f.s[i] - _moved)
		_moved = 0.0
	f.v[i] = speed
	f.acc[i] = _acc
	f.lat[i] = -lane_shift
	_lat_sent = lane_shift
	# Rettungsgasse im Stau: dicht aufrücken, sonst fehlt der Weg, um zur Seite zu ziehen
	f.gap0[i] = minf(s0, 0.7) if _yield_shift != 0.0 else s0
	if speed < 0.3:
		f.wait[i] += dt
	elif speed > 1.5:
		f.wait[i] = 0.0
	f.resort(i)
	if f.s[i] > f.net.len_[f.lane[i]]:
		f._advance(i)
	if f.wait[i] > 3.0:
		f._stuck(i, dt)
	if f.at_map_end(i):
		f.remove(i)                                      # die Autobahn geht weiter, die Karte nicht
	if f.mode[i] != TrafficFlow.GUIDED:
		slot = -1
		dead = true
		death = "patt"
		return
	_park_y = f.goal_y[i] if f.goal_l[i] == f.lane[i] and f.goal_s[i] - f.s[i] < 13.0 else f.al_y[i]
	_alley = f.al_y[i] != 0.0 or f.net.l_al[f.lane[i]] == 1
	f.al_lat[i] = _side - lane_shift
	if f.al_back[i] > 0.0:
		# enge Straße: in die Lücke hinter mir, der Spieler will durch
		if not _backing:
			_backing = true
			_back_d = f.al_back[i]
		f.al_back[i] = maxf(_back_d, 0.0)
		_backing = _back_d > 0.0
	if f.al_r[i] != INF:
		f.al_r[i] += ((_park_y if _backing else f.al_lat[i]) - f.al_r[i]) * minf((went / 1.8 if _backing else speed * dt / (f.ln[i] * 0.62)), 1.0)      # Hinterachse, läuft nach, rückwärts voraus
	if f.ext[i] > 0:
		_extend_plan(f)
	if f.mw.press[i] == 1:
		_push_t -= dt
		if _push_t <= 0.0:
			_push_t = traffic.rng.randf_range(5.0, 14.0)
			if f.mw.pushing(i):
				_flash_t = 0.65                          # Lichthupe auf der Überholspur
	_flow_a = f.cmd[i]
	_flow_why = f.why[i]
	_flow_lead = f.lead[i]
	_flow_ind = f.ind[i]
	_fetch(f)


var _lat_sent := 0.0
var _push_t := 2.0
var _park_y := 0.0             # einparken: Versatz nach rechts neben der Lücke (TrafficParking), ebenso ausweichen in engen Straßen
var _alley := false
var _backing := false


func _fetch(f: TrafficFlow) -> void:
	## Bahnverlauf rund ums Fahrzeug holen. Zwischen den Abgleichen darf niemand ins Netz greifen, dort wird gerechnet.
	var i := slot
	way_s = f.s[i]
	if f.rev[i] == _rev and f.pi[i] == way_i and (_geo0 + _geo.size() >= way.size() or _way_left() > (90.0 if on_mw == 0 else 350.0)):
		return                         # die bekannten Bahnen reichen noch
	_rev = f.rev[i]
	way = f.path[i]
	way_i = f.pi[i]
	_geo.clear()
	_geo0 = maxi(way_i - 6, 0)
	var net := f.net
	var d := -way_s
	for k in range(_geo0, way.size()):
		var l := way[k]
		_geo.append([net.pts[l], net.cum[l], net.len_[l]])
		if k >= way_i:
			d += net.len_[l]
			if d > (150.0 if on_mw == 0 else 420.0):
				break
	var l0 := way[way_i]
	var de := net.l_de[l0] if net.l_de[l0] >= 0 else net.l_de[net.c_to[l0]]
	v_cruise = f.wish(i, l0)
	lane_w = net.l_w[l0]
	on_mw = net.l_mw[l0]
	lane_no = net.l_k[l0] if net.l_de[l0] >= 0 else lane_no
	lane_cnt = net.de_n[de]
	if f.ext[i] == 0:
		cur_edge = de >> 1
		cur_dir = 1 if de & 1 == 0 else -1


var lane_no := 0               # Fahrstreifen von rechts
var lane_cnt := 1
var on_mw := 0                 # 1 Hauptfahrbahn der Autobahn, 2 Rampe


## Punkt auf der eigenen Bahn: x zählt ab Anfang der Bahn unter der Front, darf davor oder dahinter liegen. right =
## Versatz nach rechts. Setzt _wt (Bahnrichtung).
func _way_pt(x: float, right := 0.0) -> Vector3:
	var g := way_i - _geo0
	while x < 0.0 and g > 0:
		g -= 1
		x += float(_geo[g][2])
	while x > float(_geo[g][2]) and g < _geo.size() - 1:
		x -= float(_geo[g][2])
		g += 1
	var p: PackedVector3Array = _geo[g][0]
	var c: PackedFloat32Array = _geo[g][1]
	var n := p.size()
	var k := 1
	while k < n - 1 and c[k] < x:
		k += 1
	var a := p[k - 1]
	var b := p[k]
	var d := c[k] - c[k - 1]
	if d < 0.001:
		return b
	var u := (x - c[k - 1]) / d
	var r := a.lerp(b, u)                           # vor dem Anfang und hinter dem Ende gerade weiter
	_wt = Vector2((b.x - a.x) / d, (b.z - a.z) / d)
	# Richtung zwischen den Teilstücken überblenden, sonst springt ein seitlich versetzter Wagen an jedem Knick
	if u < 0.5 and k > 1:
		var o := p[k - 2]
		var e := maxf(c[k - 1] - c[k - 2], 0.001)
		_wt = _wt.lerp(Vector2((a.x - o.x) / e, (a.z - o.z) / e), 0.5 - maxf(u, 0.0))
	elif u > 0.5 and k < n - 1:
		var o := p[k + 1]
		var e := maxf(c[k + 1] - c[k], 0.001)
		_wt = _wt.lerp(Vector2((o.x - b.x) / e, (o.z - b.z) / e), minf(u, 1.0) - 0.5)
	elif right != 0.0 and u < 0.5 and g > 0:
		var q: PackedVector3Array = _geo[g - 1][0]
		_wt = _wt.lerp(_dir2(q[q.size() - 2], q[q.size() - 1]), 0.5 - maxf(u, 0.0))
	elif right != 0.0 and u > 0.5 and g < _geo.size() - 1:
		var q: PackedVector3Array = _geo[g + 1][0]
		_wt = _wt.lerp(_dir2(q[0], q[1]), minf(u, 1.0) - 0.5)
	if right != 0.0:
		r.x -= _wt.y * right
		r.z += _wt.x * right
	return r


static func _dir2(a: Vector3, b: Vector3) -> Vector2:
	return Vector2(b.x - a.x, b.z - a.z).normalized()


func _way_left() -> float:
	## Strecke bis zum Ende der bekannten Bahnen
	var d := -way_s
	for g in range(way_i - _geo0, _geo.size()):
		d += float(_geo[g][2])
	return d


func _extend_plan(f: TrafficFlow) -> void:
	## Bus und Einsatzfahrt wählen ihren Weg selbst: Kanten anhängen, bis er weit genug reicht
	var p := f.plan[slot]
	var need := 260.0 if speed < 18.0 else 520.0
	var d := -f.s[slot] if f.net.l_de[f.lane[slot]] >= 0 else 0.0
	for de in p:
		d += float(traffic.edges[de >> 1]["len"])
	if d >= need or p.size() >= TrafficFlow.PLAN_MAX:
		return
	for q in 3:
		var last := p[p.size() - 1]
		cur_edge = last >> 1
		cur_dir = 1 if last & 1 == 0 else -1
		cur_node = f.net.dir_node(last)
		last_tangent = -f.net._away(last ^ 1)
		var nxt := _choose_next()
		if nxt.is_empty():
			break
		var de := int(nxt[0]) * 2 + (0 if int(nxt[1]) == 1 else 1)
		f.net.ensure_node(cur_node)
		if not f.net.linked(last, de):
			# dorthin führt von hier kein Fahrstreifen (z. B. Wende): eine andere Ausfahrt nehmen
			var tt := f.net.turn_to[last]
			if tt.is_empty():
				break
			de = _other_exit(tt)
		p.append(de)
		cur_edge = de >> 1
		cur_dir = 1 if de & 1 == 0 else -1
		_on_edge_added(de)
		d += float(traffic.edges[de >> 1]["len"])
		if d >= need or p.size() >= TrafficFlow.PLAN_MAX:
			break
	f._fit()
	f.plan[slot] = p
	f._route(slot)


## Die gewünschte Ausfahrt ist von meinem Streifen aus nicht erlaubt: eine der möglichen wählen
func _other_exit(tt: PackedInt32Array) -> int:
	return tt[traffic.rng.randi() % tt.size()]


func _choose_next() -> Array:
	# Fahrtziel: ein Punkt 1,5 bis 4 km entfernt, ist er erreicht, kommt das nächste
	if goal == Vector2.INF or Vector2(pos.x, pos.z).distance_to(goal) < 300.0:
		goal = Vector2(pos.x, pos.z) + Vector2.from_angle(traffic.rng.randf() * TAU) * traffic.rng.randf_range(1500.0, 4000.0)
	return traffic.pick_next(cur_node, cur_edge, last_tangent, goal, goal_k)


func _on_edge_added(_de: int) -> void:
	pass


func _along(pts: Array, s: float) -> Vector2:
	var acc := 0.0
	for i in pts.size() - 1:
		var p: Vector3 = pts[i]
		var q: Vector3 = pts[i + 1]
		var l := Vector2(q.x - p.x, q.z - p.z).length()
		if acc + l >= s and l > 0.001:
			var t := (s - acc) / l
			return Vector2(lerpf(p.x, q.x, t), lerpf(p.z, q.z, t))
		acc += l
	var e: Vector3 = pts[pts.size() - 1]
	return Vector2(e.x, e.z)


func _lookahead_point(dist: float) -> Vector3:
	return _way_pt(way_s + dist)


## Logische Position (die Knotenposition hinkt bei sync_to_physics einen Physikschritt nach)
func world_pos() -> Vector3:
	if wrecked and wreck != null and is_instance_valid(wreck):
		return wreck.global_position
	return pos


func mass_kg() -> float:
	return 11000.0 if is_bus else MASS


# --- Fahren ----------------------------------------------------------------------------------------
static var prof_us := 0
static var sync_phys := true
static var prof_parts := {}
static var prof_think_us := 0


func _physics_process(delta: float) -> void:
	var t0 := Time.get_ticks_usec()
	_drive(delta)
	prof_us += Time.get_ticks_usec() - t0


func _drive(delta: float) -> void:
	if traffic == null or dead:
		return
	if wrecked:
		if route.is_empty() and not _geo.is_empty():
			_fill_route()
		_wreck_process(delta)
		return
	if slot < 0 or _geo.is_empty():
		speed = 0.0
		return                         # nach einem Unfall: wird beim nächsten Abgleich wieder eingeordnet
	if _back_d > 0.0:
		# Zurücksetzen vor dem Umfahren: rückwärts im Schritttempo
		var st := minf((TrafficFlow.back_speed(_back_d) if _backing else 1.3) * delta, _back_d)
		_back_d -= st
		speed = 0.0
		_brake = false
		wheel_roll -= st / wheel_r
		_step(-st, delta)
		_lead_back(st)
		_place(delta)
		_update_lights(delta)
		return
	_near_t -= delta
	if _near_t <= 0.0:
		var tt := Time.get_ticks_usec()
		_near_t += THINK
		_near_think(THINK)
		prof_think_us += Time.get_ticks_usec() - tt

	# Längsregelung: Vorgabe aus dem Verkehrsfluss, begrenzt durch den Nahbereich
	var a := _flow_a
	if _flow_why == 1 and _passes_lead():
		var vw := maxf(v_cruise, 3.0)
		a = accel * (1.0 - (speed / vw) * (speed / vw))
	_limit = "" if _flow_why == 0 else ("obstacle" if _flow_why == 1 or _flow_why == 5 else "junction")
	if _near_a < a:
		a = _near_a
		_limit = "obstacle"
	if speed > 1.6 and absf(_yaw_rate) > 0.85:
		a = minf(a, -0.3 - (absf(_yaw_rate) - 0.85) * 5.0)   # Knick in den Straßendaten: so eng lenkt niemand mit Tempo
	if speed > _near_cap:
		a = minf(a, -clampf((speed - _near_cap) * 4.0, 0.6, 8.0))
		_limit = "obstacle"
	elif _near_cap < INF:
		a = minf(a, (_near_cap - speed) * 2.5)
		if _near_cap < 0.2:
			_limit = "obstacle"
	if speed < 0.08:
		# Anfahren nach der Reaktionszeit, an der Ampel und in der Kolonne voll, beim Einbiegen kurz: so zieht sich die
		# Kolonne auseinander wie in Wirklichkeit
		if a > 0.05:
			_go_t += delta
			if _go_t < react_t * (0.35 if _flow_why == 3 else 1.0):
				a = 0.0
		else:
			_go_t = 0.0
			a = minf(a, 0.0)
	# Gas und Bremse bauen sich auf, nur die Notbremsung kommt sofort
	if a > _acc:
		_acc = minf(a, _acc + (12.0 if _acc < 0.0 else 4.0) * delta)
	else:
		_acc = maxf(a, _acc - (14.0 if a > -4.5 else 40.0) * delta)
	if speed <= 0.0 and _acc < 0.0:
		_acc = 0.0
	var v0 := speed
	speed = maxf(speed + _acc * delta, 0.0)
	_brake = _acc < -0.8 or (_brake and _acc < -0.25) or (speed < 0.15 and a <= 0.05)
	if speed < 0.25 and _limit == "obstacle" and blocker != null:
		blocked_t += delta
	else:
		blocked_t = maxf(blocked_t - delta * (0.2 if speed < 4.0 else 1.0), 0.0)      # Aufrücken stimmt nicht milder
	_evade_think(delta)
	_flee_t = maxf(_flee_t - delta, 0.0)
	_hazard_t = maxf(_hazard_t - delta, 0.0)
	_flash_t = maxf(_flash_t - delta, 0.0)
	var ds := (v0 + speed) * 0.5 * delta
	wheel_roll += ds / wheel_r
	_step(ds, delta)
	_place(delta)
	_update_lights(delta)


## Fahre ich gerade an dem vorbei, was mich laut Verkehrsfluss aufhält? Dann zählt nur der Nahbereich.
func _passes_lead() -> bool:
	return _evade > 0.0 and (_flow_lead < 0 or (_flow_lead == traffic.flow.pl and _evade_o == traffic.player))


func _step(ds: float, delta: float) -> void:
	## Front um ds weiter, Versatz nachführen
	way_s += ds
	_moved += ds
	var g := way_i - _geo0
	while way_s > float(_geo[g][2]):
		if g + 1 >= _geo.size():
			_moved -= way_s - float(_geo[g][2])
			way_s = float(_geo[g][2])
			speed = 0.0
			break
		way_s -= float(_geo[g][2])
		g += 1
		way_i += 1
	# Fahrstreifenwechsel: weich hinüberziehen, im Stand nicht seitlich rutschen
	if lane_shift != 0.0:
		var want := clampf(absf(lane_shift) * 0.95, 0.3, 1.35) * clampf(speed / 5.0, 0.0, 1.0)
		_lat_v = move_toward(_lat_v, want, 1.6 * delta)
		lane_shift = move_toward(lane_shift, 0.0, _lat_v * delta)
		if absf(lane_shift) < 0.003:
			lane_shift = 0.0
			_lat_v = 0.0
	_dodge_t = maxf(_dodge_t - delta, 0.0)
	var side := _dodge if _dodge_t > 0.0 else _park_y - _evade * _evade_dir - _yield_shift
	if side != _side:
		var vmax := (3.4 if _dodge_t > 0.0 else 1.3) * clampf(absf(ds) / delta / 4.0, 0.0, 1.0)
		if _evade > 0.0 or (_yield_shift != 0.0 and speed < 2.0):
			vmax = minf(1.3, absf(ds) / delta * 0.65)       # im Schritttempo: Lenkung weit eingeschlagen
		elif _alley and _dodge_t <= 0.0:
			vmax = clampf(absf(ds) / delta * 0.55, 0.06, 1.3)
		var dv := clampf((side - _side) * 1.6, -vmax, vmax)
		_side_v = move_toward(_side_v, dv, (9.0 if _dodge_t > 0.0 else 2.4) * delta)
		_side += _side_v * delta
		if absf(side - _side) < 0.01 and absf(_side_v) < 0.05:
			_side = side
			_side_v = 0.0


## Rückwärts führt die Hinterachse und die Front läuft nach, andersherum schaukelt sich jeder Winkel auf. Setzt den Versatz der Front
## so, dass _place() genau dort herauskommt. In einer Gasse geht es dabei zum Rand, vor einem Hindernis gerade zurück
func _lead_back(st: float) -> void:
	var wb := axle_f + axle_r
	var nose := Vector2(_rear.x - sin(heading) * wb, _rear.z - cos(heading) * wb)
	var rp := _way_pt(way_s - (front_ext + axle_r))
	var r := Vector2(-_wt.y, _wt.x).normalized()
	var y := (Vector2(_rear.x, _rear.z) - Vector2(rp.x, rp.z)).dot(r)
	if _backing:
		y = move_toward(y, _park_y, st * 0.5)
	_rear.x = rp.x + r.x * y
	_rear.z = rp.z + r.y * y
	var back := Vector2(_rear.x, _rear.z)
	nose = back + (nose - back).normalized() * wb
	var fp := _way_pt(way_s - (front_ext - axle_f))
	_side = (nose - Vector2(fp.x, fp.z)).dot(Vector2(-_wt.y, _wt.x).normalized()) + lane_shift
	_side_v = 0.0


func _place(delta: float) -> void:
	## Lage aus der Bahn: Die Vorderachse läuft auf der Fahrlinie, die Hinterachse zieht nach (Schleppkurve). Daraus
	## ergeben sich Gierwinkel, Lenkeinschlag und das Einschneiden in Kurven von selbst.
	var wb := axle_f + axle_r
	var off := _side - lane_shift
	var fp := _way_pt(way_s - (front_ext - axle_f), off)
	var tang := _wt
	var dx := fp.x - _rear.x
	var dz := fp.z - _rear.z
	var l := sqrt(dx * dx + dz * dz)
	if l < 0.2:
		return
	dx /= l
	dz /= l
	var h := atan2(-dx, -dz)
	if delta > 0.0:
		_yaw_rate = lerpf(_yaw_rate, wrapf(h - heading, -PI, PI) / delta, minf(delta * 14.0, 1.0))
	heading = h
	_rear.x = fp.x - dx * wb
	_rear.z = fp.z - dz * wb
	# Höhe: Fahrbahnprofil und Gelände stimmen abseits von Brücken überein. Auf Brücken liegt die Bahn über dem Gelände,
	# im Tunnel tief darunter.
	var ry := _way_pt(way_s - (front_ext + axle_r), off).y
	var fy := _road_y(fp)
	_rear.y = _road_y(Vector3(_rear.x, ry, _rear.z))
	var pitch := atan2(fy - _rear.y, wb)
	pos = Vector3(fp.x - dx * axle_f, lerpf(fy, _rear.y, axle_f / wb), fp.z - dz * axle_f)
	global_transform = Transform3D(Basis(Vector3.UP, heading) * Basis(Vector3.RIGHT, pitch), pos)
	if delta <= 0.0 or _wheel_xf.is_empty():
		if delta > 0.0:
			for k in wheels:
				(wheels[k] as Node3D).transform.basis = Basis(Vector3.RIGHT, -wheel_roll)
		return
	if traffic.cam != null and pos.distance_squared_to(traffic.cam.global_position) > 60.0 * 60.0:
		return                         # ab hier steht das Fernmodell, Räder und Aufbau bewegen sich nicht sichtbar
	var tl := tang.length()
	if tl > 0.1:
		var want := wrapf(atan2(-tang.x, -tang.y) - heading, -PI, PI) - clampf((_side_v + _lat_v * signf(lane_shift)) / maxf(speed, 2.0), -0.3, 0.3)
		steer = lerpf(steer, clampf(want, -0.6, 0.6), minf(delta * 12.0, 1.0))
	_body(delta)


## Höhe der Fahrbahn unter einer Achse. Vorder- und Hinterachse werden einzeln gefragt: Am Portal ist die eine schon draußen, während
## über der anderen noch der Hang liegt. Auch dort, wo die Decke erst beginnt, gilt die Röhre und nicht das Gelände darüber.
func _road_y(p: Vector3) -> float:
	var g: float = traffic.terrain.height_at(p.x, p.z)
	if p.y >= g or (p.y < g - 0.25 and Tunnels.inside(p)):
		return p.y
	return g


func _body(delta: float) -> void:
	## Nicken beim Bremsen und Anfahren, Wanken in Kurven: Feder und Dämpfer am Aufbau, die Räder bleiben am Boden
	var k := 0.7 if kind == Kind.CAR else 0.9
	var goal_ := Vector2(clampf(_acc * 0.0062 * k, -0.045, 0.025), clampf(speed * _yaw_rate * 0.0095 * k, -0.055, 0.055))
	_tilt_v += ((goal_ - _tilt) * 95.0 - _tilt_v * 8.5) * delta
	_tilt += _tilt_v * delta
	var tb := Basis(Vector3.RIGHT, _tilt.x) * Basis(Vector3.BACK, _tilt.y)
	var hub := Vector3(0.0, 0.42, 0.0)
	var t := Transform3D(tb, hub - tb * hub)
	model_root.transform = t
	var inv := t.affine_inverse()
	for w in wheels:
		var e: Array = _wheel_xf[w]
		var xf: Transform3D = e[0]
		var b := Basis(Vector3.RIGHT, -wheel_roll)
		if String(w).begins_with("F"):
			b = Basis(Vector3.UP, steer) * b
		(wheels[w] as Node3D).transform = (e[1] as Transform3D) * inv * Transform3D(b, xf.origin)


func _fill_route() -> void:
	## Fahrlinie als Punktfolge, damit ein verunglücktes Auto zurückfindet
	route.clear()
	route_i = 0
	for x in range(-6, 14):
		route.append(_way_pt(way_s + float(x) * 5.0))


# --- Nahbereich ------------------------------------------------------------------------------------
func _near_think(dt: float) -> void:
	_near_a = INF
	_near_cap = INF
	_lead_ok = false
	blocker = null
	_scan_ahead()
	near_why = 0
	_near_cap = _special_limit(dt)
	_blame(1)
	_solids()
	_blame(2)
	_near_cap = minf(_near_cap, _ped_cap())
	_blame(3)
	_near_cap = minf(_near_cap, _tail_cap(dt))
	_blame(4)
	if not traffic.way_asked.is_empty():
		_near_cap = minf(_near_cap, _courtesy_cap())
		_blame(5)
	if not is_bus:
		_threat()


var near_why := 0              # was mich im Nahbereich anhält (nur zur Auswertung): 1 Halt am Ziel, 2 Körper, 3 Fußgänger, 4 Heck, 5 Platz machen


func _blame(what: int) -> void:
	if near_why == 0 and (_near_cap < 0.6 or _near_a < -0.6):
		near_why = what


var _tail_by := -1             # Kennung des Wagens, dessen Heck mich aufhält
var _tail_t := 0.0


## An Kreuzungen ragt das Heck eines Stehenden manchmal quer in meinen Weg, etwa vor meiner Haltelinie. Der Verkehrsfluss rechnet
## längs der Bahnen und sieht das nicht, deshalb hier mit den wirklichen Umrissen. Wer von mir aufgehalten wird, hält mich
## nicht auf, und nach 25 s gilt die Regel eine Weile nicht: So kann daraus nie ein Patt werden.
func _tail_cap(dt: float) -> float:
	var was := _tail_by
	_tail_by = -1
	if _tail_t < 0.0:
		_tail_t = minf(_tail_t + dt, 0.0)
		return INF
	if slot < 0 or speed > 9.0 or _evade > 0.0 or _way_left() < 0.5:
		return INF
	var net := traffic.flow.net
	var l := traffic.flow.lane[slot]
	var at := traffic.flow.s[slot]
	if net.l_de[l] >= 0 and net.len_[l] - at > 14.0 and at > 6.0 and not (on_mw == 1 and lane_shift != 0.0):
		return INF                     # auf der Autobahn zählt auch, wer beim Hinüberziehen aus der Schlange noch vor mir steht
	var fw := Vector2(-sin(heading), -cos(heading))
	var me := Vector2(pos.x, pos.z)
	var my_y := lane_shift - _side
	var gap := INF
	var by := -1
	for o in traffic.nearby_obstacles(pos, 13.0):
		var a := o as AICar
		if a == null or a == self or a.slot < 0 or a.wrecked or a.slot == _flow_lead or a.speed > 1.2 or a._tail_by == uid:
			continue
		if absf(a.pos.y - pos.y) > 3.0 or (Vector2(a.pos.x, a.pos.z) - me).dot(fw) < 0.0:
			continue
		var af := Vector2(-sin(a.heading), -cos(a.heading))
		var ar := Vector2(-af.y, af.x) * (a.width * 0.5)
		var ap := Vector2(a.pos.x, a.pos.z)
		for e in 6:
			var along := a.front_ext if e < 2 else (0.0 if e < 4 else -a.rear_ext)
			var c: Vector2 = ap + af * along + (ar if e & 1 == 0 else -ar)
			if (c - me).dot(fw) < front_ext - 0.2:
				continue
			var pr := _route_project(c)
			if pr.x >= 0.0 and pr.x < 8.0 and pr.x < gap and absf(pr.y - my_y) < width * 0.5 + 0.1:
				gap = pr.x
				by = a.uid
	if by < 0:
		_tail_t = 0.0
		return INF
	_tail_by = by
	_tail_t = _tail_t + dt if speed < 0.3 and was == by else 0.0
	if _tail_t > 25.0:
		_tail_t = -6.0
	return _stop_speed(gap - 0.45)


func _scan_ahead() -> void:
	## Eigene Bahn voraus ab der Front, gleichmäßig abgetastet
	_reach = clampf(speed * t_gap + speed * speed / 4.0 + 20.0, 28.0, 85.0)
	if on_mw > 0:
		_reach = maxf(_reach, minf(speed * 1.2 + speed * speed / 12.0 + 20.0, 340.0))      # Anhalteweg, bei 200 km/h rund 340 m
	_ahead_step = 3.0 if _reach < 45.0 else maxf(5.0, _reach / 24.0)
	_ahead.clear()
	var n := int(_reach / _ahead_step) + 2
	var left := _way_left()
	for k in n:
		var d := float(k) * _ahead_step
		if d > left + _ahead_step:
			break
		var p := _way_pt(way_s + d)
		_ahead.append(Vector2(p.x, p.z))


func _route_project(p: Vector2) -> Vector2:
	## Lage von p zur Bahn voraus: x = Weg ab meiner Front (-1: nicht an der Bahn), y = Querversatz (links positiv).
	## _rp_dir = Bahnrichtung an dieser Stelle.
	var best := 49.0
	var res := Vector2(-1.0, 0.0)
	for k in _ahead.size() - 1:
		var a := _ahead[k]
		var ab := _ahead[k + 1] - a
		var l2 := ab.length_squared()
		if l2 < 0.01:
			continue
		var t := (p - a).dot(ab) / l2
		if t >= (-2.0 if k == 0 else -0.05) and t <= 1.05:
			var off := p - a - ab * t
			var d2 := off.length_squared()
			if d2 < best:
				best = d2
				var l := sqrt(l2)
				_rp_dir = ab / l
				res = Vector2(maxf((float(k) + t) * l, 0.01), off.dot(Vector2(_rp_dir.y, -_rp_dir.x)))
	return res


func _note(gap: float, ov: float, o: Object) -> void:
	## Abstand zu einem Hindernis nach dem Folgemodell in eine Beschleunigung umsetzen
	var a := TrafficFlow._idm(speed, gap, ov, t_gap * 0.8, s0, accel, brake_comf)
	if speed > ov:
		var need := (speed * speed - ov * ov) / (2.0 * maxf(gap - 0.8, 0.2))
		if need > brake_comf:
			a = minf(a, -minf(need, 9.0))
	if gap < 0.7:
		a = minf(a, -3.0)
	if a < _near_a:
		_near_a = a
		blocker = o
		_lead_ok = true
		_lead_gap = gap
		_lead_v = ov


func _solids() -> void:
	## Spieler, Wracks, Bahnen und alles, was nicht zum Verkehrsfluss gehört
	var my_y := lane_shift - _side                 # eigener Versatz, links positiv
	for o in traffic.solids:
		if o[0] == self:
			continue
		var c := Vector2(o[1], o[2])
		var hl: float = o[6]
		var hw: float = o[7]
		if absf(float(o[3]) - pos.y) > 4.0 or c.distance_to(Vector2(pos.x, pos.z)) > _reach + hl + 4.0:
			continue
		var pr := _route_project(c)
		if pr.x < 0.0:
			continue
		var od := Vector2(o[4], o[5])
		var ov := Vector2(o[8], o[9])
		var co := absf(od.dot(_rp_dir))
		var sn := sqrt(maxf(1.0 - co * co, 0.0))
		var along := hl * co + hw * sn
		var side := hl * sn + hw * co
		var vl := ov.dot(_rp_dir)
		var vq := ov.dot(Vector2(_rp_dir.y, -_rp_dir.x))
		var gap := pr.x - along
		var rail: bool = o[0] is AnimatableBody3D and not (o[0] is AICar)
		var room := side + width * 0.5 + (TrafficFlow.PASS_AIR - 0.05 if rail else 0.3)
		var y := pr.y - my_y
		if o[0] == _evade_o and _evade > 0.0:
			# wird gerade umfahren: nur die tatsächliche Überdeckung zählt, langsam vorbeiziehen
			if absf(y) < room - 0.25 and gap > -1.0:
				_near_cap = minf(_near_cap, (1.6 if gap > 2.0 else 0.9) if gap > 0.4 else 0.0)
			else:
				_near_cap = minf(_near_cap, 4.5)
			continue
		if absf(y) < room and gap > -along:
			if rail and od.dot(_rp_dir) < -0.85:
				if _dodge_t <= 0.0:
					_dodge = clampf(room - absf(y), 0.2, 0.75)      # Straßenbahn auf eingleisiger Strecke entgegen: an den Rand
				_dodge_t = 0.9
				continue
			if vl < -2.0:
				continue                             # kommt entgegen: _threat
			# Vor einem Liegenbleiber hält man so viel Abstand, dass man noch um ihn herumkommt
			if on_mw == 1 and lane_cnt > 1:
				if lane_shift != 0.0:
					# Bin ich schon beim Hinüberziehen, zählt, wo ich dort sein werde
					var aside := maxf(absf(lane_shift) - 1.2 * clampf(speed / 5.0, 0.0, 1.0) * maxf(gap, 0.0) / maxf(speed, 0.5), 0.0) * signf(lane_shift)
					if absf(pr.y - aside + _side) > room:
						continue
				elif vl < 1.0:
					gap = maxf(gap - TrafficFlow.STAND_OFF, 0.3)
			elif speed > 0.5 and gap > 4.5 and _parked(o[0]):
				gap -= 3.2
			_note(gap, maxf(vl, 0.0), o[0])
			continue
		# quert gleich: Wo ist es, wenn ich dort bin?
		if absf(vq) > 0.6 and signf(vq) != signf(y):
			var t_in := (absf(y) - room) / absf(vq)
			var t_out := (absf(y) + room) / absf(vq)
			var t_me := maxf(gap, 0.0) / maxf(speed, 1.0)
			if t_in < 3.0 and t_me > t_in - 0.6 and t_me < t_out + 0.4 and gap > 0.0:
				_note(gap - 0.5, maxf(vl, 0.0), o[0])


func _threat() -> void:
	## Der Spieler hält mit Tempo auf mich zu: hupen, Lichthupe, bremsen und nach rechts ausweichen
	if traffic.ignore_player or traffic.player == null or _flee_t > 0.0:
		return
	var p := traffic.player as RigidBody3D
	if p == null:
		return
	var r := Vector2(p.global_position.x - pos.x, p.global_position.z - pos.z)
	var d := r.length()
	if d > 70.0 or absf(p.global_position.y - pos.y) > 4.0:
		return
	var fwd := Vector2(-sin(heading), -cos(heading))
	var w := Vector2(p.linear_velocity.x, p.linear_velocity.z) - fwd * speed
	var c := w.length()
	if c < 7.0 or r.dot(w) >= 0.0:
		return
	var t := -r.dot(w) / (c * c)
	if t > 2.6:
		return
	var miss := r + w * t
	if miss.length() > (3.0 if r.dot(fwd) > 0.0 else 2.4):
		return
	var pv := Vector2(p.linear_velocity.x, p.linear_velocity.z)
	var head_on := pv.dot(fwd) < -3.0 and r.dot(fwd) > 0.0
	var rgt := Vector2(-fwd.y, fwd.x)
	if head_on:
		# So weit zur Seite, dass beide aneinander vorbeikommen, notfalls über den Bordstein. Steht dort etwas (Baum,
		# Mast, geparktes Auto), bleibt nur ein kleiner Schlenker und die Vollbremsung.
		_flash_t = 1.2
		_near_a = minf(_near_a, -5.5 if t < 1.5 else -2.5)
		var y := miss.dot(rgt)                           # Spieler rechts von mir positiv
		var want := (width + 1.9) * 0.5 + 0.6
		if _dodge_t <= 0.0:
			_dodge = clampf(want + y, 0.8, 2.6) if y < 0.6 else -0.9
			_dodge_max = 1.0 if _dodge > 1.0 and _blocked_beside(fwd, rgt, _dodge) else 2.6
			_dodge = minf(_dodge, _dodge_max)
		elif _dodge > 0.0:
			# in der Kurve kommt er anders an als zuerst geschätzt: nachbessern, aber nie zurück in seinen Weg
			_dodge = maxf(_dodge, minf(_side + want + y, _dodge_max))
		_dodge_t = 1.4
	elif absf(pv.normalized().dot(fwd)) < 0.7:
		# von der Seite: vor ihm bremsen, hinter ihm Gas geben
		if miss.dot(fwd) > -0.5:
			_near_a = minf(_near_a, -8.0)
		_dodge = -signf(r.dot(rgt)) * 0.9
		_dodge_t = 0.9
	elif t < 1.1:
		_dodge = 0.8                                 # von hinten: etwas Platz machen
		_dodge_t = 0.9
	if t < 1.6 and _honk_t <= 0.0 and (honker or head_on):
		_honk_now()
	if t < 0.9:
		_hazard_t = maxf(_hazard_t, 2.5)


## Steht seitlich voraus etwas Festes, dort wohin ich ausweichen will?
func _blocked_beside(fwd: Vector2, rgt: Vector2, by: float) -> bool:
	var a := pos + Vector3(0.0, 0.7, 0.0)
	var y := by + width * 0.5
	for k in 2:
		var b := a + Vector3(fwd.x, 0.0, fwd.y) * (7.0 + 9.0 * k) + Vector3(rgt.x, 0.0, rgt.y) * y
		var q := PhysicsRayQueryParameters3D.create(a, b, 1 | 4, [get_rid()])
		if not get_world_3d().direct_space_state.intersect_ray(q).is_empty():
			return true
	return false


func _parked(o) -> bool:
	return traffic.player_still > 2.5 if o == traffic.player else _standing(o)


func _standing(o) -> bool:
	## Steht das Hindernis dauerhaft (Spieler hält, Wrack)? Wartende Fahrzeuge im Verkehr zählen nicht.
	if o == null or not is_instance_valid(o):
		return false
	if o is AICar:
		var oc := o as AICar
		if oc.standing():
			return true                               # Einsatzwagen am Unfallort, liegengebliebener Bus
		return oc.wrecked and (oc.wreck == null or oc.wreck.linear_velocity.length() < 0.4)
	if o is RigidBody3D:
		return (o as RigidBody3D).linear_velocity.length() < 0.4
	return false


func _evade_think(delta: float) -> void:
	## Hupen und Umfahren: Steht ein Hindernis länger als die Geduld des Fahrers im Weg, wird gehupt und, wenn links
	## genug Platz und kein Gegenverkehr ist, langsam links vorbeigefahren.
	_honk_t = maxf(_honk_t - delta, 0.0)
	if blocker != null and not is_instance_valid(blocker):
		blocker = null
	if _evade_o != null and not is_instance_valid(_evade_o):
		_evade_o = null
	var fwd := Vector3(-sin(heading), 0, -cos(heading))
	var right := Vector3(-fwd.z, 0, fwd.x)
	if _evade > 0.0:
		var gone := not _standing(_evade_o)
		if not gone:
			var at: Vector3 = (_evade_o as AICar).world_pos() if _evade_o is AICar else (_evade_o as Node3D).global_position
			var half := (_evade_o as AICar).length * 0.5 if _evade_o is AICar else 2.3
			gone = (at - pos).dot(fwd) < -(rear_ext + half + 1.2)     # auch das vordere Ende eines Busses muss hinter mir liegen
			if _evade_onc:
				traffic.hold_way(_evade_o, at, fwd)
		_evade_t = _evade_t + delta if speed < 0.2 else 0.0
		if gone or _evade_t > 12.0:
			# vorbei, oder es klemmt: zurück in die Spur, später neu versuchen
			_evade = 0.0
			_evade_o = null
			blocked_t = 0.0
		return
	if is_bus or speed > 0.3 or _limit != "obstacle" or not _standing(blocker):
		return
	if honker and _honk_t <= 0.0 and blocked_t > patience * 0.3 and blocker == traffic.player:
		if traffic.rng.randf() < 0.35:
			_flash_t = 0.7
		_honk_now()
	if on_mw == 1 and lane_cnt > 1:
		return                                        # hier wechselt man den Fahrstreifen (MotorwayFlow), statt sich vorbeizuschieben
	if _alley:
		return                                        # neben der Fahrgasse stehen geparkte Wagen, vorbei oder zurück regelt Alleys
	# Umfahren kann nur der Erste in der Schlange, und den drängen die Wagen hinter ihm
	var pat := minf(patience, 9.0)
	if traffic.way_open(blocker):
		pat = 1.0                                     # der Gegenverkehr wartet gerade: gleich hinterher
	if blocked_t < pat or (_flow_why == 1 and _flow_lead >= 0 and _flow_lead != traffic.flow.pl):
		return
	var op: Vector3 = (blocker as AICar).world_pos() if blocker is AICar else (blocker as Node3D).global_position
	# Ausmaße des Hindernisses aus meiner Sicht: Quer stehend ist es breiter und kürzer
	var ob := blocker as AICar
	var hl := ob.length * 0.5 if ob != null else 2.3
	var hw := ob.width * 0.5 if ob != null else 0.95
	var od: Vector3 = -(ob.wreck if ob != null and ob.wreck != null else blocker as Node3D).global_basis.z
	var co := minf(absf(Vector2(od.x, od.z).normalized().dot(Vector2(fwd.x, fwd.z))), 1.0)
	var sn := sqrt(1.0 - co * co)
	var bare := width * 0.5 + hl * sn + hw * co        # näher seitlich hieße Berührung
	var w0 := bare + 0.55
	var ox := (op - pos).dot(right)
	# Links vorbei, auf offener Strecke nur ohne Gegenverkehr. In der Kreuzung oder neben einem zweiten Streifen geht es
	# auch rechts herum, dort zählen nur die nächsten Meter.
	var net := traffic.flow.net
	var on_conn := way_i < way.size() and (net.l_de[way[way_i]] < 0 or net.len_[way[way_i]] < 15.0)
	var of := (op - pos).dot(fwd)
	var nl := maxf(w0 - ox, 0.4)
	var nr := maxf(w0 + ox, 0.4)
	var most := 5.2 if on_conn else 3.8
	# Vorbeifahren dauert sechs bis acht Sekunden. Wartet der Gegenverkehr noch nicht, muss er weit genug weg sein, um in Ruhe
	# anhalten zu können, wenn er mich auf seiner Spur sieht.
	var far := 45.0 if lane_no < lane_cnt - 1 or nl < 1.6 or traffic.way_open(blocker) else 74.0
	far += maxf(hl - 2.5, 0.0) * 5.0                  # an einem Bus dauert es länger
	var left_ok := nl <= most and _way_clear(fwd, right, nl, 16.0 if on_conn else far, of + (5.0 if on_conn or nl < 1.6 else 18.0))
	var right_ok := nr <= most and (on_conn or lane_no > 0) and (not left_ok or (on_conn and nr < nl)) and _way_clear(fwd, right, -nr, 16.0, of + 5.0)
	if not left_ok and not on_conn and lane_no >= lane_cnt - 1 and blocked_t > pat + 2.0:
		traffic.ask_way(blocker, op, fwd)             # der Gegenverkehr reißt nicht ab: um eine Lücke bitten
	if not left_ok and not right_ok:
		return
	var side_ := -1.0 if right_ok else 1.0
	var need := nr if right_ok else nl
	_evade_dir = side_
	_evade = need
	_evade_o = blocker
	_evade_onc = side_ > 0.0 and not on_conn and lane_no >= lane_cnt - 1
	blocked_t = 0.0
	# zu dicht aufgefahren, um auszuscheren: erst ein Stück zurücksetzen (wenn hinten frei ist)
	# (für den seitlichen Versatz braucht er bei vollem Einschlag gut das Anderthalbfache an Weg)
	var gap := (op - pos).dot(fwd) - front_ext - (hl * co + hw * sn)
	_evade_t = 0.0
	_back_d = _room_back(need * 1.6 + 0.8 - gap, 0)
	if absf(ox) > bare + 0.05 and gap < 1.0:
		_back_d = 0.0                                 # stehe schon halb daneben: einfach weiter vorbeiziehen
	elif gap + _back_d < need * 1.15:
		# hinten steht schon der Nächste, vorn reicht der Platz nicht: warten, statt anzuecken
		_evade = 0.0
		_evade_o = null
		_back_d = 0.0
		blocked_t = pat * 0.7
		return
	if OS.has_environment("DRESDEN_EVADE"):
		print("EVADE uid %d umfährt %s %s, Versatz %.1f m, Geduld %.0f s" % [uid, "Spieler" if blocker == traffic.player else "Wrack", "links" if side_ > 0.0 else "rechts", need, patience])


## So weit (höchstens want) kann ich zurücksetzen. Steht der Nächste dicht dahinter, rückt er mit zurück, bis zu vier Wagen
## tief: sonst käme der Erste einer Schlange nie von einem Hindernis weg, an das er dicht aufgefahren ist.
func _room_back(want: float, depth: int) -> float:
	var room := minf(want, minf(7.5, way_s))
	if room <= 0.0 or wrecked or speed > 0.3:
		return 0.0
	var fwd := Vector3(-sin(heading), 0, -cos(heading))
	var right := Vector3(-fwd.z, 0, fwd.x)
	var near: Object = null
	var space := INF
	for o in traffic.nearby_obstacles(pos, rear_ext + room + 12.0):
		if o == self:
			continue
		var q: Vector3 = (o as AICar).world_pos() if o is AICar else (o as Node3D).global_position
		var fb := -(q - pos).dot(fwd)
		if fb > 0.0 and absf((q - pos).dot(right)) < width + 0.6:
			var sp := fb - rear_ext - ((o as AICar).front_ext if o is AICar else 9.0) - 1.0
			if sp < space:
				space = sp
				near = o
	if not traffic.ignore_player:
		var pq: Vector3 = traffic.player.global_position - pos
		if pq.dot(fwd) < 0.0 and absf(pq.dot(right)) < width + 0.6 and -pq.dot(fwd) - rear_ext - 3.5 < space:
			space = -pq.dot(fwd) - rear_ext - 3.5
			near = null
	space = maxf(space, 0.0)
	if space < room and near is AICar and depth < 4:
		var b := near as AICar
		if not b.is_bus and b.slot >= 0 and cos(b.heading - heading) > 0.8 and b._evade <= 0.0:
			var more := b._room_back(room - space, depth + 1)
			b._back_d = maxf(b._back_d, more)
			space += more
	return minf(room, space)


## Ist der um shift nach links (negativ: rechts) versetzte Fahrschlauch auf den nächsten Metern frei? Wer weiter als
## stand voraus steht, lässt mich gerade vor oder ist nur das Ende der nächsten Schlange.
func _way_clear(fwd: Vector3, right: Vector3, shift: float, reach: float, stand: float) -> bool:
	for o in traffic.nearby_obstacles(pos + fwd * (reach * 0.45), reach * 0.55 + 23.0):
		if o == self or o == blocker:
			continue
		var q: Vector3 = (o as AICar).world_pos() if o is AICar else (o as Node3D).global_position
		var f := (q - pos).dot(fwd)
		if o is AICar and (o as AICar).speed < 0.3 and (o as AICar)._evade <= 0.0:
			# Stehende: weit voraus lassen sie mich vor, neben und hinter mir reicht eine Handbreit Platz
			if f > stand or f < 1.0 or absf((q - pos).dot(right) + shift) > (width + (o as AICar).width) * 0.5 + 0.3:
				continue
		if f > -6.0 and f < reach and absf((q - pos).dot(right) + shift) < width + 0.9:
			return false
	if not traffic.ignore_player and blocker != traffic.player:
		var pq: Vector3 = traffic.player.global_position - pos
		if pq.dot(fwd) > -6.0 and pq.dot(fwd) < reach and absf(pq.dot(right) + shift) < width + 0.9:
			return false
	return true


var _evade_onc := false        # fahre dabei auf der Gegenspur
var _courteous := false        # habe mich entschieden, jemanden vorzulassen


## Auf der Gegenspur kommt jemand an einem Hindernis nicht vorbei: davor anhalten und ihn vorlassen
func _courtesy_cap() -> float:
	var was := _courteous
	_courteous = false
	if flow_kind() == 2:
		return INF
	var fwd := Vector2(-sin(heading), -cos(heading))
	var cap := INF
	for k in traffic.way_asked:
		var g: Array = traffic.way_asked[k]
		if float(g[2]) < traffic.flow.time or fwd.dot(g[1]) > -0.7:
			continue
		var d: Vector2 = g[0] - Vector2(pos.x, pos.z)
		var ds := d.dot(fwd) - front_ext - 22.0
		if absf(d.dot(Vector2(-fwd.y, fwd.x))) > 7.0 or ds < -4.0 or ds > _reach:
			continue
		# Ist schon jemand auf meiner Spur, wird auch kräftig gebremst, sonst nur, wenn es bequem geht
		var hard := float(g[5]) > traffic.flow.time
		if not was and speed * speed > 2.0 * (6.0 if hard else brake_comf) * maxf(ds + (12.0 if hard else 0.0), 0.0):
			continue
		_courteous = true
		cap = minf(cap, _stop_speed(ds))
	return cap


func _honk_now() -> void:
	_honk_t = traffic.rng.randf_range(5.0, 14.0)
	if OS.has_environment("DRESDEN_EVADE"):
		print("EVADE uid %d hupt" % uid)
	if _honk == null:
		var st: AudioStream = load("res://assets/audio/car/horn_ext_loop.ogg")
		if st == null:
			return
		_honk = AudioStreamPlayer3D.new()
		_honk.stream = st
		_honk.unit_size = 14.0
		_honk.max_distance = 120.0
		_honk.pitch_scale = traffic.rng.randf_range(0.88, 1.14)
		if AudioServer.get_bus_index(GameSettings.VEHICLE_BUS) >= 0:
			_honk.bus = GameSettings.VEHICLE_BUS
		add_child(_honk)
	_honk.play()
	var dur := traffic.rng.randf_range(0.35, 1.1)
	get_tree().create_timer(dur).timeout.connect(func(): if is_instance_valid(_honk): _honk.stop())


func _special_limit(_delta: float) -> float:
	return _emergency_yield()      # Busse: Haltestellen (eigene Fassung)


func _emergency_yield() -> float:
	## Nähert sich von hinten ein Einsatzfahrzeug mit Blaulicht (bis 90 m, gleiche Straße): Platz machen und fast anhalten,
	## bis es vorbei ist. Auf mehreren Streifen entsteht die Rettungsgasse: links fährt nach links, alle anderen nach rechts.
	_yield_shift = 0.0
	if traffic == null or traffic.emergency.is_empty():
		return INF
	var fwd := Vector3(-sin(heading), 0.0, -cos(heading))
	for e in traffic.emergency:
		if e == self or not is_instance_valid(e):
			continue
		var ec: AICar = e
		var d := pos - ec.pos
		d.y = 0.0
		var dist := d.length()
		if dist > 90.0 or dist < 0.5:
			continue
		var ef := Vector3(-sin(ec.heading), 0.0, -cos(ec.heading))
		# vor dem Einsatzfahrzeug, auf seiner Straße. Auch der Gegenverkehr macht Platz, der Querverkehr nicht.
		if d.dot(ef) < -4.0 or absf(d.cross(ef).y) > 9.0 or absf(fwd.dot(ef)) < 0.5:
			continue
		var left := lane_cnt > 1 and lane_no == lane_cnt - 1 and fwd.dot(ef) > 0.0
		_yield_shift = 1.0 if left else -1.25
		# zügig langsamer werden, aber keine Vollbremsung
		return maxf(1.5 if dist < 50.0 else 5.5, speed - 0.75)
	return INF


var _ped_t := 0.0              # Standzeit vor Fußgängern (Geduld)
var _zebra := Vector2.INF      # Übergang, vor dem ich mich zum Halten entschieden habe


const BRAKE_PED := 3.0         # so stark bremst jeder, um jemanden über den Zebrastreifen zu lassen (m/s²)


func _ped_cap() -> float:
	## Fußgänger auf der Fahrbahn (Peds.on_road_pts, alle 0,1 s neu): liegt einer voraus in meinem Fahrschlauch,
	## davor anhalten. Nach 15 s Stehen fährt der Fahrer vorsichtig an (kein Dauerstau vor Stehengebliebenen).
	if (traffic.ped_p.is_empty() and Peds.zebra_waits.is_empty()) or _ahead.size() < 2:
		_ped_t = 0.0
		_zebra = Vector2.INF
		return INF
	var cap := INF
	var me := _ahead[0]
	var my_y := lane_shift - _side
	var r2 := (_reach + 4.0) * (_reach + 4.0)
	for k in traffic.ped_p.size():
		var q: Vector3 = traffic.ped_p[k]
		var p := Vector2(q.x, q.z)
		if p.distance_squared_to(me) > r2 or absf(q.y - pos.y) > 4.0:
			continue
		var pr := _route_project(p)
		if pr.x <= 0.0:
			continue
		var dy := pr.y - my_y
		if absf(dy) > width * 0.5 + 1.5:
			# Noch neben meiner Spur, geht aber auf sie zu: rechtzeitig halten, statt knapp vor der Person vorbeizufahren. Wer meine
			# Spur schon hinter sich hat, hält mich nicht auf.
			var vy: float = traffic.ped_v[k].dot(Vector2(_rp_dir.y, -_rp_dir.x))
			if dy * vy > -0.05 or absf(vy) < 0.3:
				continue
			var there := (absf(dy) - width * 0.5 - 0.6) / absf(vy)
			var stop := pr.x - 3.0
			if there > pr.x / maxf(speed, 2.0) + 1.5 or stop < 0.5 or speed * speed > 2.0 * BRAKE_PED * stop:
				continue
			cap = minf(cap, _stop_speed(stop))
			continue
		cap = minf(cap, _stop_speed(pr.x - 2.0))
	var stop_at := Vector2.INF
	# Der Punkt liegt auf der Straßenmitte. Auf mehrstreifigen Straßen fährt der rechte Streifen weit daneben und muss trotzdem halten.
	var road_half := 4.5
	if slot >= 0 and traffic.flow.net.l_de[traffic.flow.lane[slot]] >= 0:
		road_half = clampf(float(traffic.flow.net.edges[traffic.flow.net.l_de[traffic.flow.lane[slot]] >> 1]["width"]) * 0.5 + 0.5, 4.5, 7.0)
	# Wartende am Zebrastreifen (Peds.zebra_waits, Punkt auf der Straßenmitte): anhalten, wenn das mit der
	# angenehmen Verzögerung noch geht, sonst durchfahren. Stehe ich, gehen sie los (dann in on_road_pts).
	for q in Peds.zebra_waits:
		var p := Vector2(q.x, q.z)
		if p.distance_squared_to(me) > r2 or absf(q.y - pos.y) > 4.0:
			continue
		var pr := _route_project(p)
		if pr.x <= 0.0 or absf(pr.y - my_y) > road_half:
			continue
		# Der Entschluss fällt einmal. Beim Bremsen läuft das Tempo der Vorgabe etwas nach, eine neue Abwägung kurz vor dem
		# Halt ließe den Wagen sonst wieder Gas geben.
		var ds := pr.x - 3.0
		if _zebra.distance_squared_to(p) > 1.0:
			if ds < 0.5 or speed * speed > 2.0 * maxf(brake_comf, BRAKE_PED) * ds:
				continue
		elif pr.x < 1.0:
			continue
		stop_at = p
		cap = minf(cap, _stop_speed(ds))
	_zebra = stop_at
	if cap < 0.5 and speed < 0.3:
		_ped_t += THINK
		if _ped_t > 15.0 and on_mw != 1:              # auf der Autobahn wechselt man den Fahrstreifen, statt sich vorbeizutasten
			cap = 1.5
			if _ped_t > 19.0:
				_ped_t = 0.0
	elif cap == INF:
		_ped_t = 0.0
	return cap


func _stop_speed(d_stop: float) -> float:
	## Tempo, mit dem ich in d_stop Metern angenehm zum Stehen komme
	return sqrt(2.0 * brake_comf * 0.85 * maxf(d_stop, 0.0)) if d_stop > 0.1 else 0.0


# --- Übergang zwischen AICar und Verkehrsfluss -----------------------------------------------------
var pinned := false            # an einem Unfall beteiligt: bleibt AICar, auch wenn es weit weg ist
var lost_t := 0.0              # so lange findet es nach einem Unfall keine Bahn


func standing() -> bool:
	return false               # Einsatzfahrzeug am Einsatzort


func flow_kind() -> int:
	## 0 fährt nach dem Verkehrsfluss, 1 wählt den Weg selbst (Bus), 2 mit Blaulicht
	return 1 if is_bus else 0


func give_driver(i: int) -> void:
	## Eigenart dieses Fahrers an seinen Platz im Verkehrsfluss geben
	var f := traffic.flow
	f.fac[i] = drive_fac
	f.tgap[i] = t_gap
	f.amax[i] = accel
	f.bcomf[i] = brake_comf
	f.alat[i] = a_lat
	f.react[i] = react_t
	f.yel[i] = yellow_b
	f.vmax[i] = v_max
	f.gap0[i] = s0
	f.temper[i] = clampf((2.2 - t_gap) / 1.2, 0.0, 1.0)
	f.v[i] = speed
	f.color[i] = paint
	for k in f.models.size():
		if String(f.models[k][0]) == model_file and int(f.models[k][5]) < 0:
			f.model[i] = k


func leave_to_flow(f: TrafficFlow) -> void:
	## Ab jetzt rechnet und zeichnet der Verkehrsfluss dieses Fahrzeug
	sync(f, 0.0)
	if slot < 0:
		return
	f.lat[slot] = clampf(_side - lane_shift, -3.9, 3.9)
	f.lat_v[slot] = 0.0
	f.mode[slot] = TrafficFlow.FLOW
	slot = -1


# --- Licht -----------------------------------------------------------------------------------------
static var no_light_params := OS.has_environment("DRESDEN_NOLIGHTPARAMS")


var _beam: SpotLight3D             # Lichtfleck vor dem Auto, erst bei Dunkelheit angelegt


func _update_lights(delta: float) -> void:
	_light_t -= delta
	if _light_t > 0.0 or no_light_params:
		return
	_light_t = 0.12
	var ind := 2 if wrecked or _hazard_t > 0.0 else _own_ind()
	_ind = ind
	var dark := traffic.night > 0.3 or traffic.rain > 0.5
	var on := dark
	if _flash_t > 0.0:
		on = int(_flash_t / 0.16) % 2 == 0       # Lichthupe
	if wrecked or slot < 0:
		parked_for = 0.0                         # in der Lücke angefahren worden: Warnblinker und Licht gehen vor
	var engine_off := parked_for > 2.5           # Motor aus: Fahrlicht und Tagfahrlicht erlöschen kurz nach dem Halt
	_cabin_light(dark and engine_off)
	if engine_off:
		on = false
		dark = false
		ind = 0
		_ind = 0
	var brake := _brake and parked_for <= 0.0    # in der Lücke geht der Fuß sofort von der Bremse
	if parked_for > 0.0:
		ind = 0
		_ind = 0
	if dark and _beam == null and model_root != null:
		_beam = CarModel.ai_beam(front_ext)
		model_root.add_child(_beam)
	if _beam != null and is_instance_valid(_beam):
		_beam.visible = dark and not wrecked
	# nur bei Änderung an den Renderer, sonst kostet jedes Auto bei jedem Schritt mehrere Aufrufe je Leuchte
	var state := (64 if engine_off else 0) | (1 if on else 0) | (2 if brake else 0) | ((ind + 1) << 2) | (32 if wrecked else 0)
	_light_all += 1
	if state == _light_state and _light_all < 25:
		return
	_light_state = state
	_light_all = 0
	for li in lights:
		# nach einem Unfall kann das Schadensmodell Bauteile ersetzt haben: ungültige Einträge überspringen
		# (führte im Prüfstand zu einem Absturz, Signal 11)
		if not is_instance_valid(li):
			continue
		var mi := li as MeshInstance3D
		if mi == null or not mi.is_inside_tree():
			continue
		mi.set_instance_shader_parameter("lights_on", 1.0 if on else 0.0)
		mi.set_instance_shader_parameter("brake_on", 1.0 if brake else 0.0)
		mi.set_instance_shader_parameter("ind_l", 1.0 if ind == -1 or ind == 2 else 0.0)
		mi.set_instance_shader_parameter("ind_r", 1.0 if ind == 1 or ind == 2 else 0.0)
		mi.set_instance_shader_parameter("run_on", 0.0 if wrecked or engine_off else 1.0)       # Tagfahrlicht


var _light_all := 0
var parked_for := 0.0          # Sekunden seit dem Einparken, bis das parkende Modell übernimmt (TrafficParking)
var _cabin: OmniLight3D


## Wer im Dunkeln aussteigt, hat kurz Innenlicht. Reichweite so klein, dass es im Wagen bleibt.
func _cabin_light(on: bool) -> void:
	if on == (_cabin != null):
		return
	if not on:
		_cabin.queue_free()
		_cabin = null
		return
	if model_root == null:
		return
	_cabin = OmniLight3D.new()
	_cabin.light_color = Color(1.0, 0.86, 0.66)
	_cabin.light_energy = 0.5
	_cabin.omni_range = 1.5
	_cabin.shadow_enabled = false
	_cabin.position = Vector3(0.0, 1.25, 0.0)
	model_root.add_child(_cabin)


func _own_ind() -> int:
	if _evade > 0.0:
		return -1
	return _flow_ind


# --- Zusammenstoß / Wrack-Modus -------------------------------------------------------------------
func velocity() -> Vector3:
	if wrecked and wreck != null:
		return wreck.linear_velocity
	return Vector3(-sin(heading), 0, -cos(heading)) * speed


## Vom Spieler gemeldeter Stoß: dv = Geschwindigkeitsänderung dieses Autos, w_y = Drehimpuls-Anteil (rad/s).
var damage: CarDamage             # Verformung (erst beim ersten Treffer angelegt)
var crash_sev := 0.0              # aufsummierte Stoßstärke (m/s Geschwindigkeitsänderung)
var disabled := false             # nicht mehr fahrbereit: bleibt mit Warnblinker liegen
var _shock_t := 0.0               # Schrecksekunden nach einem Unfall, bevor es weitergeht


func player_impact(dv: Vector3, w_y: float, at: Vector3 = Vector3.INF, n: Vector3 = Vector3.ZERO) -> void:
	var sev := dv.length()
	crash_sev += sev
	# leichter Rempler: kurzer Schreck; mittlerer Unfall: 8–25 s stehen; schwer (ab 5 m/s oder mehrfach getroffen):
	# nicht mehr fahrbereit
	_shock_t = maxf(_shock_t, 1.0 + sev * traffic.rng.randf_range(2.0, 4.5))
	if sev > 5.0 or crash_sev > 9.0:
		disabled = true
	if honker and sev < 3.0 and _honk_t <= 0.0:
		_honk_now()
	if wrecked:
		if wreck != null:
			wreck.sleeping = false
			wreck.apply_central_impulse(dv * mass_kg())
	else:
		_make_wreck(velocity() + dv, w_y)
	_dent(at, n, sev)


var _halt_ms := 0                 # bis dahin steht der Bus nach einem Unfall (Uhr in ms)


## Linienbus und Lkw nach einem Stoß: Beule, Warnblinker, Haltezeit in s. 11 t ändern ihr Tempo kaum, deshalb eigene
## Schwellen: 0,3 m/s bekommt ein Bus von einem Pkw mit rund 8 km/h, 1,0 m/s mit rund 27 km/h. Ab da bleibt er liegen.
func crash_hold(at: Vector3, n: Vector3, sev: float) -> float:
	crash_sev += sev
	_dent(at, n, sev)
	if sev > 1.0 or crash_sev > 2.0:
		disabled = true
	var now := Time.get_ticks_msec()
	_halt_ms = maxi(_halt_ms, now + int(1000.0 * (5.0 if sev < 0.3 else traffic.rng.randf_range(20.0, 40.0))))
	var t := INF if disabled else (_halt_ms - now) * 0.001
	set("_hazard_t", t)                      # Warnblinker, falls das Verkehrsskript ihn über diese Zeit steuert
	return t


## Scheinwerferkegel nach einem Treffer: er verliert je ausgefallener Leuchte die Hälfte
func _dim() -> void:
	if damage == null or _beam == null or not is_instance_valid(_beam):
		return
	if not _beam.has_meta("voll"):
		_beam.set_meta("voll", _beam.light_energy)
	_beam.light_energy = float(_beam.get_meta("voll")) * (1.0 - damage.head_dmg)


## Beule an der Aufprallstelle (at: Weltpunkt, n: Stoßrichtung von mir zum Gegner)
func _dent(at: Vector3, n: Vector3, sev: float) -> void:
	if at == Vector3.INF or model_root == null or not is_inside_tree():
		return
	# Aus der eigenen Geschwindigkeitsänderung auf die Annäherung zurückrechnen: dv = 1,15 · v · m1 / (m1 + m2), Gegner etwa ein Pkw.
	# Über sie entscheidet sich, ob es eine Beule gibt: Ein Sattelzug wird vom selben Stoß kaum langsamer als vorher
	var other := 1500.0
	var mr := CarDamage.noted(at, mass_kg() * other / (mass_kg() + other))
	var closing := sev * mass_kg() / (1.15 * mr)
	if closing < 1.0:
		return
	if damage == null:
		damage = CarDamage.new()
		damage.setup(self, model_root, {})
		damage.hard = CarDamage.hard_of(self)
		damage.on_change = _dim
	if wreck is DamageWreck:
		(wreck as DamageWreck).damage = damage
	damage.rebody()
	var inv := damage.frame(at)
	damage.strike(inv * at, inv.basis * (-n), closing, mr)
	if OS.has_environment("DRESDEN_EVADE"):
		print("DENT uid %d sev %.1f bei %s, Summe %.1f, liegengeblieben %s, Schreck %.0f s" % [uid, sev, str(inv * at), crash_sev, str(disabled), _shock_t])


func _make_wreck(v: Vector3, w_y: float) -> void:
	for m in markers:
		traffic.unregister(int(m["node"]), self)
	var dw := DamageWreck.new()
	wreck = dw
	wreck.name = "Wrack"
	traffic.add_child(wreck)
	wreck.global_transform = global_transform
	model_root.reparent(wreck, true)
	dw.setup(model_root, _box_size, (rear_ext - front_ext) * 0.5, mass_kg(), model_file)
	dw.damage = damage
	if damage != null:
		damage.rebody()
	wreck.linear_velocity = v
	wreck.angular_velocity = Vector3(0, w_y, 0)
	collision_layer = 0
	wrecked = true
	wreck_t = 0.0
	speed = 0.0
	_brake = false


func _wreck_process(delta: float) -> void:
	if wreck == null or not is_instance_valid(wreck):
		dead = true
		death = "wrack"
		return
	wreck_t += delta
	global_transform = wreck.global_transform
	if damage != null and (damage.mech.dead or damage.mech.fire > 0.0 or damage.wheel_lost.values().has(true)):
		disabled = true                       # Motor aus, Brand oder Rad ab: der fährt nicht mehr weiter
	_update_lights(delta)
	if wreck_t < 2.5:
		return
	if wreck.linear_velocity.length() > 0.6 or wreck.angular_velocity.length() > 0.35:
		return
	var b := wreck.global_transform.basis
	var upright := b.y.y > 0.85
	var h := atan2(b.z.x, b.z.z)
	var wp := wreck.global_position
	# zurück auf die Route?
	var best := INF
	var best_t := Vector2.ZERO
	for i in range(route_i, mini(route_i + 6, route.size() - 1)):
		var a: Vector3 = route[i]
		var c: Vector3 = route[i + 1]
		var ab := Vector2(c.x - a.x, c.z - a.z)
		var t := clampf(Vector2(wp.x - a.x, wp.z - a.z).dot(ab) / maxf(ab.length_squared(), 0.0001), 0.0, 1.0)
		var dd := (Vector2(a.x, a.z) + ab * t).distance_to(Vector2(wp.x, wp.z))
		if dd < best:
			best = dd
			best_t = ab.normalized()
	var want := atan2(-best_t.x, -best_t.y)
	_shock_t = maxf(_shock_t - delta, 0.0)
	if upright and not disabled and _shock_t <= 0.0 and best < 2.6 and absf(wrapf(want - h, -PI, PI)) < 0.8 and wreck_t > 3.0:
		# weiterfahren
		model_root.reparent(self, true)
		global_transform = Transform3D(Basis(Vector3.UP, h), wp)
		model_root.transform = Transform3D.IDENTITY
		pos = Vector3(wp.x, wp.y, wp.z)
		heading = h
		speed = 0.0
		_acc = 0.0
		_lead_ok = false
		lane_tgt = 0
		lane_shift = 0.0
		_evade = 0.0
		_evade_o = null
		wreck.queue_free()
		wreck = null
		wrecked = false
		collision_layer = 4
		blocked_t = 0.0
		_chk_t = 0.0
		return
	# bleibt liegen (Warnblinker), verschwindet, wenn der Spieler weit weg ist
	if wreck_t > 90.0 and global_position.distance_to(traffic.player.global_position) > 140.0:
		dead = true
		death = "wrack"
