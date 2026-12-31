class_name MotorwayFlow
extends RefCounted
## Fahren auf der Autobahn, Ergänzung zu TrafficFlow: Wunschtempo mit und ohne Limit, Rechtsfahrgebot, Überholen nur links,
## Einfädeln und Ausfädeln, Platz machen, Rettungsgasse. Die Abstandsregelung selbst bleibt die von TrafficFlow.
## Fahrstreifen zählen von rechts (0). Alle Tempi in m/s.

const KMH := 1.0 / 3.6
## Anteil der Kfz über 3,5 t am Tagesverkehr (Vorgabe 10 bis 15 %) und davon Last- und Sattelzüge (Annahme)
const HEAVY := {"motorway": 0.15, "motorway_link": 0.09}
const TRAINS := 0.72
## Stundenanteile in Prozent, Montag bis Freitag. Mittel 2019 von 44 Dresdner Pegelzählstellen (Landeshauptstadt Dresden,
## Verkehrsplanerische Untersuchung, Anlage 10). Kfz über 3,5 t fahren vormittags und nachts, zur Feierabendspitze ist ihr Anteil
## nur halb so groß. Auf der Autobahn läuft nachts mehr Güterverkehr als in der Stadt, deshalb der höhere Boden NIGHT_TRUCK.
const DAY_CAR := [0.33, 0.22, 0.19, 0.27, 0.81, 3.06, 5.87, 6.96, 6.08, 5.66, 5.69, 5.63,
	5.75, 6.06, 7.02, 8.16, 8.16, 7.11, 5.74, 3.84, 2.74, 2.06, 1.73, 0.86]
const DAY_TRUCK := [0.66, 0.50, 0.56, 0.86, 1.74, 3.39, 6.68, 8.37, 8.54, 8.81, 8.67, 8.14,
	7.53, 7.60, 6.93, 5.56, 4.08, 3.01, 2.39, 1.85, 1.37, 1.15, 0.91, 0.71]
const NIGHT_CAR := 0.9
const NIGHT_TRUCK := 1.9
const V_FREE := 34.0                         # mittleres Tempo ohne Limit einschließlich Lkw (122 km/h), für die Dichte

var f: TrafficFlow
var net: LaneNet
var rain := 0.0
var rng := RandomNumberGenerator.new()    # eigene Zufallsreihe: Der Stadtverkehr läuft mit gleichem Startwert so ab wie ohne Autobahn

# je Fahrzeug
var vfree := PackedFloat32Array()            # Wunschtempo ohne Limit
var over := PackedFloat32Array()             # so viel über dem Schild (m/s)
var keep := PackedFloat32Array()             # so lange (s) muss rechts frei sein, damit es sich lohnt, dorthin zu wechseln
var press := PackedByteArray()               # 1 = fährt links dicht auf
var duel := PackedByteArray()                # 1 = Lkw, der andere Lkw überholt
var jam := PackedFloat32Array()              # so lange (s) steht oder schleicht es schon in der Kolonne
var haz := PackedFloat32Array()              # Warnblinker bis zu diesem Zeitpunkt

# Ergebnis von front() und back()
var an := -1
var ag := INF
var av := INF                                # Tempo dessen, was front() gefunden hat
const SOLID := -2                            # an: kein Fahrzeug im Fluss, sondern ein Hindernis (Spielerwagen, Wrack, Person)

var any := false                             # steht oder fährt überhaupt etwas Fremdes auf der Autobahn?
var bv := 0.0                                # Tempo des Hindernisses aus block()


func _init(flow: TrafficFlow) -> void:
	f = flow
	net = flow.net


func resize(n: int) -> void:
	for a in [vfree, over, keep, jam, haz]:
		a.resize(n)
	press.resize(n)
	duel.resize(n)


# --- Fahrer ------------------------------------------------------------------------------------------------------------
## Eigenart auf der Autobahn. u = Faktor aufs Limit in der Stadt, tmp = Temperament 0..1, top = Höchsttempo des Wagens.
## Frei gefahren werden auf unbegrenzten Strecken im Mittel rund 135 bis 140 km/h, 15 % fahren über 160 und einzelne über 200.
func driver(i: int, u: float, tmp: float, kind: int, top: float) -> void:
	var r := rng
	var kmh := 0.0
	jam[i] = 0.0
	haz[i] = 0.0
	press[i] = 0
	duel[i] = 0
	keep[i] = r.randf_range(9.0, 18.0) if r.randf() > 0.14 else r.randf_range(35.0, 70.0)      # der Mittelspurfahrer
	match kind:
		TrafficFlow.VAN:
			kmh = 116.0 + 30.0 * tmp + r.randfn(0.0, 6.0)
			over[i] = clampf(r.randfn(6.0, 6.0), -5.0, 20.0) * KMH
		TrafficFlow.TRUCK, TrafficFlow.TRAIN:
			kmh = clampf(82.0 + 6.0 * tmp + r.randfn(0.0, 1.0), 79.0, 89.0)      # erlaubt sind 80, der Begrenzer lässt 90 zu
			over[i] = 0.0
			keep[i] = 6.0
			duel[i] = 1 if r.randf() < 0.3 else 0
		_:
			if u < 0.92:
				kmh = r.randf_range(100.0, 120.0)
			elif u < 1.08:
				kmh = 118.0 + 32.0 * tmp + r.randfn(0.0, 8.0)
			else:
				kmh = 158.0 + 72.0 * pow(r.randf(), 2.2)
				press[i] = 1 if r.randf() < 0.45 else 0
			over[i] = clampf(r.randfn(7.0, 5.0) + (10.0 if u > 1.08 else 0.0) - (8.0 if u < 0.92 else 0.0), -6.0, 28.0) * KMH
	vfree[i] = minf(kmh, top) * KMH


## Fahrstreifen, auf dem ein neu eingesetzter Wagen am wenigsten auffällt: Lkw rechts, Schnelle links
func start_lane(i: int, de: int) -> int:
	var n := net.de_n[de]
	var l := net.de_lane[de]
	var lo := 0
	while lo < n - 1 and net.l_end[l + lo] == 1:
		lo += 1
	if f.knd[i] >= TrafficFlow.TRUCK or n - lo < 2:
		return l + lo
	var q := clampf((vfree[i] * 3.6 - 112.0) / 48.0 + rng.randf_range(-0.3, 0.3), 0.0, 0.999)
	return l + lo + int(q * float(n - lo))


## Wunschtempo auf Bahn l
func wish(i: int, l: int) -> float:
	var w := vfree[i]
	var lim := net.l_lim[l]
	if lim == AutobahnTempo.VBA:
		lim = net.vba
	if lim == -2:
		w = minf(w, net.l_v[l] * f.fac[i])
	elif lim > 0:
		# an Tunneln und Rampen (bis 80 km/h) hält man sich genauer daran, dort stehen Blitzer
		w = minf(w, float(lim) * KMH + over[i] * (0.4 if lim <= 80 else 1.0))
	if rain > 0.05:
		w *= 1.0 - rain * clampf((w - 22.0) * 0.012, 0.0, 0.24)
	var g := net.l_grade[l]
	if g > 0.018 and f.knd[i] == TrafficFlow.TRAIN:
		# Steigung: 330 kW ziehen je nach Ladung 20 bis 40 t, bei 4 % bleiben davon rund 60 km/h
		var m := lerpf(38000.0, 20000.0, f.temper[i])
		w = minf(w, maxf(280000.0 / (m * 9.81 * (0.007 + g) + 3.6 * w * w * 0.6), 9.0))
	return w


## Verlangte Zeitlücke
func headway(i: int, l: int, vi: float) -> float:
	var t := f.tgap[i] * (1.0 + 0.35 * rain)
	if press[i] == 1 and net.l_left[l] < 0 and net.l_right[l] >= 0 and vi > 24.0 and rain < 0.3:
		t = minf(t, 0.62)                               # klebt links am Vordermann, bis der Platz macht
	return t


## Ist jemand knapp vor mir eingeschert, fällt der Abstand unter den gewünschten, ohne dass Gefahr besteht. Dann genügt es, vom Gas zu
## gehen: höchstens gut 1 m/s² mehr als nötig, um nicht aufzufahren. a = Vorgabe des Abstandsreglers, g = Lücke, j = Vordermann
func soft(a: float, vi: float, g: float, j: int) -> float:
	if a > -1.2 or g < 2.0 + vi * 0.12:
		return a
	var dv := maxf(vi - f.v[j], 0.0)
	return maxf(a, -dv * dv / (2.0 * maxf(g - 2.0 - vi * 0.08, 0.5)) * 1.15 + minf(f.acc[j], 0.0) * 0.7 - 1.1)


## Tempo, mit dem ein Wagen auf der Hauptfahrbahn eingesetzt wird: Wer gleich abfährt, ist schon am Bremsen
func entry(i: int) -> float:
	var d := -f.s[i]
	var best := INF
	for k in range(f.pi[i], f.path[i].size()):
		var t := f.path[i][k]
		if net.l_mw[t] != 1:
			best = minf(best, sqrt(pow(f.wish(i, t), 2.0) + 2.4 * maxf(d, 0.0)))
			var sl := net.l_slow[t]
			for q in range(0, sl.size(), 2):
				best = minf(best, sqrt(f.alat[i] * sl[q + 1] + 2.4 * maxf(d + sl[q], 0.0)))
		d += net.len_[t]
		if d > 350.0:
			break
	return best


## Drängelt Fahrzeug i gerade? Dann gibt die nahe Szene (AICar) ab und zu Lichthupe
func pushing(i: int) -> bool:
	var l := f.lane[i]
	var j := f.lead[i]
	if press[i] == 0 or j < 0 or f.v[i] < 26.0 or net.l_mw[l] != 1 or net.l_left[l] >= 0 or net.l_right[l] < 0:
		return false
	return f.lane[j] == l and f.s[j] - f.ln[j] - f.s[i] < f.v[i] * 0.95 and wish(i, l) > f.v[j] + 5.0


# --- Umschau ----------------------------------------------------------------------------------------------------------
## Weg von Stelle x auf Bahn l bis zum nächsten Hindernis (TrafficFlow.blk), auch über Knoten hinweg, INF = keines. Tempo in bv
func block(l: int, x: float, reach: float) -> float:
	if not any:
		return INF
	var d := -x
	for q in 14:
		if f.l_blk[l] == 1:
			var o: PackedFloat32Array = f.blk.get(l, PackedFloat32Array())
			var best := INF
			for k in range(0, o.size(), 3):
				if (q > 0 or o[k + 1] > x) and d + o[k] < best:
					best = d + o[k]
					bv = maxf(o[k + 2], 0.0)
			if best < INF:
				return maxf(best, 0.0)
		d += net.len_[l]
		if d > reach:
			return INF
		if net.l_de[l] >= 0:
			l = net.fwd(l)
			f._fit()
		else:
			l = net.c_to[l]
		if l < 0:
			return INF
	return INF


## Nächstes Fahrzeug oder Hindernis vor Stelle x auf Streifen l: Nummer in an (SOLID = Hindernis), Weg bis zu seinem Heck in ag, Tempo in av
func front(l: int, x: float, reach: float) -> void:
	_front(l, x, reach)
	av = f.v[an] if an >= 0 else INF
	if not any:
		return
	var g := block(l, x, minf(reach, ag + 5.0))
	# Der fahrende Spieler steht auch als Fahrzeug in der Liste, erst stehend zählt er als Hindernis
	if g < INF and (g < ag or an >= 0 and f.mode[an] == TrafficFlow.GHOST and bv < 4.0 and g < ag + 1.5):
		an = SOLID
		ag = g
		av = bv


func _front(l: int, x: float, reach: float) -> void:
	an = f._first_ahead(l, x)
	if an >= 0:
		ag = f.s[an] - f.ln[an] - x
		return
	ag = INF
	var d := net.len_[l] - x
	for q in 9:
		if d > reach:
			return
		var c := net.fwd(l)
		if c < 0:
			return
		f._fit()
		an = f.l_first[c]
		if an >= 0:
			ag = d + f.s[an] - f.ln[an]
			return
		d += net.len_[c]
		l = net.c_to[c]
		an = f.l_first[l]
		if an >= 0:
			ag = d + f.s[an] - f.ln[an]
			return
		d += net.len_[l]


## Nächstes Fahrzeug hinter Stelle x (dort steht mein Heck) auf Streifen l: Nummer in an, Weg von seiner Front bis x in ag
func back(l: int, x: float, reach: float) -> void:
	var a := f._first_ahead(l, x)
	an = f.behind[a] if a >= 0 else f.l_last[l]
	if an >= 0:
		ag = x - f.s[an]
		return
	ag = INF
	var d := x
	for q in 7:
		if d > reach:
			return
		var next := -1
		for c in net.l_prev[l]:
			var j := f.l_last[c]
			var g := d + net.len_[c]
			if j >= 0:
				if g - f.s[j] < ag:
					an = j
					ag = g - f.s[j]
				continue
			var t := net.c_from[c]
			j = f.l_last[t]
			if j >= 0 and g + net.len_[t] - f.s[j] < ag:
				an = j
				ag = g + net.len_[t] - f.s[j]
			if next < 0 or (net.l_mw[t] == 1 and net.l_mw[next] != 1):
				next = t
		if an >= 0 or next < 0:
			return
		for c in net.l_prev[l]:
			if net.c_from[c] == next:
				d += net.len_[c] + net.len_[next]
				break
		l = next


# --- Fahrstreifenwahl -------------------------------------------------------------------------------------------------
var must := false                            # letzte Wahl: muss hinüber (Ausfahrt, Streifenende)
var room := INF                              # Weg, der dafür noch bleibt
var cap := INF                               # Beschleunigung, die das Verhalten zulässt (nicht rechts überholen)


## Wohin will Fahrzeug i? -1 links, 1 rechts, 0 bleiben. Setzt must, room und cap.
func choose(i: int, l: int, x: float, vi: float) -> int:
	must = false
	cap = INF
	room = INF
	var left := net.l_left[l]
	var right := net.l_right[l]
	var kind := f.knd[i]
	var heavy := kind >= TrafficFlow.TRUCK
	var aux := net.l_mw[l] == 2
	dodge = INF
	# 0. Etwas steht auf der Fahrbahn: rechtzeitig daneben vorbei. Wer schon daneben fährt, wird langsamer, denn dort schert gleich
	# jemand ein.
	if any:
		for t in [left, right]:
			if t >= 0:
				var d := block(t, x - f.ln[i], 260.0)
				if d < INF and bv < 4.0:
					cap = minf(cap, TrafficFlow._ease(vi, PASS_V, maxf(d - 40.0, 1.0), 2.0))
		front(l, x, clampf(vi * vi / 5.0 + vi * 2.0 + 45.0, 60.0, 520.0))
		if an != -1 and av < 4.0:
			var g := ag
			var side := _around(i, l, x, g)
			if side != 0:
				must = true
				dodge = g
				room = maxf(g - 8.0, 0.0)
				return side
	# 1. Der Weg verlangt es: Ausfahrt oder der Streifen führt woandershin
	if f.d0[i] < TrafficFlow.BIG * 0.5:
		var bl := f.dl[i] if left >= 0 else 0.0
		var br := f.dr[i] if right >= 0 else 0.0
		var rem := f.d0[i] - x
		if maxf(bl, br) > f.d0[i] + 4.0 and rem < maxf(500.0, vi * 24.0):
			must = rem < maxf(260.0, vi * 14.0)
			room = rem
			return -1 if bl >= br else 1
	# 2. Der Streifen endet (Beschleunigungsstreifen)
	var end := net.to_end(l, x)
	if end < INF:
		var d := net.end_side
		if (left if d < 0 else right) >= 0:
			must = true
			room = end
			return d
	if vi < 7.0 or f.ext[i] == 2:
		return 0
	var want := wish(i, l)
	var T := f.tgap[i]
	front(l, x, 330.0)
	var j := an
	var g := ag
	var vj := av
	# 3. Nicht rechts überholen. Bei Kolonnenverkehr bis 60 km/h links darf es rechts bis 20 km/h schneller gehen (§ 7 StVO).
	if left >= 0 and not aux and vi > 17.0:
		front(left, x, vi * 5.0)
		if an >= 0 and ag > -f.ln[an]:
			var vl := av
			var top := vl + (5.5 if vl < 16.7 else 1.6)
			if vi > top and want > top:
				cap = clampf(TrafficFlow._idm(vi, maxf(ag, 0.0) + 7.0, top, T * 0.5, 2.0, f.amax[i], f.bcomf[i]), -1.1, INF)
	if f.lc_t[i] < 2.5:
		return 0
	if heavy and left < 0 and net.de_n[net.l_de[l]] > 2:
		return 1                                         # ganz links haben Lkw bei drei Streifen nichts zu suchen
	# 4. Überholen
	if left >= 0 and j != -1 and not aux and f.dl[i] - x > maxf(450.0, vi * 18.0) and net.to_end(left, x) > maxf(500.0, vi * 16.0):
		var dv := minf(vi, want) - vj
		var slow := want - vj
		var near := g < maxf(dv, 0.0) * lerpf(4.5, 7.0, 1.0 - f.temper[i]) + vi * T * 1.15 + 6.0
		var allowed := slow > 2.2
		if heavy:
			# Lkw nie ganz links bei drei Streifen, sonst nur die Ungeduldigen und nur, wenn hinten niemand kommt
			allowed = slow > 0.7 and duel[i] == 1 and (net.l_left[left] >= 0 or net.de_n[net.l_de[l]] <= 2)
		if near and allowed and _gain(i, left, x, vi, want, vj, g) and _behind_ok(i, left, x, vi, 7.0 if heavy else 0.0):
			return -1
	# 5. Jemand fädelt rechts neben mir ein: wenn links frei ist, hinüber
	if left >= 0 and right >= 0 and not heavy and not aux and net.to_end(right, x) < 420.0 and f.dl[i] - x > 600.0:
		front(right, x - f.ln[i] - 12.0, 90.0)
		if an >= 0 and ag < 70.0 and av < vi + 2.0 and _gain(i, left, x, vi, want, vi - 3.0, 20.0) and _behind_ok(i, left, x, vi, 2.0):
			return -1
	# Vorausschauend schon vor der Einfädelung, solange ich noch so schnell bin wie die anderen links. Daneben ist es zu spät: Wer dort
	# hinter einem Langsamen hängt, kommt gegen 100 km/h links nicht mehr hinaus, und der rechte Fahrstreifen läuft zu.
	elif left >= 0 and not heavy and not aux and f.dl[i] - x > 900.0 and net.merge_ahead(l, x, 450.0):
		if _gain(i, left, x, vi, want, vi - 3.0, 20.0) and _behind_ok(i, left, x, vi, 2.0):
			return -1
	# 6. Rechtsfahrgebot
	if right >= 0 and not aux and f.dr[i] - x > maxf(420.0, vi * 14.0) and net.to_end(right, x) > maxf(700.0, vi * 24.0) and (heavy or not net.merge_ahead(right, x, 600.0)):
		var need := keep[i]
		back(l, x - f.ln[i], 130.0)
		if an >= 0 and (f.v[an] > vi + 1.5 or f.mode[an] == TrafficFlow.GHOST) and ag < maxf(f.v[an], vi) * 2.6:
			need = minf(need, 3.5)                        # hinter mir will einer vorbei
		front(right, x, 400.0)
		var free := INF
		if an != -1:
			var vr := av
			if ag < vi * T * 0.8 + 5.0:
				return 0
			if vr < want - 0.8:
				free = maxf(ag - vi * T * 1.1 - 4.0, 0.0) / maxf(want - vr, 0.5)
		if free > need:
			return 1
	return 0


const PASS_V := 25.0                         # so schnell fährt man an einem Hindernis auf dem Nachbarstreifen vorbei
var dodge := INF                             # Weg bis zum stehenden Hindernis, dem ich ausweichen will


## Auf welcher Seite komme ich an dem vorbei, was g Meter vor mir steht? -1 links, 1 rechts, 0 nirgends (dann stehen alle, also Stau)
func _around(i: int, l: int, x: float, g: float) -> int:
	for side in [-1, 1]:
		var t := net.l_left[l] if side < 0 else net.l_right[l]
		if t < 0 or net.to_end(t, x) < g + 60.0:
			continue
		front(t, x, g + 60.0)
		if an == -1 or ag > g + 25.0 or av > 5.0:
			return side
	return 0


## Vorn steht etwas, das eben noch nicht da war (Spiel geladen, versetzt, ausgestiegen): Wer davor nicht mehr anhalten kann, wird
## entfernt. Das sieht niemand, denn auch das Bild ist neu.
func clear_way() -> void:
	for l: int in f.blk:
		if net.l_mw[l] == 0:
			continue
		var o: PackedFloat32Array = f.blk[l]
		for k in range(0, o.size(), 3):
			_clear_behind(l, o[k], o[k + 1], maxf(o[k + 2], 0.0), 0)


func _clear_behind(l: int, from: float, to: float, vo: float, depth: int) -> void:
	var j := f.l_last[l]
	while j >= 0:
		var nx := f.behind[j]
		if f.mode[j] == TrafficFlow.FLOW or f.mode[j] == TrafficFlow.GUIDED:
			var g := from - f.s[j]
			var need := maxf(f.v[j] * f.v[j] - vo * vo, 0.0) / 8.0 + f.v[j] * 0.8 + 14.0
			if g < need and f.s[j] - f.ln[j] < to + 3.0:
				f.remove(j)
		j = nx
	if from > 420.0 or depth > 12:
		return
	for c in net.l_prev[l]:
		_clear_behind(c, from + net.len_[c], to + net.len_[c], vo, depth + 1)
		if net.c_from[c] >= 0 and net.l_de[l] >= 0:
			_clear_behind(net.c_from[c], from + net.len_[c] + net.len_[net.c_from[c]], to + net.len_[c] + net.len_[net.c_from[c]], vo, depth + 2)


## Komme ich links besser voran als hinter dem jetzigen Vordermann?
func _gain(i: int, tl: int, x: float, vi: float, want: float, vj: float, g: float) -> bool:
	front(tl, x - f.ln[i], 330.0)
	ag -= f.ln[i]
	if an == -1:
		return true
	if ag < vi * 0.35 + 3.0:
		return false
	var vl := av
	if vl > want - 1.0:
		return true
	return vl > vj + 1.5 and ag > vi * 0.6 or (vl > vj - 0.5 and ag > g + 60.0)


## Müsste hinten jemand meinetwegen spürbar bremsen? extra = zusätzliche Zeit (s), die frei sein soll
func _behind_ok(i: int, tl: int, x: float, vi: float, extra: float) -> bool:
	back(tl, x - f.ln[i], 330.0)
	if an < 0:
		return true
	var vr := f.v[an]
	var dv := maxf(vr - vi, 0.0)
	var soft := lerpf(0.9, 2.2, f.temper[i])           # diese Verzögerung mute ich ihm zu
	return ag > 4.0 + vr * lerpf(0.75, 0.45, f.temper[i]) + dv * (1.2 + extra) + dv * dv / (2.0 * soft)


## Ist die Lücke auf Streifen tl jetzt groß genug zum Hinüberziehen?
func fits(i: int, tl: int, x: float, vi: float) -> bool:
	front(tl, x - f.ln[i], 200.0)                    # ab dem eigenen Heck, sonst fällt unter den Tisch, wer neben mir fährt
	ag -= f.ln[i]
	if an != -1:
		var dv := maxf(vi - av, 0.0)
		if ag < 1.5 + vi * (0.18 if must else 0.4) + dv * 0.8 + dv * dv / (6.0 if must else 4.0):
			return false
	back(tl, x - f.ln[i], 260.0)
	if an >= 0:
		var vr := f.v[an]
		var dv := maxf(vr - vi, 0.0)
		# je näher das Ende, desto enger wird eingefädelt
		var hard := must and room < 160.0
		if ag < 1.5 + vr * (0.15 if hard else (0.3 if must else 0.4)) + dv * 0.9 + dv * dv / (6.5 if hard else (4.5 if must else 3.2)):
			return false
	return true


const ZIP := 80.0                            # so weit läuft die Fahrlinie eines beginnenden oder endenden Streifens mit der des Nachbarn zusammen


## Wo ein Streifen beginnt oder endet, liegen zwei Fahrlinien eng nebeneinander. Wer dort weiter hinten ist, bleibt hinter dem anderen,
## statt sich neben ihn zu schieben. Rückgabe: Beschleunigung, INF = nichts zu tun.
## Weiter hinten heißt: mit der Front noch nicht an seiner Mitte vorbei. Genauso teilt _aim() ein. Entschieden beide verschieden,
## wartete am Ende des Beschleunigungsstreifens jeder auf den anderen, und dahinter stünde die Autobahn.
func squeeze(i: int, l: int, x: float, vi: float) -> float:
	var L := net.len_[l]
	if net.l_de[l] < 0 or (x > ZIP and L - x > ZIP + vi * 1.5):
		return INF
	var r := INF
	for t in [net.l_left[l], net.l_right[l]]:
		if t < 0:
			continue
		var k := net.len_[t] / L
		if net.l_end[t] != 0 and net.l_end[l] == 0 and L - x < L * 0.5 + ZIP and vi > 5.0:
			continue                                  # der durchgehende Fahrstreifen hat Vorfahrt (§ 18 StVO), bremsen muss der andere
		var most := -4.0
		# Auf dem Beschleunigungsstreifen zählt nur, wo beide jetzt sind. Wer schon vorher zurücksteckt, verliert das Tempo, das er zum
		# Einfädeln braucht
		var soon := 1.0 if net.l_end[l] == 0 else 0.3
		var j := f._first_ahead(t, x * k)
		for q in 2:
			if j < 0:
				break
			var g := f.s[j] / k - f.ln[j] - x
			if g > 12.0 + vi * 1.5:
				break
			if g < -f.ln[j] * 0.5:
				j = f.ahead[j]
				continue
			if f.lc_from[j] != l or absf(f.lat[j]) < 1.1:             # sonst zählt er schon als halb auf meinem Streifen
				var need := (f.wd[i] + f.wd[j]) * 0.5 + 0.3
				if _apart(l, t, maxf(x, f.s[j] / k - f.ln[j]), k) < need or _apart(l, t, minf(f.s[j] / k + f.v[j] * soon, L), k) < need:
					if g > 0.0:
						r = minf(r, maxf(TrafficFlow._idm(vi, maxf(g, 0.5), f.v[j], f.tgap[i] * 0.5, 3.0, f.amax[i], f.bcomf[i]), most))
					else:
						r = minf(r, clampf((f.v[j] - 2.5 - vi) * 0.8, maxf(most, -3.0), 0.0))      # neben mir: zurückfallen lassen
					break
			j = f.ahead[j]
	return r


## Seitlicher Abstand der Fahrlinien l und t an der Stelle x
func _apart(l: int, t: int, x: float, k: float) -> float:
	x = clampf(x, 0.0, net.len_[l])
	var a := net.at(l, x)
	var b := net.at(t, x * k)
	return absf(Vector2(b.x - a.x, b.z - a.z).dot(Vector2(-net.dir_at(l, x).y, net.dir_at(l, x).x)))


## Ein Schritt der Fahrstreifenwahl, Gegenstück zu TrafficFlow._lanes. Rückgabe: Beschleunigung
func lanes(i: int, l: int, x: float, vi: float, a: float, dt: float) -> float:
	f.lc_t[i] += dt
	var L := net.len_[l]
	var dir := choose(i, l, x, vi)
	a = minf(a, cap)
	if dir == 0:
		f.lc_d[i] = 0
		f.lc_w[i] = 0.0
		return a
	if f.lc_d[i] != dir:
		f.lc_d[i] = dir
		f.lc_w[i] = 0.0
	f.lc_w[i] += dt
	var tl := net.l_left[l] if dir < 0 else net.l_right[l]
	var x2 := x * net.len_[tl] / L
	var ready := f.lc_w[i] > (0.8 if must else 1.2) and absf(f.lat[i]) < 0.6 and L - x > 6.0 and x > 1.0
	if ready and f.l_blk[tl] == 1:
		var o: PackedFloat32Array = f.blk.get(tl, PackedFloat32Array())
		for z in range(0, o.size(), 3):
			if o[z + 1] > x2 - f.ln[i] - 4.0 and o[z] < x2 + 10.0 + vi * 2.5:
				ready = false
	if dodge < INF and dodge < 9.5 + vi * 2.2:
		ready = false                                    # so dicht davor reicht der Weg zum Hinüberziehen nicht: erst langsamer werden
	if ready and vi < 3.0 and L - x < 14.0:
		ready = false
	if ready and fits(i, tl, x2, vi):
		var o := f.ahead[i]
		if o < 0 or f.s[o] - f.ln[o] - x > 1.5 + 9.0 * clampf(1.0 - f.v[o] / maxf(vi, 0.5), 0.0, 1.0):
			f._change(i, tl)
			return a
	if must:
		a = minf(a, _aim(i, tl, x2, vi, a))
	return a


## Auf eine Lücke zufahren: mit dem Zielstreifen mitschwimmen, statt am Ende stehen zu bleiben. Den Hintermann dort bitte ich um Platz.
func _aim(i: int, tl: int, x2: float, vi: float, a: float) -> float:
	back(tl, x2 - f.ln[i], 90.0)
	var r := an
	if r >= 0 and f.coop[r] < 0 and f.mode[r] != TrafficFlow.GHOST and room < 420.0:
		f.coop[r] = i
	front(tl, x2 - f.ln[i] * 0.5, 120.0)
	if an == -1:
		return INF
	var g := ag - f.ln[i] * 0.5
	var vt := av
	if g < 3.0 + vi * 0.2:
		# er ist neben oder knapp vor mir: etwas langsamer werden und dahinter einscheren, aber nie bis zum Stand
		var slow := maxf(vt - 2.5, minf(vt, 8.0))
		if net.l_mw[f.lane[i]] == 1 and net.to_end(f.lane[i], 0.0) == INF:
			slow = maxf(slow, vi - 6.0)                  # auf der Hauptfahrbahn niemanden ausbremsen
		return clampf((slow - vi) * 0.6, -1.8 if room > 90.0 else -3.0, f.amax[i])
	return maxf(TrafficFlow._idm(vi, maxf(g, 1.0), vt, f.tgap[i] * 0.4, f.gap0[i], f.amax[i], f.bcomf[i]), -1.6)


# --- Stau --------------------------------------------------------------------------------------------------------------
## Rettungsgasse: Sobald der Verkehr stockt, fährt der linke Streifen nach links und alle anderen nach rechts (§ 11 StVO). Rückgabe:
## Versatz nach rechts, 0 = keiner
func corridor(i: int, l: int, vi: float, dt: float) -> float:
	if net.l_mw[l] != 1 or net.l_de[l] < 0 or net.de_n[net.l_de[l]] < 2:
		jam[i] = 0.0
		return 0.0
	if vi < 7.0:
		jam[i] = minf(jam[i] + dt, 12.0)
	elif vi > 11.0:
		jam[i] = maxf(jam[i] - dt * 3.0, 0.0)
	if jam[i] < 3.0:
		return 0.0
	return -0.85 if net.l_left[l] < 0 else (0.75 if f.knd[i] < TrafficFlow.TRUCK else 0.45)


# --- Menge -------------------------------------------------------------------------------------------------------------
func _curve(c: Array) -> float:
	var h := fposmod(f.hour - 0.5, 24.0)              # Stundenmittel gelten zur halben Stunde
	var k := int(h)
	return lerpf(c[k], c[(k + 1) % 24], h - float(k))


## Anteil der Tagesmenge, der in der jetzigen Stunde fährt
func share() -> float:
	return (maxf(_curve(DAY_CAR), NIGHT_CAR) * 0.87 + maxf(_curve(DAY_TRUCK), NIGHT_TRUCK) * 0.13) * 0.01


## Anteil der Lkw zur jetzigen Stunde
func heavy_share(cls: String) -> float:
	var q: float = HEAVY.get(cls, 0.0)
	var t := q * maxf(_curve(DAY_TRUCK), NIGHT_TRUCK)
	return t / maxf(t + (1.0 - q) * maxf(_curve(DAY_CAR), NIGHT_CAR), 0.0001)


## Mittleres Tempo auf der Kante für die Dichte
func v_eff(e: Dictionary) -> float:
	var lim := AutobahnTempo.limit(int(e.get("wid", 0)))
	if String(e["cls"]) == "motorway_link":
		return 15.0
	if lim == AutobahnTempo.VBA:
		lim = net.vba
	return (V_FREE if lim <= 0 else minf(float(lim) * KMH * 0.97, V_FREE)) * (1.0 - 0.1 * rain)


## Abbiegen eines Lkw: Sattelzüge bleiben auf der Autobahn, Verteiler dürfen abfahren
func pick(i: int, de: int) -> int:
	var tt := net.turn_to[de]
	var tp := net.turn_p[de]
	var sum := 0.0
	var best := -1
	for k in tt.size():
		if f.knd[i] == TrafficFlow.TRAIN and not net.to_motorway(tt[k]):
			continue
		var w := tp[k] - (tp[k - 1] if k > 0 else 0.0)
		sum += w
		if w > 0.0 and rng.randf() * sum < w:
			best = tt[k]
	return best
