extends RefCounted
## Zusätzliche Messgrößen des Verkehrsprüfstands: Verkehrsstärke je Straßenklasse (Kfz/h und Fahrstreifen), Standanteil,
## Rückstaulängen und Fahrzeuge, die im Blickfeld erscheinen oder verschwinden. Arbeitet nur mit Traffic.cars und (falls
## vorhanden) dem Verkehrsfluss, damit alter und neuer Stand mit derselben Elle gemessen werden.

const R := 320.0                 # ausgewerteter Umkreis (m)
const VIEW_R := 700.0

var secs := 0.0
var v_sum := {}                  # Klasse -> Summe Tempo * Zeit
var n_sum := {}
var still := {}
var lane_m := {}                 # Klasse -> Fahrstreifenlänge im Umkreis
var _lane_at := Vector2.INF
var seen := {}
var pop_in := 0
var pop_out := 0
var pop_near := 0
var queue_max := 0
var count_sum := 0.0
var count_all := 0.0
var samples := 0
var near_n := Vector4.ZERO       # Summe bis 200 m: Ist im Umkreis, Soll im Umkreis, Ist im Blickfeld, Soll im Blickfeld
var _soll := Vector2.ZERO
var red0 := -1                   # Rotlichtverstöße vor Messbeginn
var red_n := 0
var park_n := Vector3i.ZERO      # ausgeparkt, eingeparkt, unterwegs in eine Lücke


func _lanes(tr: Traffic, c: Vector2) -> void:
	if c.distance_to(_lane_at) < 60.0:
		return
	_lane_at = c
	lane_m.clear()
	for e in tr.edges:
		var p: Array = e["pts"][e["pts"].size() / 2]
		if Vector2(p[0], p[1]).distance_to(c) < R:
			lane_m[e["cls"]] = float(lane_m.get(e["cls"], 0.0)) + float(e["len"]) * maxf(float(e["lanes"]), 1.0 if int(e["oneway"]) != 0 else 2.0)


func sample(tr: Traffic, dt: float) -> void:
	var c3: Vector3 = tr.player.global_position
	var c := Vector2(c3.x, c3.z)
	_lanes(tr, c)
	secs += dt
	samples += 1
	var cam := tr.cam
	var cp := Vector2(cam.global_position.x, cam.global_position.z)
	var cf := Vector2(-cam.global_transform.basis.z.x, -cam.global_transform.basis.z.z).normalized()
	var now := {}
	var pk = tr.get("parking")                      # fehlt im alten Stand
	var parked: Dictionary = pk.parked if pk != null else {}
	if pk != null:
		park_n = Vector3i(pk.done_out, pk.done_in, pk.coming.size())
	var flow = tr.get("flow")                       # fehlt im alten Stand
	if flow != null:
		if red0 < 0:
			red0 = int(flow.st["red"])
		red_n = int(flow.st["red"]) - red0
		if samples % 20 == 1:
			_soll = _expected(tr, flow, c, cp, cf)
		near_n += Vector4(0.0, _soll.x, 0.0, _soll.y)
	for it in _list(tr):
		var p: Vector2 = it[1]
		now[it[0]] = p
		if p.distance_to(c) < 200.0:
			near_n.x += 1.0
		if _sees(p, cp, cf):
			near_n.z += 1.0
		if not seen.has(it[0]) and samples > 20 and not parked.has(it[0]):
			_pop(p, cp, cf, true, it)
		count_all += 1.0
		if p.distance_to(c) > R:
			continue
		count_sum += 1.0
		var k: String = it[3]
		v_sum[k] = float(v_sum.get(k, 0.0)) + float(it[2]) * dt
		n_sum[k] = float(n_sum.get(k, 0.0)) + dt
		if float(it[2]) < 0.3:
			still[k] = float(still.get(k, 0.0)) + dt
	for id in seen:
		if not now.has(id) and not parked.has(id):
			_pop(seen[id], cp, cf, false, [id])
	seen = now
	if samples % 10 == 0:
		_queues(tr)


static func _sees(p: Vector2, cp: Vector2, cf: Vector2) -> bool:
	return p.distance_to(cp) < 200.0 and (p - cp).normalized().dot(cf) > 0.77      # rund 80 Grad waagerecht


## Sollbestand bis 200 m aus Verkehrsstärke durch Reisegeschwindigkeit: im Umkreis des Spielers und im Blickfeld
func _expected(tr: Traffic, flow: TrafficFlow, c: Vector2, cp: Vector2, cf: Vector2) -> Vector2:
	var r := Vector2.ZERO
	for ei in tr.edges.size():
		var e: Dictionary = tr.edges[ei]
		var pts: Array = e["pts"]
		if Vector2(pts[0][0], pts[0][1]).distance_to(c) > 200.0 + float(e["len"]) and Vector2(pts[0][0], pts[0][1]).distance_to(cp) > 200.0 + float(e["len"]):
			continue
		var per_m := 0.0
		for de in [ei * 2, ei * 2 + 1]:
			if flow.net.de_ok[de] == 1:
				per_m += flow.expected(de) / maxf(float(e["len"]), 0.5)
		if per_m <= 0.0:
			continue
		for i in pts.size() - 1:
			var a := Vector2(pts[i][0], pts[i][1])
			var b := Vector2(pts[i + 1][0], pts[i + 1][1])
			var n := maxi(int(a.distance_to(b) / 5.0), 1)
			for k in n:
				var p := a.lerp(b, (float(k) + 0.5) / float(n))
				var m := per_m * a.distance_to(b) / float(n)
				if p.distance_to(c) < 200.0:
					r.x += m
				if _sees(p, cp, cf):
					r.y += m
	return r


func _pop(p: Vector2, cp: Vector2, cf: Vector2, came: bool, it: Array) -> void:
	var d := p.distance_to(cp)
	if d > VIEW_R or (p - cp).normalized().dot(cf) < 0.5:
		return
	if came:
		pop_in += 1
	else:
		pop_out += 1
	if d < 250.0:
		pop_near += 1
	if pop_in + pop_out <= 12:
		print("  IM BLICK %s nach %.1f s, %.0f m entfernt bei (%.0f, %.0f): %s" % ["erschienen" if came else "verschwunden", secs, d, p.x, p.y, str(it)])


## je Fahrzeug [Kennung, Ort, Tempo, Straßenklasse]
func _list(tr: Traffic) -> Array:
	if tr.has_method("all_vehicles"):
		return tr.call("all_vehicles")
	var res := []
	for c in tr.cars:
		var ac := c as AICar
		var p := ac.world_pos()
		res.append([ac.uid, Vector2(p.x, p.z), ac.speed, String(tr.edges[ac.cur_edge]["cls"])])
	return res


func _queues(tr: Traffic) -> void:
	if tr.has_method("longest_queue"):
		queue_max = maxi(queue_max, tr.call("longest_queue"))
		return
	for c in tr.cars:
		var ac := c as AICar
		var n := 1
		var b: Object = ac.blocker
		if ac.speed > 1.0:
			continue
		while b != null and is_instance_valid(b) and b is AICar and (b as AICar).speed < 1.0 and n < 80:
			n += 1
			b = (b as AICar).blocker
		queue_max = maxi(queue_max, n)


func report() -> void:
	print("  MESSUNG %.0f s: im Umkreis %d m Ø %.0f Fahrzeuge (alle %.0f), im Blick erschienen %d, verschwunden %d (davon näher als 250 m: %d), längster Rückstau %d" % [
		secs, int(R), count_sum / maxf(samples, 1), count_all / maxf(samples, 1), pop_in, pop_out, pop_near, queue_max])
	var sm := maxf(samples, 1)
	print("    bis 200 m: im Umkreis Ø %.1f (Soll %.1f), im Blickfeld Ø %.1f (Soll %.1f) · Uhrzeit %.1f" % [near_n.x / sm, near_n.y / sm, near_n.z / sm, near_n.w / sm, Timetable.hours])
	var fzmin := count_all / sm * secs / 60.0
	print("    Rotlicht %d in %.0f Fahrzeugminuten (%.1f je 1000)" % [red_n, fzmin, 1000.0 * red_n / maxf(fzmin, 1.0)])
	print("    ausgeparkt %d, eingeparkt %d, gerade beim Einparken %d" % [park_n.x, park_n.y, park_n.z])
	for k in lane_m:
		if lane_m[k] < 60.0 or not n_sum.has(k):
			continue
		print("    %-14s %5.0f Kfz/h je Fahrstreifen, Tempo %4.1f km/h, stehend %3.0f %% (%.2f km Fahrstreifen)" % [
			k, float(v_sum[k]) / secs / lane_m[k] * 3600.0, float(v_sum[k]) / float(n_sum[k]) * 3.6, 100.0 * float(still.get(k, 0.0)) / float(n_sum[k]), lane_m[k] / 1000.0])
