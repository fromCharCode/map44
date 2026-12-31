extends RefCounted
## Messung der Autobahn im Verkehrsprüfstand: Tempo je Fahrstreifen und Fahrzeugart, Dichte, Abstände, Bremsungen, Stehende und
## Fahrstreifenwechsel im ganzen Umkreis des Verkehrsflusses. Arbeitet nur mit den Feldern von TrafficFlow, damit alter und
## neuer Stand mit derselben Elle gemessen werden.

const KIND := ["Pkw", "Transporter", "Lkw/Bus"]

var flow: TrafficFlow
var secs := 0.0
var n := 0
var v_by := {}                   # "Klasse n/k" -> PackedFloat32Array (Tempo km/h)
var v_kind := {}                 # Art -> PackedFloat32Array, nur Hauptfahrbahn
var km := {}                     # "Klasse n/k" -> Streifenlänge (km)
var head := PackedFloat32Array() # Zeitlücken (s) auf der Hauptfahrbahn über 60 km/h
var hard := {}                   # Fahrzeug -> bis dahin zählt dieselbe Vollbremsung nicht noch einmal
var hard_n := {}                 # Klasse -> Zahl
var hard_at: Array = []
var still := {}                  # Klasse -> Fahrzeugsekunden im Stand
var stops: Array = []
var stop_t := {}
var end_stop := 0                # Halt am Streifenende
var lc := {}                     # Fahrzeug -> Stand des Zählers
var lc_n := 0
var veh_s := 0.0                 # Fahrzeugsekunden auf der Hauptfahrbahn
var veh_km := 0.0
var lkw_left := 0.0              # Lkw ganz links bei drei und mehr Streifen (Fahrzeugsekunden)
var lkw_s := 0.0
var _was := {}


# --- Mitfahren: --mitfahren=<km/h> bewegt den Mittelpunkt des Verkehrs mit diesem Tempo über die Autobahn und zählt, was im Blickfeld
# erscheint oder verschwindet
var ride_l := -1
var ride_s := 0.0
var ride_km := 0.0
var ride_v := 30.0
var ride_t := 0.0
var behind_t := 0.0              # so lange hing er hinter einem Langsameren
var held := 0                    # hinter so vielen verschiedenen
var _lead := -1
var _rd := Vector2(0, -1)
var pop := []
var gone := []
var seen := {}                   # Fahrzeug -> [Geburt, Ort, war zu sehen]


func ride(traffic: Traffic, v: float, dt: float) -> void:
	var f := traffic.flow
	var net := f.net
	var p := traffic.player as Node3D
	if ride_l < 0:
		var best := INF
		for de in net.de_lane.size():
			var l := net.de_lane[de]
			if l < 0 or net.l_mw[l] != 1:
				continue
			var q := net.project(l, p.global_position.x, p.global_position.z)
			var d := net.at(l, q.x).distance_to(p.global_position)
			if d < best:
				best = d
				ride_l = l + net.de_n[de] - 1
				ride_s = q.x
		return
	# Der Spieler fährt als Verkehrsteilnehmer mit: Wer links vor ihm fährt, soll Platz machen. Bis dahin hält er Abstand
	traffic.ignore_player = false
	var j := f.ahead[f.pl] if f.pl >= 0 else -1
	var g := f.s[j] - f.ln[j] - f.s[f.pl] if j >= 0 else INF
	ride_v = clampf(ride_v + minf(TrafficFlow._idm(ride_v, g, f.v[j], 0.9, 3.0, 2.0, 3.0) if j >= 0 else 2.0, (v - ride_v) * 0.8) * dt, 0.0, v)
	if g < ride_v * 1.6 and f.v[j] < v - 4.0:
		behind_t += dt
		if j != _lead:
			held += 1
	_lead = j
	ride_t += dt
	ride_s += ride_v * dt
	ride_km += ride_v * dt / 1000.0
	(traffic.player as RigidBody3D).linear_velocity = Vector3(_rd.x, 0.0, _rd.y) * ride_v
	while ride_s > net.len_[ride_l]:
		var c := net.fwd(ride_l) if net.l_de[ride_l] >= 0 else net.c_to[ride_l]
		if c < 0:
			ride_s = net.len_[ride_l]
			break
		ride_s -= net.len_[ride_l]
		ride_l = c
	var at := net.at(ride_l, ride_s)
	var dir := net.dir_at(ride_l, ride_s)
	_rd = dir
	p.global_position = at + Vector3(0, 1.0, 0)
	p.global_rotation = Vector3(0, atan2(-dir.x, -dir.y), 0)
	traffic.cam.global_position = at + Vector3(-dir.x * 6.0, 3.0, -dir.y * 6.0)
	traffic.cam.global_rotation = Vector3(0, atan2(-dir.x, -dir.y), 0)


func _look(f: TrafficFlow) -> void:
	var now := {}
	for i in f.hi:
		if f.mode[i] == TrafficFlow.FLOW or f.mode[i] == TrafficFlow.GUIDED:
			var p := f.net.at(f.lane[i], f.s[i])
			var see := not f.hidden(p.x, p.z)
			var d := Vector2(p.x, p.z).distance_to(f.cam_p)
			var l := f.lane[i]
			var de := _cls(f.net, l)
			now[i] = [f.born[i], d, see, "%.0f m %s Art %d Modus %d Dienst %d v %.0f Rest %.0f" % [d, f.net.edges[de >> 1]["cls"], f.knd[i], f.mode[i], f.ext[i], f.v[i] * 3.6, f.net.len_[l] - f.s[i]]]
			# Beim ersten Mal ist die Liste leer: Was da schon fährt, ist nicht erschienen
			if see and not seen.is_empty() and (not seen.has(i) or float(seen[i][0]) != f.born[i]):
				pop.append(now[i][3])
	for i in seen:
		if seen[i][2] and (not now.has(i) or float(now[i][0]) != float(seen[i][0])):
			gone.append(seen[i][3])
	seen = now


func _cls(net: LaneNet, l: int) -> int:
	var de := net.l_de[l] if net.l_de[l] >= 0 else net.l_de[net.c_to[l]]
	return de


func sample(f: TrafficFlow, dt: float) -> void:
	flow = f
	secs += dt
	n += 1
	var net := f.net
	if ride_l >= 0:
		_look(f)
	if n % 50 == 1:
		km.clear()
		for ei in f.act:
			var e: Dictionary = net.edges[ei]
			if String(e["cls"]) in ["motorway", "motorway_link"] and net.de_lane[ei * 2] >= 0:
				for k in net.de_n[ei * 2]:
					var key := "%s %d/%d" % [e["cls"], k + 1, net.de_n[ei * 2]]
					km[key] = float(km.get(key, 0.0)) + float(e["len"]) / 1000.0
	for i in f.hi:
		if f.mode[i] != TrafficFlow.FLOW and f.mode[i] != TrafficFlow.GUIDED:
			continue
		var l := f.lane[i]
		var de := _cls(net, l)
		var c := String(net.edges[de >> 1]["cls"])
		if not (c in ["motorway", "motorway_link"]):
			_was.erase(i)
			continue
		var kmh := f.v[i] * 3.6
		var art := 2 if f.wd[i] > 2.3 else (1 if f.wd[i] > 1.95 else 0)
		if net.l_de[l] >= 0:
			var key := "%s %d/%d" % [c, net.l_k[l] + 1, net.de_n[de]]
			if n % 5 == 0:
				if not v_by.has(key):
					v_by[key] = PackedFloat32Array()
				v_by[key].append(kmh)
			if c == "motorway":
				if n % 5 == 0:
					if not v_kind.has(art):
						v_kind[art] = PackedFloat32Array()
					v_kind[art].append(kmh)
					var j := f.ahead[i]
					if j >= 0 and f.v[i] > 16.0:
						head.append((f.s[j] - f.ln[j] - f.s[i]) / f.v[i])
				if art == 2:
					lkw_s += dt
					if net.de_n[de] >= 3 and net.l_left[l] < 0:
						lkw_left += dt
		if c == "motorway":
			veh_s += dt
			veh_km += f.v[i] * dt / 1000.0
		if _was.has(i) and int(_was[i]) != f.lc_rev[i]:
			lc_n += 1
		_was[i] = f.lc_rev[i]
		if f.acc[i] < -4.0 and f.time > float(hard.get(i, 0.0)):
			hard[i] = f.time + 5.0
			hard_n[c] = int(hard_n.get(c, 0)) + 1
			if hard_at.size() < 14:
				var p := net.at(l, f.s[i])
				hard_at.append("%s (%.0f, %.0f) v %.0f a %.1f Grund %d%s Alter %.0f" % [c, p.x, p.z, kmh, f.acc[i], f.why[i], " Verb." if net.l_de[l] < 0 else " Str. %d/%d" % [net.l_k[l] + 1, net.de_n[de]], f.time - f.born[i]])
		if kmh < 4.0:
			still[c] = float(still.get(c, 0.0)) + dt
			stop_t[i] = float(stop_t.get(i, 0.0)) + dt
			if float(stop_t[i]) >= 2.0 and float(stop_t[i]) - dt < 2.0:
				if f.why[i] == 5:
					end_stop += 1
				if stops.size() < 14:
					var p := net.at(l, f.s[i])
					stops.append("%s (%.0f, %.0f) Grund %d Rest %.0f m%s" % [c, p.x, p.z, f.why[i], net.len_[l] - f.s[i], " Verb." if net.l_de[l] < 0 else " Str. %d/%d" % [net.l_k[l] + 1, net.de_n[de]]])
		else:
			stop_t.erase(i)


static func _q(a: PackedFloat32Array, p: float) -> float:
	return a[clampi(int(a.size() * p), 0, a.size() - 1)] if a.size() > 0 else 0.0


func report() -> void:
	var need := 0.0
	var parts := []
	if flow == null:
		return
	for ei in flow.act:
		for de in [ei * 2, ei * 2 + 1]:
			if flow.net.de_ok[de] == 1 and LaneNet.mw_kind(flow.net.edges[ei]) == 1:
				need += flow.expected(de)
				parts.append("%d: %.1f auf %.0f m" % [de, flow.expected(de), flow.net.edges[ei]["len"]])
	print("  AUTOBAHN Soll %.0f Fahrzeuge auf %d aktiven Kanten, Zufluss %s" % [need, parts.size(), flow.src_r])
	print("    ", parts.slice(0, 12))
	if ride_l >= 0:
		print("  MITFAHRT Ø %.0f km/h, %.0f von %.0f s hinter %d Langsameren" % [ride_km / maxf(ride_t, 1.0) * 3600.0, behind_t, ride_t, held])
		print("  MITFAHRT %.1f km: im Blickfeld erschienen %d, verschwunden %d" % [ride_km, pop.size(), gone.size()])
		for q in pop.slice(0, 12):
			print("    erschienen ", q)
		for q in gone.slice(0, 12):
			print("    verschwunden ", q)
	if veh_s < 1.0 and still.is_empty():
		return
	print("  AUTOBAHN %.0f s, Ø %.0f Fahrzeuge auf der Hauptfahrbahn, Ø %.0f km/h, Streifenwechsel %.2f je Fahrzeug-km" % [secs, veh_s / maxf(secs, 0.1), veh_km / maxf(veh_s, 0.1) * 3600.0, lc_n / maxf(veh_km, 0.1)])
	var ks := v_by.keys()
	ks.sort()
	for k in ks:
		var a: PackedFloat32Array = v_by[k]
		a.sort()
		var per := float(a.size()) / maxf(n / 5.0, 1.0)
		var len_km := maxf(float(km.get(k, 0.0)), 0.001)
		var mean := 0.0
		for q in a:
			mean += q
		mean /= maxf(a.size(), 1)
		print("    %-20s %5.2f km  %5.1f Kfz/km  %5.0f Kfz/h  Ø %3.0f  p10 %3.0f  p50 %3.0f  p90 %3.0f  max %3.0f km/h" % [k, len_km, per / len_km, per / len_km * mean, mean, _q(a, 0.1), _q(a, 0.5), _q(a, 0.9), _q(a, 0.999)])
	for k in v_kind:
		var a: PackedFloat32Array = v_kind[k]
		a.sort()
		print("    %-12s Anteil %4.1f %%  p10 %3.0f  p50 %3.0f  p90 %3.0f  p99 %3.0f km/h" % [KIND[k], 100.0 * a.size() / maxf(v_kind.values().reduce(func(s: int, q: PackedFloat32Array) -> int: return s + q.size(), 0), 1), _q(a, 0.1), _q(a, 0.5), _q(a, 0.9), _q(a, 0.99)])
	head.sort()
	var under := 0
	for h in head:
		if h < 0.9:
			under += 1
	print("    Zeitlücke p10 %.1f  p50 %.1f s, unter 0,9 s: %.0f %% · Lkw ganz links %.1f %% ihrer Zeit" % [_q(head, 0.1), _q(head, 0.5), 100.0 * under / maxf(head.size(), 1), 100.0 * lkw_left / maxf(lkw_s, 0.1)])
	print("    Vollbremsungen (über 4 m/s²) %s · im Stand (Fahrzeug-s) %s · Halt am Streifenende %d" % [str(hard_n), str(still), end_stop])
	for q in hard_at:
		print("      Bremsung ", q)
	for q in stops:
		print("      Halt ", q)
