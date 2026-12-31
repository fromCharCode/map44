class_name TrafficParking
extends RefCounted
## Ein- und Ausparken am Straßenrand. Ein parkendes Auto nahe der Kamera wird zum Fahrzeug im Verkehrsfluss und fährt mit
## Blinker los, ein passendes Fahrzeug aus dem Verkehr hält später in der frei gewordenen Lücke und wird wieder zum
## parkenden Auto. Modell, Lack und Platz stammen aus ParkedCars, dort bleibt jede Lücke ein normaler Eintrag.

const NEAR := 16.0             # näher an der Kamera wird nicht getauscht, dort fiele der Modellwechsel auf
const FAR := 120.0
const RUN := 13.0              # freie Strecke, die ein Wagen zum Ein- und Ausscheren braucht
const ROW := 11.5              # Mitte zu Mitte: so weit davor und dahinter darf kein anderes parkendes Auto stehen
const GAPS := 14               # so viele freie Plätze gibt es rund um die Kamera, damit zu fast jedem Modell einer passt

var traffic: Traffic
var gaps: Array = []           # freie Plätze [ParkedCars, Nummer, Bahn, Bogenlänge der Front, Versatz, Modell]
var coming := {}               # Platz im Verkehrsfluss -> [ParkedCars, Nummer, Frist]
var done_out := 0
var done_in := 0
var parked := {}               # Kennungen aus- und eingeparkter Wagen: für den Prüfstand kein Auftauchen aus dem Nichts
var _t := 4.0
var _in_t := 6.0


func _init(t: Traffic) -> void:
	traffic = t


## Einmal je Bild, während TrafficFlow nicht rechnet
func update(dt: float) -> void:
	if not coming.is_empty():
		_arrive(dt)
	_t -= dt
	_in_t -= dt
	if traffic.target_count <= 0 or (_t > 0.0 and _in_t > 0.0):
		return
	if traffic.cam == null or not (traffic.terrain is World):
		return
	if _in_t <= 0.0:
		# oft nachsehen: ein passender Wagen ist nur kurz an der richtigen Stelle
		_tidy()
		_in_t = 0.5
		if coming.size() < 3 and not gaps.is_empty() and _call_in():
			_in_t = traffic.rng.randf_range(3.0, 9.0)
	if _t <= 0.0:
		_t = traffic.rng.randf_range(2.0, 6.0)
		_open_gap()
		if done_out <= done_in + 3:                  # sonst leerten sich die Parkreihen mit der Zeit
			_drive_off()


## Plätze, die weit hinter uns liegen, wieder besetzen und vergessen
func _tidy() -> void:
	var c := traffic.cam.global_position
	for k in range(gaps.size() - 1, -1, -1):
		var g: Array = gaps[k]
		if not is_instance_valid(g[0]) or not (g[0] as Node).is_inside_tree():
			gaps.remove_at(k)                        # Kachel entladen
			continue
		var p: Vector3 = (g[0] as ParkedCars)._spots[g[1]][0]
		if p.distance_to(c) > FAR + 80.0 and not _reserved(g):
			_set_spot(g[0], g[1], true)
			gaps.remove_at(k)


func _reserved(g: Array) -> bool:
	for i in coming:
		if coming[i][0] == g[0] and coming[i][1] == g[1]:
			return true
	return false


## Unbemerkt einen Platz frei machen: Ganz lückenlose Parkreihen gibt es nicht, und wer einparken will, braucht eine Lücke
func _open_gap() -> void:
	if gaps.size() >= GAPS:
		return
	var c := traffic.cam.global_position
	var pc := _tile_parked(c)
	if pc == null:
		return
	var fw := -traffic.cam.global_basis.z
	var tries := 0
	for q in 80:
		var idx := traffic.rng.randi() % pc._spots.size()
		var sp: Array = pc._spots[idx]
		var d: Vector3 = (sp[0] as Vector3) - c
		var far := d.length()
		if not sp[6] or far < 45.0 or far > FAR + 40.0 or d.dot(fw) > far * traffic.flow.cam_cos:
			continue
		tries += 1
		if tries > 12:
			return
		if _blocked(pc, idx, -1.0):
			continue
		var g := _gap(pc, idx)
		if g.is_empty():
			continue
		_set_spot(pc, idx, false)
		gaps.append(g)
		return


func _gap(pc: ParkedCars, idx: int) -> Array:
	var sp: Array = pc._spots[idx]
	var md := _model_of(String(sp[1][0]))
	if md < 0:
		return []
	var b := _beside(sp[3], float(traffic.flow.models[md][1]))
	return [] if b.is_empty() else [pc, idx, b[0], b[1], b[2], md]


## Bahn neben einem Parkplatz: [Bahn, Bogenlänge der Front, Versatz nach rechts] oder leer
func _beside(xf: Transform3D, length: float) -> Array:
	var net := traffic.flow.net
	var fwd := Vector2(-xf.basis.z.x, -xf.basis.z.z).normalized()
	for l in net.near(xf.origin.x, xf.origin.z, 5.0):
		if net.l_de[l] < 0 or net.l_right[l] >= 0 or net.l_v[l] > 15.0:
			continue
		var q := net.project(l, xf.origin.x, xf.origin.z)
		if q.y < 1.5 or q.y > 4.3:
			continue
		var x := q.x + length * 0.5
		if x < RUN + length or x > net.len_[l] - RUN - 6.0:
			continue
		if net.dir_at(l, q.x).dot(fwd) < 0.96:
			continue
		return [l, x, q.y]
	return []


## Steht in der Fahrspur zwischen Parkplatz und Fahrbahn ein anderes parkendes Auto? sgn 1 = davor, -1 = dahinter
func _blocked(pc: ParkedCars, idx: int, sgn: float) -> bool:
	var grid := _grid_of(pc)
	var sp: Array = pc._spots[idx]
	var xf: Transform3D = sp[3]
	var fwd := -xf.basis.z * sgn
	var c := Vector2i(floori(xf.origin.x / 16.0), floori(xf.origin.z / 16.0))
	for gx in range(c.x - 1, c.x + 2):
		for gz in range(c.y - 1, c.y + 2):
			for k in grid.get(Vector2i(gx, gz), []):
				var o: Array = pc._spots[k]
				if k == idx or not o[6]:
					continue
				var d: Vector3 = (o[0] as Vector3) - xf.origin
				var a := d.dot(fwd)
				if a > 0.0 and a < ROW and absf(d.dot(xf.basis.x)) < 2.3:
					return true
	return false


var _grids := {}               # ParkedCars -> {Rasterfeld 16 m: Nummern der Plätze}


func _grid_of(pc: ParkedCars) -> Dictionary:
	var id := pc.get_instance_id()
	if _grids.has(id):
		return _grids[id]
	if _grids.size() > 12:
		_grids.clear()                                # Kacheln von früher
	var g := {}
	for k in pc._spots.size():
		var o: Vector3 = pc._spots[k][0]
		var c := Vector2i(floori(o.x / 16.0), floori(o.z / 16.0))
		if not g.has(c):
			g[c] = []
		g[c].append(k)
	_grids[id] = g
	return g


func _tile_parked(p: Vector3) -> ParkedCars:
	var t := (traffic.terrain as World).tile_at(p.x, p.z)
	if t == null or t.parked == null or not t.parked.is_inside_tree() or t.parked._spots.is_empty():
		return null
	return t.parked


func _drive_off() -> void:
	var c := traffic.cam.global_position
	var pc := _tile_parked(c)
	if pc == null:
		return
	var flow := traffic.flow
	var tries := 0
	for k in 60:
		var idx := traffic.rng.randi() % pc._spots.size()
		var sp: Array = pc._spots[idx]
		var d2 := (sp[0] as Vector3).distance_squared_to(c)
		if not sp[6] or d2 < NEAR * NEAR or d2 > FAR * FAR:
			continue
		tries += 1
		if tries > 14:
			return
		var g := _gap(pc, idx)
		if g.is_empty():
			continue
		var L := float(flow.models[g[5]][1])
		if not _lane_free(g[2], g[3], L) or _blocked(pc, idx, 1.0):
			continue
		var i := flow.add(g[2], g[3], 0.0, L, float(flow.models[g[5]][2]), TrafficFlow.FLOW)
		flow.model[i] = g[5]
		flow.color[i] = sp[4]
		flow.random_driver(i, TrafficFlow.CAR)
		flow.lat[i] = g[4]
		flow.go_t[i] = -1.6                        # erst blinken, dann anfahren
		flow.refresh(i)
		_set_spot(pc, idx, false)
		gaps.append(g)
		done_out += 1
		parked[traffic.vehicle_id(i)] = true
		return


## Kommt gerade ein Wagen auf eine Lücke zu, in die sein Modell gehört? Dann parkt er dort ein.
func _call_in() -> bool:
	var flow := traffic.flow
	var c := traffic.cam.global_position
	var off := traffic.rng.randi() % maxi(gaps.size(), 1)
	for k in gaps.size():
		var g: Array = gaps[(k + off) % gaps.size()]
		var pc: ParkedCars = g[0]
		var l: int = g[2]
		if l >= flow.l_last.size() or (pc._spots[g[1]][0] as Vector3).distance_squared_to(c) < NEAR * NEAR or _reserved(g):
			continue
		var j := flow._first_ahead(l, g[3])
		j = flow.behind[j] if j >= 0 else flow.l_last[l]
		while j >= 0:
			# Bremsweg und Strecke zum Ausscheren müssen noch reichen
			if (flow.model[j] == g[5] or _swappable(j, g[5])) and flow.ext[j] == 0 and flow.goal_l[j] < 0 and flow.mode[j] != TrafficFlow.GHOST \
					and float(g[3]) - flow.s[j] > RUN + 4.0 + flow.v[j] * flow.v[j] / 3.0 and absf(flow.lat[j]) < 0.3 \
					and not _blocked(pc, g[1], -1.0):
				flow.model[j] = g[5]
				flow.ln[j] = float(flow.models[g[5]][1])
				flow.wd[j] = float(flow.models[g[5]][2])
				flow.goal_l[j] = l
				flow.goal_s[j] = g[3]
				flow.goal_y[j] = g[4]
				coming[j] = [pc, g[1], 40.0]
				return true
			j = flow.behind[j]
	return false


## Das parkende Modell steht fest. Solange niemand den Wagen sieht und er nur als Rechengröße fährt, darf er es übernehmen.
func _swappable(j: int, m: int) -> bool:
	var flow := traffic.flow
	if flow.mode[j] != TrafficFlow.FLOW or flow.knd[j] >= TrafficFlow.TRUCK or traffic.car_at(j) != null or int(flow.models[flow.model[j]][5]) >= 0 or not flow.hidden_at(j):
		return false
	var b := flow.behind[j]
	return b < 0 or flow.s[j] - float(flow.models[m][1]) - flow.s[b] > 2.5


func _arrive(dt: float) -> void:
	var flow := traffic.flow
	for i in coming.keys():
		var e: Array = coming[i]
		e[2] -= dt
		if flow.mode[i] == TrafficFlow.FREE or flow.goal_l[i] < 0:
			coming.erase(i)                        # verunglückt oder entfernt
			continue
		var pc = e[0]
		var car := traffic.car_at(i)
		if e[2] < 0.0 or not is_instance_valid(pc) or flow.lane[i] != flow.goal_l[i]:
			if car != null:
				car.parked_for = 0.0                   # Licht wieder an
			flow.goal_l[i] = -1                    # hat nicht geklappt: weiterfahren
			flow.lat_to[i] = 0.0
			coming.erase(i)
			continue
		var y := car._side - car.lane_shift if car != null else flow.lat[i]
		if flow.v[i] > 0.05 or absf(flow.s[i] - flow.goal_s[i]) > 0.8 or absf(y - flow.goal_y[i]) > 0.35:
			continue
		var p := (pc as ParkedCars)._spots[e[1]][0] as Vector3
		if car != null:
			car.parked_for += dt                   # steht: Bremslicht sofort aus, Fahrlicht kurz darauf
		e[2] = maxf(e[2], 5.0)                     # neben dem Spieler bleibt er stehen, statt nach Ablauf der Frist wieder loszufahren
		if e[2] > 34.0 or (traffic.cam != null and p.distance_squared_to(traffic.cam.global_position) < 10.0 * 10.0):
			continue                                 # steht schon richtig, der Tausch hat Zeit
		if car != null and car.parked_for < 9.0:
			continue                                 # so lange dauert das Aussteigen
		(pc as ParkedCars)._spots[e[1]][4] = flow.color[i]
		_set_spot(pc, e[1], true)
		parked[traffic.vehicle_id(i)] = true
		traffic.take_out(i)
		coming.erase(i)
		for k in gaps.size():
			if gaps[k][0] == pc and gaps[k][1] == e[1]:
				gaps.remove_at(k)
				break
		done_in += 1


func _lane_free(l: int, x: float, L: float) -> bool:
	var flow := traffic.flow
	if flow.net.l_al[l] == 1 and not flow.alleys.vacant(flow, l):
		return false                                  # enge Straße: Es kommt gerade jemand durch
	var f := flow._first_ahead(l, x)
	if f >= 0 and flow.s[f] - flow.ln[f] - x < 9.0:
		return false
	var r := flow.behind[f] if f >= 0 else flow.l_last[l]
	if r >= 0:
		return x - L - flow.s[r] > 8.0 + flow.v[r] * 3.5
	return flow._rear_free(-1, l, x - L - 14.0, 0.0, false)


func _model_of(file: String) -> int:
	var m := traffic.flow.models
	for k in m.size():
		if String(m[k][0]) == file and int(m[k][5]) < 0:
			return k
	return -1


## Parkendes Auto zeigen oder wegnehmen, samt Kollision
func _set_spot(pc: ParkedCars, idx: int, on: bool) -> void:
	var sp: Array = pc._spots[idx]
	sp[6] = on
	if pc._near.has(idx):
		pc._leave(idx)
	pc._show_far(sp, on)
	if on:
		for it in pc._group_mms.get(sp[1], []):
			(it[0] as MultiMesh).set_instance_color(sp[2], sp[4])
	for body in pc.get_children():
		if body is StaticBody3D:
			for cs in body.get_children():
				if cs.has_meta("pk") and cs.get_meta("pk")[1] == sp[2] and cs.get_meta("pk")[0] == sp[1]:
					(cs as CollisionShape3D).set_deferred("disabled", not on)
					return
