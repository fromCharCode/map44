extends RefCounted
## Prüfstand: Was begrenzt den Durchfluss an Ampeln? Misst an jeder Haltelinie die Zeitlücken beim Abfließen der Schlange, teilt
## die Grünzeit nach Nutzung auf (genutzt, Anfahren, verschenkt mit Grund, niemand da) und zählt Halte und Reisetempo.

const HEAD := 2.3                # so lange nach einer Durchfahrt gilt Grün noch als genutzt (s)
const START := 2.5               # Anfahren: bis hier fehlt die erste Durchfahrt noch ohne Tadel (s)
const NEAR := 40.0               # wer näher an der Linie steht oder rollt, hätte fahren wollen (m)

var flow: TrafficFlow
var lanes := PackedInt32Array()
var rec := {}                    # Bahn -> laufende Grünphase {t0, last, n, ts, mv, qs}
var sig := {}                    # Bahn -> letzter Signalzustand
var cat := {}                    # Nutzung -> Sekunden Grün, alle Zufahrten
var lane_cat := {}               # Bahn -> {Nutzung -> Sekunden}
var lane_n := {}                 # Bahn -> Durchfahrten
var lane_t := {}                 # Bahn -> [Sekunden beobachtet, davon Grün]
var h_sum := [_zeros(), _zeros()]     # [alle, nur geradeaus]: Summe der Zeitlücke je Platz in der Schlange
var h_cnt := [_zeros(), _zeros()]
var sat := [[], []]              # Zeitlücken 4. bis höchstens 10. Fahrzeug
var full := [0, 0]               # davon mit zehn Fahrzeugen
var lost := [[], []]             # Anfahrverlust je Schlange (s)
var cls := {}                    # Klasse -> [Zeit, rollend, stehend, Weg, Wunschweg, Halte]
var stop_why := {}               # Grund -> Halte
var mid_v := 0.0                 # freie Strecke: Summe Tempo, Anzahl
var mid_n := 0
var mid_want := 0.0
var _pl := PackedInt32Array()    # Bahn, Ort, Weg, Alter im Schritt davor
var _ps := PackedFloat32Array()
var _po := PackedFloat32Array()
var _pb := PackedFloat32Array()
var _roll := PackedByteArray()
var _scan := 0.0


static func _zeros() -> Array:
	var a := []
	a.resize(13)
	a.fill(0.0)
	return a


## Zufahrten mit Ampel im ausgewerteten Umkreis. Das Netz wächst beim Fahren, deshalb alle paar Sekunden neu.
func _find_lanes() -> void:
	lanes.clear()
	var net := flow.net
	var r := flow.radius - 150.0
	for l in net.len_.size():
		if net.l_de[l] < 0 or net.l_ph[l] < 0:
			continue
		var ei := net.l_de[l] >> 1
		if flow.e_act[ei] == 1 and Vector2(flow.e_mx[ei], flow.e_mz[ei]).distance_to(flow.center) < r:
			lanes.append(l)


func _head(i: int) -> int:
	var j := i
	for g in 40:
		var n := flow.lead[j]
		if flow.why[j] != 1 or n < 0 or flow.mode[n] == TrafficFlow.FREE or n == j:
			break
		j = n
	return j


## Alle Wartenden, sortiert nach dem Wagen am Kopf ihrer Schlange
func _queues() -> Dictionary:
	var r := {}
	for i in flow.hi:
		if flow.mode[i] == TrafficFlow.FREE or flow.v[i] > 1.5:
			continue
		var h := _head(i)
		if not r.has(h):
			r[h] = {}
		r[h][i] = true
	return r


func _move_of(i: int, l: int) -> int:
	var net := flow.net
	for q in range(maxi(flow.pi[i] - 2, 0), mini(flow.pi[i] + 3, flow.path[i].size())):
		var c := flow.path[i][q]
		if net.l_de[c] < 0 and net.c_from[c] == l:
			if net.l_k[c] == LaneNet.Move.LEFT or net.l_k[c] == LaneNet.Move.UTURN:
				return -1
			return 1 if net.l_k[c] == LaneNet.Move.RIGHT else 0
	return 0


func step(dt: float) -> void:
	var f := flow
	var net := f.net
	_scan -= dt
	if _scan <= 0.0:
		_scan = 4.0
		_find_lanes()
	while _pl.size() < f.hi:
		_pl.append(-1)
		_ps.append(0.0)
		_po.append(0.0)
		_pb.append(-1.0)
		_roll.append(0)
	# Fahrzeuge: Durchfahrten, Weg, Halte
	for i in f.hi:
		if f.mode[i] == TrafficFlow.FREE:
			_pl[i] = -1
			continue
		var l := f.lane[i]
		if _pl[i] >= 0 and _pb[i] == f.born[i]:
			var way := f.odo[i] - _po[i]
			var o := _pl[i]
			if net.l_ph[o] >= 0 and way > 0.0:
				var d := net.l_stop[o] - _ps[i]
				if d >= 0.0 and d < way:
					_cross(i, o, f.time - dt * (1.0 - d / way))
			_travel(i, l, way, dt)
		_pl[i] = l
		_ps[i] = f.s[i]
		_po[i] = f.odo[i]
		_pb[i] = f.born[i]
	# Zufahrten: Grünzeit aufteilen
	var qs := {}
	var have := false
	for l in lanes:
		var st := SignalCtl.state(net.l_ctl[l], net.l_ph[l], f.sig_t)
		var lt: Array = lane_t.get_or_add(l, [0.0, 0.0])
		lt[0] += dt
		if st == SignalCtl.GREEN and int(sig.get(l, SignalCtl.GREEN)) != SignalCtl.GREEN:
			if not have:
				qs = _queues()
				have = true
			_begin(l, qs)
		elif st == SignalCtl.RED and rec.has(l):
			_finish(l)
		sig[l] = st
		if st == SignalCtl.GREEN:
			lt[1] += dt
			if rec.has(l):
				var w := _use(l)
				cat[w] = float(cat.get(w, 0.0)) + dt
				var lc: Dictionary = lane_cat.get_or_add(l, {})
				lc[w] = float(lc.get(w, 0.0)) + dt


func _begin(l: int, qs: Dictionary) -> void:
	var f := flow
	var j := f.l_last[l]
	while j >= 0 and f.s[j] > f.net.l_stop[l]:
		j = f.behind[j]
	var set_ := {}
	if j >= 0 and f.net.l_stop[l] - f.s[j] < 15.0:
		set_ = qs.get(_head(j), {})
	rec[l] = {"t0": f.time, "last": -1.0, "n": 0, "ts": [], "mv": [], "qs": set_}


func _cross(i: int, l: int, t: float) -> void:
	lane_n[l] = int(lane_n.get(l, 0)) + 1
	if not rec.has(l):
		return
	var r: Dictionary = rec[l]
	r["last"] = t
	r["n"] = int(r["n"]) + 1
	var ts: Array = r["ts"]
	# nur die Schlange, die schon bei Grünbeginn stand, und nur bis zum ersten Fremden darin
	if ts.size() == int(r["n"]) - 1 and (r["qs"] as Dictionary).has(i):
		ts.append(t)
		(r["mv"] as Array).append(_move_of(i, l))


func _finish(l: int) -> void:
	var r: Dictionary = rec[l]
	rec.erase(l)
	var ts: Array = r["ts"]
	var mv: Array = r["mv"]
	var straight := ts.size()
	for k in mv.size():
		if int(mv[k]) != 0:
			straight = k
			break
	for kind in 2:
		var n: int = ts.size() if kind == 0 else straight
		var last: float = r["t0"]
		for k in mini(n, 12):
			h_sum[kind][k + 1] += float(ts[k]) - last
			h_cnt[kind][k + 1] += 1.0
			last = ts[k]
		if n >= 6:
			var m := mini(n, 10)
			var h := (float(ts[m - 1]) - float(ts[3])) / float(m - 4)
			(sat[kind] as Array).append(h)
			(lost[kind] as Array).append(float(ts[3]) - float(r["t0"]) - 4.0 * h)
			if n >= 10:
				full[kind] += 1


## Wofür wird das Grün gerade gebraucht?
func _use(l: int) -> String:
	var f := flow
	var net := f.net
	var r: Dictionary = rec[l]
	var last: float = r["last"]
	if last >= 0.0 and f.time - last < HEAD:
		return "genutzt"
	var j := f.l_last[l]
	while j >= 0 and f.s[j] > net.l_stop[l]:
		j = f.behind[j]
	if j < 0 or net.l_stop[l] - f.s[j] > NEAR:
		return "niemand da"
	if int(r["n"]) == 0 and f.time - float(r["t0"]) < START:
		return "Anfahren"
	var why := f.why[j]
	if f.v[j] > 3.0 and why < 3:
		return "Lücke, nächster rollt heran"
	if why == 1:
		var h := _head(j)
		if h == j:
			return "Hindernis auf der Fahrbahn"
		return "hinter Wagen in der Kreuzung: " + _reason(h, l)
	return _reason(j, l)


func _reason(i: int, l: int) -> String:
	var f := flow
	match f.why[i]:
		0:
			return "fährt an" if f.v[i] < 3.0 else "rollt"
		2:
			return "wartet noch auf die Ampel"
		3:
			var tx := "Vorrang"
			var d = f.dbg.get(i)
			if d is Array and (d as Array).size() >= 4 and f.time - float(d[3]) < 0.6:
				tx = String(d[2]).rstrip("0123456789 -.")
			return "%s, %s" % [["Linksabbieger", "geradeaus", "Rechtsabbieger"][_move_of(i, l) + 1], tx]
		4:
			return "Rückstau hinter der Kreuzung"
		5:
			return "falscher Streifen"
	return "hinter Vordermann"


func _travel(i: int, l: int, way: float, dt: float) -> void:
	var f := flow
	var net := f.net
	var de := net.l_de[l] if net.l_de[l] >= 0 else net.l_de[net.c_to[l]]
	var c := String(net.edges[de >> 1]["cls"])
	var a: Array = cls.get_or_add(c, [0.0, 0.0, 0.0, 0.0, 0.0, 0])
	var vi := f.v[i]
	var want := minf(net.l_v[l] * f.fac[i], f.vmax[i])
	a[0] += dt
	if vi > 1.0:
		a[1] += dt
	if vi < 0.3:
		a[2] += dt
	a[3] += maxf(way, 0.0)
	a[4] += want * dt
	if vi > 2.0:
		_roll[i] = 1
	elif vi < 0.3 and _roll[i] == 1:
		_roll[i] = 0
		a[5] += 1
		var w := f.why[_head(i)]
		var tx: String = ["frei", "Vordermann", "Ampel", "Vorfahrt", "Rückstau", "Bahnende"][clampi(w, 0, 5)]
		stop_why[tx] = int(stop_why.get(tx, 0)) + 1
	if net.l_de[l] >= 0 and net.len_[l] > 110.0 and f.s[i] > 30.0 and net.len_[l] - f.s[i] > 50.0 and c in ["primary", "secondary"]:
		mid_v += vi
		mid_n += 1
		mid_want += want


static func _mean(a: Array) -> float:
	var t := 0.0
	for x in a:
		t += float(x)
	return t / maxf(float(a.size()), 1.0)


func report() -> void:
	print("ABFLUSS an %d Zufahrtsstreifen" % lanes.size())
	for kind in 2:
		var tx := ""
		for k in range(1, 13):
			if h_cnt[kind][k] >= 3:
				tx += " %d.:%.2f(%d)" % [k, h_sum[kind][k] / float(h_cnt[kind][k]), h_cnt[kind][k]]
		print("  Zeitlücke 4. bis 10. Fahrzeug, %s: %.2f s aus %d Schlangen ab 6 Fz (%d mit 10), Anfahrverlust %.1f s" % [["alle", "nur geradeaus"][kind],
			_mean(sat[kind]), (sat[kind] as Array).size(), full[kind], _mean(lost[kind])])
		print("    je Platz in s (Anzahl):", tx)
	var all := 0.0
	var idle := 0.0
	for w in cat:
		all += float(cat[w])
	idle = float(cat.get("niemand da", 0.0))
	print("  GRÜN %.0f s, davon mit Bedarf %.0f s" % [all, all - idle])
	var ks := cat.keys()
	ks.sort_custom(func(p, q): return cat[p] > cat[q])
	for w in ks:
		if float(cat[w]) > all * 0.004:
			print("    %5.1f %% %s" % [100.0 * float(cat[w]) / maxf(all, 0.1), w])
	print("  REISE Klasse: Reisetempo, rollend, Wunsch in km/h, stehend, Halte je km")
	for c in cls:
		var a: Array = cls[c]
		if float(a[3]) < 2000.0:
			continue
		print("    %-14s %5.1f %5.1f %5.1f  %3.0f %%  %.1f  (%.1f km)" % [c, float(a[3]) / float(a[0]) * 3.6, float(a[3]) / maxf(float(a[1]), 0.1) * 3.6,
			float(a[4]) / float(a[0]) * 3.6, 100.0 * float(a[2]) / float(a[0]), float(a[5]) / float(a[3]) * 1000.0, float(a[3]) / 1000.0])
	print("  Halte nach Grund ", stop_why)
	print("  Freie Strecke primary/secondary (über 30 m nach, über 50 m vor der Kreuzung): %.1f km/h, Wunsch %.1f km/h, %d Werte" % [
		mid_v / maxf(mid_n, 1.0) * 3.6, mid_want / maxf(mid_n, 1.0) * 3.6, mid_n])
	# Zufahrten, an denen am meisten fehlt
	var rows := []
	for l in lane_t:
		var lt: Array = lane_t[l]
		if float(lt[0]) < 50.0:
			continue
		var de := flow.net.l_de[l]
		var want := flow.rate(de) * 3600.0 / float(flow.net.de_n[de])
		var have := float(lane_n.get(l, 0)) / float(lt[0]) * 3600.0
		rows.append([want - have, l, want, have, float(lt[1]) / float(lt[0])])
	rows.sort_custom(func(p, q): return p[0] > q[0])
	var s_want := 0.0
	var s_have := 0.0
	for q in rows:
		s_want += float(q[2])
		s_have += float(q[3])
	print("  HALTELINIEN zusammen %.0f von %.0f Kfz/h (%.0f %%)" % [s_have, s_want, 100.0 * s_have / maxf(s_want, 1.0)])
	for q in rows.slice(0, 12):
		var l: int = q[1]
		var e: Dictionary = flow.net.edges[flow.net.l_de[l] >> 1]
		var p := flow.net.at(l, flow.net.l_stop[l])
		var lc: Dictionary = lane_cat.get(l, {})
		var lk := lc.keys()
		lk.sort_custom(func(x, y): return lc[x] > lc[y])
		var g := 0.0
		for w in lk:
			g += float(lc[w])
		var tx := ""
		for w in lk.slice(0, 4):
			tx += " | %.0f %% %s" % [100.0 * float(lc[w]) / maxf(g, 0.1), w]
		print("    %s (%.0f, %.0f) Bahn %d %.0f m: %.0f von %.0f Kfz/h, Grün %.0f %%%s" % [String(e.get("name", e["cls"])), p.x, p.z, l, flow.net.len_[l], q[3], q[2], 100.0 * float(q[4]), tx])
