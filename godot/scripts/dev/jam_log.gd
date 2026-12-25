extends RefCounted
## Wer steht am Anfang jeder Schlange, und worauf wartet er?
## Von jedem Stehenden aus wird die Kette der Wartenden bis zum ersten verfolgt. Gezählt werden Fahrzeugsekunden: Ein Hindernis,
## hinter dem zehn Wagen stehen, wiegt zehnmal so viel wie eines, das nur einen aufhält. Drehen sich die Wartenden im Kreis,
## ist das eine Verklemmung, dann zählt die Folge der Gründe im Ring.

const NAMES := {0: "fährt gerade an", 1: "Wagen", 2: "Ampel", 3: "Vorfahrt", 4: "Kreuzung freihalten", 5: "Bahnende"}
const HARD := ["Vorrang", "steht im Weg", "Heck im Weg"]

var flow: TrafficFlow
var center := Vector2.ZERO
var radius := 320.0
var car_of := Callable()                     # Platz -> AICar oder null, im Spiel gesetzt
var why_sec := {}                            # Grund -> Fahrzeugsekunden
var place := {}                              # Grund am Ort -> [Fahrzeugsekunden, längste Wartezeit, Zeitpunkt des ersten Auftretens]
var rows: Array = []                         # Verlauf: [t, Wagen, Tempo, stehend, > 60 s, > 90 s, häufigster Grund]
var worst := 0.0                             # längste Wartezeit eines Wagens im Umkreis (s)
var worst_at := ""
var bins: Array = []                         # je 10 s: [Wagen, Summe der Tempi, Stehende, Stichproben]
var _win := {}
var _row_t := 0.0
var t := 0.0


func sample(dt: float) -> void:
	t += dt
	var n := 0
	var sv := 0.0
	var still := 0
	var w60 := 0
	var w90 := 0
	for i in flow.hi:
		if flow.mode[i] == TrafficFlow.FREE:
			continue
		var p := flow.net.at(flow.lane[i], flow.s[i])
		if Vector2(p.x, p.z).distance_to(center) > radius:
			continue
		n += 1
		sv += flow.v[i]
		if flow.v[i] > 0.5:
			continue
		still += 1
		# Nur die Zeit seit Messbeginn: Beim Laden warten Wagen an der Kachelgrenze, bis die Straße dahinter da ist
		var since := minf(flow.wait[i], t)
		if since > worst:
			worst = since
			worst_at = "(%.0f, %.0f) bei t=%.0f" % [p.x, p.z, t]
		if since > 60.0: w60 += 1
		if since > 90.0: w90 += 1
		if flow.wait[i] < 4.0:
			continue
		var r := head(i)
		why_sec[r[0]] = float(why_sec.get(r[0], 0.0)) + dt
		_win[r[0]] = float(_win.get(r[0], 0.0)) + dt
		var h: int = r[1]
		var q := flow.net.at(flow.lane[h], flow.s[h])
		var key := "%s bei (%.0f,%.0f)" % [r[0], snappedf(q.x, 6.0), snappedf(q.z, 6.0)]
		var e: Array = place.get(key, [0.0, 0.0, t, ""])
		e[0] += dt
		if flow.wait[h] > e[1]:
			e[1] = flow.wait[h]
			e[3] = describe(h)
		place[key] = e
	var b := int(t / 10.0)
	while bins.size() <= b:
		bins.append([0.0, 0.0, 0.0, 0.0])
	for q: Array in [[0, n], [1, sv], [2, still], [3, 1]]:
		bins[b][q[0]] += float(q[1])
	_row_t += dt
	if _row_t >= 20.0:
		_row_t = 0.0
		var best := ""
		for k in _win:
			if best == "" or _win[k] > _win[best]:
				best = k
		rows.append([t, n, sv / maxf(n, 1.0) * 3.6, still, w60, w90, best])
		_win.clear()


## Erster der Schlange, in der i steht: [Grund, Fahrzeug]
func head(i: int) -> Array:
	var chain := PackedInt32Array([i])
	var j := i
	for q in 60:
		var near := _near(j)
		if near != "":
			return [near, j]
		var y := flow.why[j]
		var nx := -1
		if y == 1:
			nx = flow.lead[j]
			if nx < 0:
				return ["Körper auf der Bahn" if nx == -2 else "Wagen (Einfädeln)", j]
		elif y == 3 or y == 4:
			nx = flow.w_on[j]
			if nx < 0 or flow.mode[nx] == TrafficFlow.FREE:
				return [NAMES[y], j]
			if flow.v[nx] > 0.5:
				return [NAMES[y] + ", der andere fährt", j]
		else:
			return [NAMES[y], j]
		if flow.mode[nx] == TrafficFlow.FREE:
			return [NAMES[y], j]
		if flow.v[nx] > 0.5:
			return ["Vordermann fährt", j]
		var at := chain.find(nx)
		if at >= 0:
			var s := {}
			for k in range(at, chain.size()):
				var c := chain[k]
				var w: String = NAMES[flow.why[c]] + (" (%s)" % HARD[flow.w_hard[c]] if flow.why[c] == 3 else "")
				s[w] = int(s.get(w, 0)) + 1
			var parts := PackedStringArray()
			for w in s:
				parts.append(w)
			parts.sort()
			return ["Ring: " + " + ".join(parts), nx]
		chain.append(nx)
		j = nx
	return ["lange Kette", j]


## Hält den Wagen etwas im Nahbereich an, das der Verkehrsfluss nicht kennt? Dann steht hier, was es ist.
func _near(i: int) -> String:
	if not car_of.is_valid():
		return ""
	var c = car_of.call(i)
	if c == null or int(c.near_why) == 0:
		return ""
	match int(c.near_why):
		1: return "Bus an der Haltestelle" if c.is_bus else "Einsatz- oder Parkhalt"
		3: return "Fußgänger"
		4: return "Heck eines Stehenden"
		5: return "macht Platz"
	var b = c.blocker
	if b == null or not is_instance_valid(b):
		return "Körper im Weg"
	if b is AICar:
		return "Unfallwagen im Weg" if b.wrecked else ("Einsatzwagen im Weg" if b is ServiceCar else "Wagen im Weg")
	return "Straßenbahn im Weg" if not (b is PlayerCar) else "Spieler im Weg"


func describe(i: int) -> String:
	var l := flow.lane[i]
	var net := flow.net
	var s := "Fz %d Bahn %d (%s) s %.1f von %.1f" % [i, l, "Kreuzung" if net.l_de[l] < 0 else String(net.edges[net.l_de[l] >> 1].get("name", "")), flow.s[i], net.len_[l]]
	if flow.why[i] == 3 or flow.why[i] == 4:
		var o := flow.w_on[i]
		if o >= 0 and flow.mode[o] != TrafficFlow.FREE:
			var p := net.at(flow.lane[o], flow.s[o])
			s += ", wartet auf Fz %d bei (%.0f,%.0f), Grund %d, wartet %.0f s" % [o, p.x, p.z, flow.why[o], flow.wait[o]]
	return s


## Abnahme: kein wachsender Stau, niemand länger als 90 s blockiert, im Mittel mindestens 12 km/h. Die ersten 20 s zählen nicht mit,
## da stehen die frisch eingesetzten Wagen noch verteilt. Der Stau wächst, wenn in der zweiten Hälfte deutlich mehr stehen als in
## der ersten (je Hälfte rund ein Ampelumlauf, kürzere Abschnitte schwanken mit Rot und Grün). "knapp" heißt: bestanden, aber mit weniger als einem Fünftel Abstand zur Grenze.
## cross = Überschneidungen quer zueinander, bei denen mindestens einer fuhr: Im Bild fahren dann zwei Wagen durcheinander hindurch
func verdict(full: float, cross := 0) -> String:
	var sum := [0.0, 0.0, 0.0, 0.0]
	var part := [[0.0, 0.0], [0.0, 0.0]]
	for k in bins.size():
		var e: Array = bins[k]
		if k < 2 or e[3] <= 0.0:
			continue
		for q in 4:
			sum[q] += e[q]
		var d := 0 if k * 10.0 < 20.0 + (t - 20.0) * 0.5 else 1
		part[d][0] += e[2]
		part[d][1] += e[3]
	var kmh: float = sum[1] / maxf(sum[0], 1.0) * 3.6
	var mid: float = part[0][0] / maxf(part[0][1], 1.0)
	var end: float = part[1][0] / maxf(part[1][1], 1.0)
	var grow := end - mid
	var res := "bestanden"
	if kmh < 12.0 or worst > 90.0 or grow > maxf(5.0, mid * 0.3) or cross > 0:
		res = "durchgefallen"
	elif kmh < 14.4 or worst > 72.0 or grow > maxf(4.0, mid * 0.24):
		res = "knapp"
	if t < full * 0.8:
		res = "unvollständig"
	return "ABNAHME Stau: %s | Ø %.1f km/h, längste Wartezeit %.0f s %s, stehend erste Hälfte %.1f, zweite %.1f, querende Überschneidungen %d, Ø %.0f Fahrzeuge, %.0f von %.0f s" % [
		res, kmh, worst, worst_at, mid, end, cross, sum[0] / maxf(sum[3], 1.0), t, full]


func report() -> void:
	print("STAUURSACHEN, Umkreis %.0f m, %.0f s" % [radius, t])
	for r in rows:
		print("  t=%3.0f %3d Fz, %4.1f km/h, stehend %3d, über 60 s %3d, über 90 s %3d, meist: %s" % r)
	var k := why_sec.keys()
	k.sort_custom(func(a, b): return why_sec[a] > why_sec[b])
	var sum := 0.0
	for w in k:
		sum += why_sec[w]
	for w in k.slice(0, 14):
		print("  %5.1f %%  %6.0f Fz·s  %s" % [100.0 * why_sec[w] / maxf(sum, 0.001), why_sec[w], w])
	var pk := place.keys()
	pk.sort_custom(func(a, b): return place[a][0] > place[b][0])
	for w in pk.slice(0, 14):
		var e: Array = place[w]
		print("    %6.0f Fz·s, längste Wartezeit %3.0f s, ab t=%.0f  %s\n           %s" % [e[0], e[1], e[2], w, e[3]])
