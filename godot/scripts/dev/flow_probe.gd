class_name FlowProbe
extends RefCounted
## Messwerte des Verkehrsflusses: Überschneidungen, Rotlicht, Patts, Standzeiten, Durchfluss je Straßenklasse, Rückstau.

var flow: TrafficFlow
var hits := {}                 # Paar -> Dauer
var hit_new := 0
var hit_max := 0.0
var v_sum := {}
var v_n := {}
var still := {}
var why_n := PackedInt32Array([0, 0, 0, 0, 0, 0])
var n := 0
var cars := 0
var queue_max := 0
var acc_hard := 0
var long_wait := {}
var where := []
var hist := {}                 # Fahrzeug -> letzte Zustände (für die Spur zu einer Berührung)
var traces := 0
var ring_seen := 0
var ring_at: Array = []
var trace_max := 5


var loss := {}                 # Kante am Kopf der Schlange -> verlorene Zeit nach Ursache
var lost_all := 0.0


func _losses() -> void:
	var ks := loss.keys()
	ks.sort_custom(func(a, b): return loss[a]["n"] > loss[b]["n"])
	var sum := {}
	for k in ks:
		for w in loss[k]:
			sum[w] = float(sum.get(w, 0.0)) + loss[k][w]
	var t := ""
	for w in sum:
		t += " %s:%.0f%%" % [str(w), 100.0 * sum[w] / maxf(lost_all, 1.0)]
	print("Verlorene Zeit nach Ursache (0 frei, 2 Ampel, 3 Vorfahrt, 4 Rückstau, 5 Ende, 1x = dahinter)", t)
	for k in ks.slice(0, 14):
		var e: Dictionary = flow.net.edges[k >> 1]
		var p := flow.net.at(flow.net.de_lane[k], flow.net.len_[flow.net.de_lane[k]])
		var tx := ""
		for w in loss[k]:
			if str(w) != "n" and loss[k][w] > loss[k]["n"] * 0.06:
				tx += " %s:%.0f%%" % [str(w), 100.0 * loss[k][w] / loss[k]["n"]]
		print("  Verlust %4.1f%% Kante %d %s %s Ende (%.0f,%.0f) Streifen %d Länge %.0f Ampel %d Durchfahrten %d:%s" % [100.0 * loss[k]["n"] / maxf(lost_all, 1.0), k, e["cls"], e.get("name", ""), p.x, p.z, flow.net.de_n[k], e["len"], flow.net.l_ph[flow.net.de_lane[k]], int(flow.passes.get(k, 0)), tx])


func sample(dt: float) -> void:
	n += 1
	var f := flow
	var grid := {}
	var P := {}
	for i in f.hi:
		var m := f.mode[i]
		if m == TrafficFlow.FREE:
			continue
		cars += 1
		var l := f.lane[i]
		var hs: Array = hist.get(i, [])
		hs.append("%d:%.1f v%.1f a%.1f g%d%s" % [l, f.s[i], f.v[i], f.cmd[i], f.why[i], (" l%.1f" % f.lat[i]) if f.lat[i] != 0.0 else ""])
		if hs.size() > 70:
			hs.pop_front()
		hist[i] = hs
		var de := f.net.l_de[l] if f.net.l_de[l] >= 0 else f.net.l_de[f.net.c_to[l]]
		var c := String(f.net.edges[de >> 1]["cls"])
		v_sum[c] = float(v_sum.get(c, 0.0)) + f.v[i]
		v_n[c] = int(v_n.get(c, 0)) + 1
		var lost := maxf(1.0 - f.v[i] / maxf(f.net.l_v[l] * f.fac[i], 1.0), 0.0) * dt
		var why := f.why[i]
		if why == 1:
			# Ursache am Kopf der Schlange
			var j := i
			var g := 0
			while j >= 0 and g < 60 and f.why[j] == 1 and f.lead[j] >= 0:
				j = f.lead[j]
				g += 1
			why = 10 + f.why[j]
			de = f.net.l_de[f.lane[j]] if f.net.l_de[f.lane[j]] >= 0 else f.net.l_de[f.net.c_to[f.lane[j]]]
		var lo: Dictionary = loss.get(de, {})
		lo[why] = float(lo.get(why, 0.0)) + lost
		lo["n"] = float(lo.get("n", 0.0)) + lost
		loss[de] = lo
		lost_all += lost
		if f.v[i] < 0.3:
			still[c] = int(still.get(c, 0)) + 1
			why_n[f.why[i]] += 1
			if f.wait[i] > 45.0 and not long_wait.has(i):
				long_wait[i] = f.why[i]
				if where.size() < 30:
					var p := f.net.at(l, f.s[i])
					where.append("%d@(%.0f,%.0f) Grund %d %s ph %d w %.0f Bahn %d s %.1f/%.1f k %d" % [i, p.x, p.z, f.why[i], c, f.net.l_ph[l], f.wait[i], l, f.s[i], f.net.len_[l], f.net.l_k[l]] + (" %s" % str(f.dbg[i]) if f.dbg.has(i) and f.time - float(f.dbg[i][3]) < 0.5 else ""))
		if f.cmd[i] < -5.0 and f.v[i] > 2.0:
			acc_hard += 1
		var ax := f.axles(i)
		var a: Vector3 = ax[0]
		var b: Vector3 = ax[1]
		var mid := (a + b) * 0.5
		var d := Vector2(a.x - b.x, a.z - b.z)
		d = d.normalized() if d.length() > 0.01 else Vector2(1, 0)
		P[i] = [Vector2(mid.x, mid.z), d, f.ln[i] * 0.5 - 0.05, f.wd[i] * 0.5 - 0.05, mid.y]
		var k := Vector2i(floori(mid.x / 12.0), floori(mid.z / 12.0))
		if not grid.has(k):
			grid[k] = []
		grid[k].append(i)
	while ring_seen < f.ring_log.size():
		var rg: Array = f.ring_log[ring_seen]
		ring_seen += 1
		var q0: PackedInt32Array = rg[1]
		if f.mode[q0[0]] == TrafficFlow.FREE:
			continue
		var pp := f.net.at(f.lane[q0[0]], f.s[q0[0]])
		var known := false
		for r in ring_at:
			if (r as Vector2).distance_to(Vector2(pp.x, pp.z)) < 60.0:
				known = true
		if known:
			continue
		ring_at.append(Vector2(pp.x, pp.z))
		print("RING t=%.0f bei (%.0f,%.0f) %s" % [rg[0], pp.x, pp.z, str(q0)])
		for i in q0:
			if f.mode[i] == TrafficFlow.FREE:
				continue
			var ls := []
			for t in f.path[i].slice(maxi(f.pi[i] - 3, 0), f.pi[i] + 6):
				ls.append("%s%d(%s%.1f)" % [">" if t == f.lane[i] else "", t, "" if f.net.l_de[t] >= 0 else "v", f.net.len_[t]])
			print("  F%d Phase %s Bogen %d s %.1f L %.1f Grund %d vorn %d pat %.0f wartet %s Weg %s" % [i, str(f.net.l_ph[f.sig_l[i]]) if f.sig_l[i] >= 0 else "-", f.g_turn[i], f.s[i], f.ln[i], f.why[i], f.lead[i], f.pat[i], str(f.dbg.get(i, "")), " ".join(ls)])
			var hh: Array = hist.get(i, [])
			var hp := []
			for z in range(hh.size() - 1, -1, -4):
				hp.append(hh[z])
			hp.reverse()
			print("     ", " | ".join(hp))
	var seen := {}
	for k in grid:
		for dx in [0, 1]:
			for dz in ([0, 1] if dx == 0 else [-1, 0, 1]):
				var o = grid.get(k + Vector2i(dx, dz))
				if o == null:
					continue
				for i in grid[k]:
					for j in o:
						if (dx == 0 and dz == 0 and j <= i) or i == j:
							continue
						if _hit(P[i], P[j]):
							var key := mini(i, j) * 100000 + maxi(i, j)
							seen[key] = true
							if not hits.has(key):
								hit_new += 1
								if where.size() < 14:
									where.append("Berührung %d/%d (%.0f,%.0f) Bahnen %d/%d k %d/%d v %.1f/%.1f lat %.1f/%.1f" % [i, j, P[i][0].x, P[i][0].y, f.lane[i], f.lane[j], f.net.l_de[f.lane[i]], f.net.l_de[f.lane[j]], f.v[i], f.v[j], f.lat[i], f.lat[j]] + " Regel %s s %.1f/%.1f len %.1f/%.1f pi %d/%d von %d/%d" % [_rel(f.lane[i], f.lane[j]), f.s[i], f.s[j], f.net.len_[f.lane[i]], f.net.len_[f.lane[j]], f.pi[i], f.pi[j], f.path[i].size(), f.path[j].size()])
								if f.lane[i] == f.lane[j]:
									where.append("   gleiche Bahn: vor %d %d, vor %d %d, Kette %s, lc_t %.1f/%.1f mode %d/%d" % [i, f.ahead[i], j, f.ahead[j], str(_chain(f.lane[i])), f.lc_t[i], f.lc_t[j], f.mode[i], f.mode[j]])
								if traces < trace_max:
									traces += 1
									where.append("   Spur %d: %s" % [i, " | ".join(hist[i].slice(-14))])
									where.append("   Spur %d: %s" % [j, " | ".join(hist[j].slice(-14))])
							hits[key] = float(hits.get(key, 0.0)) + dt
							hit_max = maxf(hit_max, hits[key])
	for key in hits.keys():
		if not seen.has(key):
			hits.erase(key)
	# Rückstau: Kette stehender Fahrzeuge
	var q := {}
	for i in f.hi:
		if f.mode[i] != TrafficFlow.FREE and f.v[i] < 1.0 and f.why[i] == 1:
			var j := f.lead[i]
			var g := 0
			while j >= 0 and g < 60 and f.why[j] == 1 and f.v[j] < 1.0:
				j = f.lead[j]
				g += 1
			queue_max = maxi(queue_max, g + 2)


func _rel(a: int, b: int) -> String:
	var nt := flow.net
	var ex := ""
	for q in [a, b]:
		if nt.l_de[q] < 0:
			ex += " [%d: %d(k%d)->%d(k%d) %s]" % [q, nt.l_de[nt.c_from[q]], nt.l_k[nt.c_from[q]], nt.l_de[nt.c_to[q]], nt.l_k[nt.c_to[q]], ["g", "L", "R", "U"][nt.l_k[q]]]
	var md := 99.0
	for z in 12:
		var p := nt.at(a, nt.len_[a] * z / 11.0)
		var q := nt.project(b, p.x, p.z)
		if q.x > 0.1 and q.x < nt.len_[b] - 0.1:
			md = minf(md, absf(q.y))
	return _rel0(a, b) + " Abst %.1f" % md + ex


func _rel0(a: int, b: int) -> String:
	if a >= flow.net.c_rel.size() or b >= flow.net.c_rel.size():
		return "?"
	var k := flow.net.c_rel[a].find(b)
	return "-" if k < 0 else "%d a%.1f b%.1f" % [flow.net.c_rel_k[a][k], flow.net.c_rel_a[a][k], flow.net.c_rel_b[a][k]]


static func _hit(p: Array, q: Array) -> bool:
	if absf(float(p[4]) - float(q[4])) > 2.5:
		return false
	var d: Vector2 = q[0] - p[0]
	var u: Vector2 = p[1]
	var w: Vector2 = q[1]
	var un := Vector2(-u.y, u.x)
	var wn := Vector2(-w.y, w.x)
	for ax in [u, un, w, wn]:
		var r: float = absf(u.dot(ax)) * p[2] + absf(un.dot(ax)) * p[3] + absf(w.dot(ax)) * q[2] + absf(wn.dot(ax)) * q[3]
		if absf(d.dot(ax)) > r:
			return false
	return true


func report(secs: float) -> void:
	var f := flow
	print("Fahrzeuge im Mittel %.0f, Berührungen %d (je 1000 Fz-min %.2f), längste %.1f s" % [float(cars) / maxf(n, 1), hit_new, hit_new / maxf(float(cars) / maxf(n, 1) * secs / 60.0 / 1000.0, 0.001), hit_max])
	print("Zählwerk ", f.st, " Vollbremsungen %d, längster Rückstau %d Fz, Wartezeit>60s %d" % [acc_hard, queue_max, long_wait.size()])
	print("Standgründe (frei, Vordermann, Ampel, Vorfahrt, Rückstau, Ende) ", why_n)
	var flow_have := {}
	var flow_want := {}
	for ei in f.act:
		var dx := f.e_mx[ei] - f.center.x
		var dz := f.e_mz[ei] - f.center.y
		if dx * dx + dz * dz > (f.radius - 150.0) * (f.radius - 150.0):
			continue
		var c := String(f.net.edges[ei]["cls"])
		var L := float(f.net.edges[ei]["len"])
		for de in [ei * 2, ei * 2 + 1]:
			if f.net.de_ok[de] == 1 and f.net.de_lane[de] >= 0:
				var a: Array = flow_have.get(c, [0.0, 0.0, 0.0])
				var nl := float(f.net.de_n[de])
				a[0] += float(f.passes.get(de, 0)) / secs * 3600.0 * L
				a[1] += f.rate(de) * 3600.0 * L
				a[2] += L * nl
				flow_have[c] = a
	for c in flow_have:
		var a: Array = flow_have[c]
		print("  %-15s %5.0f Kfz/h je Streifen (Soll %5.0f), Tempo %4.1f km/h, stehend %2.0f %%, Streifen-km %.1f, Fz %d Soll %.0f" % [c, a[0] / a[2], a[1] / a[2], float(v_sum.get(c, 0.0)) / maxf(float(v_n.get(c, 0)), 1.0) * 3.6, 100.0 * float(still.get(c, 0)) / maxf(float(v_n.get(c, 0)), 1.0), a[2] / 1000.0, f.cls_have[f.classes.find(c)], f.cls_len_need[f.classes.find(c)]])
	_losses()
	for w in where:
		print("  ", w)


func dump(file: String, c: Vector2) -> void:
	var o := {"lanes": [], "cars": []}
	for l in f_net().len_.size():
		var p := f_net().pts[l]
		if absf(p[0].x - c.x) < 260.0 and absf(p[0].z - c.y) < 260.0:
			var q := []
			for v in p:
				q.append([snappedf(v.x, 0.01), snappedf(v.z, 0.01)])
			o["lanes"].append([f_net().l_de[l], f_net().l_k[l], f_net().l_ph[l], q, l, f_net().c_hold[l]])
	for i in flow.hi:
		if flow.mode[i] != TrafficFlow.FREE:
			var ax := flow.axles(i)
			o["cars"].append([i, ax[0].x, ax[0].z, ax[1].x, ax[1].z, flow.ln[i], flow.why[i], flow.v[i], flow.wait[i]])
	var fa := FileAccess.open(file, FileAccess.WRITE)
	fa.store_string(JSON.stringify(o))


func f_net() -> LaneNet:
	return flow.net


func watch(c: Vector2, r: float) -> void:
	var f := flow
	for i in f.hi:
		if f.mode[i] == TrafficFlow.FREE:
			continue
		var l := f.lane[i]
		var p := f.net.at(l, f.s[i])
		if Vector2(p.x, p.z).distance_to(c) > r:
			continue
		var pa := f.path[i].slice(f.pi[i], f.pi[i] + 5)
		var ls := []
		for t in pa:
			ls.append("%d(%s%.1f)" % [t, "" if f.net.l_de[t] >= 0 else "v", f.net.len_[t]])
		print("  F%d (%.1f,%.1f) v %.1f cmd %.1f Grund %d vorn %d w %.0f s %.1f Weg %s wartet %s" % [i, p.x, p.z, f.v[i], f.cmd[i], f.why[i], f.lead[i], f.wait[i], f.s[i], " ".join(ls), str(f.dbg.get(i, ""))])


func _chain(l: int) -> Array:
	var r := []
	var j := flow.l_first[l]
	while j >= 0 and r.size() < 12:
		r.append("%d:%.1f/%.1f" % [j, flow.s[j], flow.ln[j]])
		j = flow.ahead[j]
	return r
