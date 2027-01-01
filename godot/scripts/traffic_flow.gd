class_name TrafficFlow
extends RefCounted
## Verkehrsfluss im weiten Umkreis: rechnet alle Fahrzeuge auf den Bahnen von LaneNet (Abstand, Ampeln, Vorfahrt,
## Fahrstreifenwechsel, Reißverschluss) und hält die Menge nach Straßenklasse und Uhrzeit. step() läuft im Hintergrund.
## Fahrzeuge nahe am Spieler sind zusätzlich als AICar in der Szene: sie bewegen sich dort selbst (GUIDED), die Entscheidungen
## im Verkehr kommen trotzdem von hier. So gelten nah und fern dieselben Regeln, und der Hauptthread bleibt frei.

enum { FREE, FLOW, GUIDED, GHOST }
enum { CAR, VAN, TRUCK, TRAIN }              # Fahrzeugart (knd): Pkw, Transporter, Lkw, Sattelzug
const BIG := 1.0e4
const PLAN_MAX := 12
## Anteil der Tagesmenge je Stunde, aus den 41 Dresdner Pegelzählstellen (werktags 2019, abgelesen), Spitzenstunde = 1
const DAY_CURVE := [0.044, 0.025, 0.018, 0.03, 0.08, 0.33, 0.70, 0.88, 0.74, 0.655, 0.63, 0.61,
	0.62, 0.655, 0.76, 0.94, 1.0, 0.875, 0.73, 0.49, 0.34, 0.26, 0.21, 0.107]
const NIGHT_MIN := 0.12                      # bewusst über der Zählung (0 bis 5 Uhr: 0,02 bis 0,08), sonst wirkt die Nacht leer
const PEAK_SHARE := 0.085                    # Spitzenstunde / Tageswert (gleiche Quelle)

var net := LaneNet.new()
var alleys := Alleys.new()
var mw := MotorwayFlow.new(self)             # Autobahn: Tempo, Rechtsfahrgebot, Überholen, Einfädeln
var rng := RandomNumberGenerator.new()
var time := 0.0
var sig_t := 0.0
var hour := 16.5
var level := 1.0                             # 1 = Menge wie gezählt
var center := Vector2.ZERO
var radius := 950.0
var cam_p := Vector2.ZERO
var cam_f := Vector2(0, -1)
var cam_cos := 0.45
var settled := false                         # erste Füllung fertig: ab dann nichts mehr im Blickfeld einsetzen

# Fahrzeuge
var hi := 0
var mode := PackedByteArray()
var lane := PackedInt32Array()
var s := PackedFloat32Array()                # Frontstoßfänger entlang der Bahn
var v := PackedFloat32Array()
var acc := PackedFloat32Array()              # gefahrene Beschleunigung
var cmd := PackedFloat32Array()              # verlangte Beschleunigung
var ln := PackedFloat32Array()               # Länge
var wd := PackedFloat32Array()
var ahead := PackedInt32Array()
var behind := PackedInt32Array()
var odo := PackedFloat32Array()              # gefahrene Strecke
var lat := PackedFloat32Array()              # seitlicher Versatz zur Bahnmitte (rechts positiv)
var lat_v := PackedFloat32Array()
var plan: Array[PackedInt32Array] = []       # gerichtete Kanten voraus, [0] = jetzige bzw. nächste
var path: Array[PackedInt32Array] = []       # Bahnen voraus
var p_len := PackedFloat32Array()            # Länge des geplanten Wegs ab Anfang der jetzigen Kante
var p_end := PackedByteArray()               # 1 = Sackgasse, weiter geht es nicht
var pi := PackedInt32Array()                 # Stelle in path
var d0 := PackedFloat32Array()               # so weit (ab Bahnanfang) führt der jetzige / linke / rechte Streifen zum Ziel
var dl := PackedFloat32Array()
var dr := PackedFloat32Array()
var fac := PackedFloat32Array()              # Fahrerprofil
var vmax := PackedFloat32Array()
var amax := PackedFloat32Array()
var bcomf := PackedFloat32Array()
var tgap := PackedFloat32Array()
var gap0 := PackedFloat32Array()
var alat := PackedFloat32Array()
var react := PackedFloat32Array()
var yel := PackedFloat32Array()
var temper := PackedFloat32Array()
var knd := PackedByteArray()
var go_t := PackedFloat32Array()
var wait := PackedFloat32Array()
var sig_l := PackedInt32Array()              # zuletzt überfahrene Ampelzufahrt
var g_turn := PackedInt32Array()             # Abbiegen über die ganze Ampelkreuzung: -1 links, 0 geradeaus, 1 rechts
var adm := PackedInt32Array()                # Reihenfolge der Einfahrt in die Ampelanlage: wer früher drin ist, fährt zuerst
var g_hold := PackedInt32Array()             # Linksabbieger: Verbindung mit dem Wartepunkt, bis er ihn passiert hat (-1)
var g_ex := PackedByteArray()                # 1 = Front ist schon heraus, das Heck noch nicht
var _adm_n := 0
var stop_ok := PackedInt32Array()            # Stoppschild an dieser Bahn schon beachtet
var amber := PackedInt32Array()              # Streifen, vor dessen Ampel ich mich bei Gelb zum Halten entschieden habe
var stop_t := PackedFloat32Array()
var ind := PackedInt32Array()                # Blinker -1 links, 1 rechts
var brk := PackedByteArray()
var lc_t := PackedFloat32Array()             # Zeit seit dem letzten Fahrstreifenwechsel
var lc_w := PackedFloat32Array()             # blinkt schon so lange für den Wechsel
var lc_d := PackedInt32Array()
var coop := PackedInt32Array()               # lässt dieses Fahrzeug einscheren
var why := PackedByteArray()                 # 0 frei, 1 Vordermann, 2 Ampel, 3 Vorfahrt, 4 Rückstau, 5 Bahnende
var lead := PackedInt32Array()
var pat := PackedFloat32Array()              # wartet schon so lange auf Vorfahrt oder Rückstau (nicht auf die Ampel)
var w_on := PackedInt32Array()               # Fahrzeug, auf das dabei gewartet wird
var w_hard := PackedByteArray()              # 1 = es steht tatsächlich im Weg, 0 = es hat nur Vorrang
var free_t := PackedFloat32Array()           # bis dahin darf es trotz fremden Vorrangs fahren (Verklemmung gelöst)
var ext := PackedByteArray()                 # 1 = Fahrtweg kommt von außen (Bus, Einsatzfahrt), 2 = Blaulicht
var model := PackedInt32Array()
var color := PackedColorArray()
var born := PackedFloat32Array()
var lc_rev := PackedInt32Array()             # zählt Fahrstreifenwechsel (für AICar)
var rev := PackedInt32Array()                # zählt neue Wege
var lat_to := PackedFloat32Array()           # Zielversatz (Vorbeifahren an einem liegengebliebenen Fahrzeug), rechts positiv
var al_y := PackedFloat32Array()             # Versatz nach rechts in engen Straßen (Alleys) und, bei Wagen in der Szene, der erreichte
var al_lat := PackedFloat32Array()
var al_back := PackedFloat32Array()          # so weit (m) setzt es gerade noch zurück
var al_r := PackedFloat32Array()             # Versatz der Hinterachse dabei, sie läuft nach. INF = außerhalb enger Straßen
var by_t := PackedFloat32Array()             # so lange fährt es an dem Hindernis vorbei
var colors: Array = [Color.WHITE]            # Lackfarben (von Traffic gefüllt)
var _free := PackedInt32Array()

# je Bahn
var l_first := PackedInt32Array()            # hinterstes Fahrzeug
var l_last := PackedInt32Array()             # vorderstes
var l_blk := PackedByteArray()
var l_sh := PackedInt32Array()               # Fahrzeug, das diesen Streifen gerade verlässt, aber noch hineinragt
var lc_from := PackedInt32Array()            # der verlassene Streifen
var goal_l := PackedInt32Array()             # einparken: Bahn (-1 = nein), Bogenlänge der Front, Versatz nach rechts
var goal_s := PackedFloat32Array()
var goal_y := PackedFloat32Array()
var sh_next := PackedInt32Array()            # der Nächste, der denselben Streifen gerade verlässt
var blk := {}                                # Bahn -> [Anfang, Ende, Tempo, ...]
var blk_tram := {}                           # Bahnen, die eine Straßenbahn versperrt: dahinter warten, nie links vorbei
var blk_side := {}                           # Bahn neben einer Straßenbahn -> [Anfang, Ende, Tempo, Platz bis zum Wagenkasten, ...]
var rail_soon := {}                          # Bahn -> (Anfang, Ende) des Stücks, auf dem gleich eine Straßenbahn entlangkommt
var rail_onc := {}                           # Bahn -> (Anfang, Ende) des Stücks, neben dem eine Straßenbahn entgegenkommt
var tram_gap := {}                           # Straßenbahn -> [ihr Streckenstand am Heck des nächsten Fahrzeugs, dessen Tempo, steht quer]
var grp_in := {}                             # Ampelanlage -> Fahrzeuge, die gerade darin sind
# Anmeldungen je Verbindung: die zwei frühesten Ankünfte
var c_t0 := PackedFloat32Array()
var c_w0 := PackedInt32Array()
var c_e0 := PackedFloat32Array()
var c_q0 := PackedByteArray()
var c_t1 := PackedFloat32Array()
var c_w1 := PackedInt32Array()
var c_e1 := PackedFloat32Array()
var c_q1 := PackedByteArray()
var must_go := PackedFloat32Array()           # so lange räumt i das Gleis, die Straßenbahn wartet schon darauf
var c_last := PackedInt32Array()             # zuletzt ausgefahrenes Fahrzeug (sein Heck kann noch auf der Verbindung stehen)
var c_odo := PackedFloat32Array()            # dessen Streckenstand beim Ausfahren

# Umkreis und Nachschub
var e_mx := PackedFloat32Array()
var e_mw := PackedByteArray()                # 1 Hauptfahrbahn der Autobahn, 2 Rampe, 0 alles andere (LaneNet.mw_kind)
var e_half := PackedFloat32Array()           # halbe Länge langer Autobahnkanten: Dort zählt der Abstand zum nächsten Punkt, nicht zur Mitte
var e_mz := PackedFloat32Array()
var e_act := PackedByteArray()
var e_born := PackedFloat32Array()           # seit wann die Kante bekannt ist: eine neue Kachel bringt ihren Verkehr gleich mit
var e_cls := PackedByteArray()               # laufende Nummer der Klasse
var classes := PackedStringArray()
var cls_len_need := PackedFloat32Array()     # Soll-Zahl der Fahrzeuge je Klasse
var cls_have := PackedInt32Array()
var _need_acc := PackedFloat32Array()
var act: PackedInt32Array = PackedInt32Array()
var _scan := 0
var src_t := {}                              # gerichtete Kante -> Zeitpunkt der nächsten Ankunft
var src_r := {}                              # -> Fahrzeuge je Sekunde
var _dirty := {}
var _tick := 0
var _corr_t := 0.0
var n_flow := 0
var models: Array = []                       # [Name, Länge, Breite, Anteil, Art] (von Traffic gefüllt)
var _model_sum := 0.0
# Zählwerke für den Prüfstand
var st := {"red": 0, "red_roll": 0, "in_view": 0, "out_view": 0, "patt": 0, "spawn": 0, "gone": 0, "replan": 0, "lc": 0, "force": 0}
var count_pass := false
var passes := {}                             # gerichtete Kante -> Durchfahrten
var think_n := 0
var debug := false
var red_log: Array = []                      # Rotlichtverstöße [Zeit, Fahrzeug, Bahn, Tempo, Weg seit Einsetzen, Alter] (nur debug)
var dbg := {}                                # Fahrzeug -> worauf es wartet


func grow(nodes: Array, edges: Array, first_edge: int) -> void:
	net.grow(nodes, edges, first_edge)
	e_act.resize(edges.size())
	e_born.resize(edges.size())
	e_cls.resize(edges.size())
	e_mx.resize(edges.size())
	e_mz.resize(edges.size())
	e_half.resize(edges.size())
	e_mw.resize(edges.size())
	for ei in range(first_edge, edges.size()):
		var e: Dictionary = edges[ei]
		e_born[ei] = time
		var p: Array = e["pts"]
		var a: Array = p[0]
		var b: Array = p[p.size() - 1]
		var m: Array = p[p.size() / 2]
		e_mx[ei] = (float(a[0]) + float(b[0])) * 0.25 + float(m[0]) * 0.5
		e_mz[ei] = (float(a[1]) + float(b[1])) * 0.25 + float(m[1]) * 0.5
		e_mw[ei] = LaneNet.mw_kind(e)
		e_half[ei] = float(e["len"]) * 0.5 if e_mw[ei] == 1 else 0.0
		var c := classes.find(String(e["cls"]))
		if c < 0:
			c = classes.size()
			classes.append(String(e["cls"]))
			cls_len_need.append(0.0)
			cls_have.append(0)
			_need_acc.append(0.0)
		e_cls[ei] = c
	_fit()
	# Wer am bisherigen Rand kein Weiterkommen sah, plant neu: Vielleicht geht die Straße jetzt weiter
	for i in hi:
		p_end[i] = 0


func _fit() -> void:
	var n := net.len_.size()
	var o := l_first.size()
	if n == o:
		return
	n = (n / 256 + 1) * 256
	if n <= o:
		return
	l_first.resize(n)
	l_last.resize(n)
	l_blk.resize(n)
	l_sh.resize(n)
	c_t0.resize(n)
	c_w0.resize(n)
	c_e0.resize(n)
	c_q0.resize(n)
	c_t1.resize(n)
	c_w1.resize(n)
	c_e1.resize(n)
	c_q1.resize(n)
	c_last.resize(n)
	c_odo.resize(n)
	for i in range(o, n):
		l_first[i] = -1
		l_last[i] = -1
		l_sh[i] = -1
		c_w0[i] = -1
		c_w1[i] = -1
		c_last[i] = -1


# --- Fahrzeuge anlegen und entfernen ----------------------------------------------------------------------
func _slot() -> int:
	if not _free.is_empty():
		var i := _free[_free.size() - 1]
		_free.resize(_free.size() - 1)
		return i
	var n := mode.size()
	if hi >= n:
		n += 256
		for a in [mode, brk, why, ext, w_hard, g_ex, p_end, knd]:
			a.resize(n)
		for a in [lane, ahead, behind, pi, ind, lc_d, coop, lead, model, stop_ok, amber, sig_l, g_turn, lc_rev, w_on, rev, lc_from, sh_next, adm, g_hold, goal_l]:
			a.resize(n)
		for a in [s, v, acc, cmd, ln, wd, lat, lat_v, d0, dl, dr, fac, vmax, amax, bcomf, tgap, gap0, alat, react, yel, temper, go_t, wait, stop_t, lc_t, lc_w, born, odo, pat, free_t, lat_to, by_t, p_len, goal_s, goal_y, must_go, al_y, al_lat, al_r, al_back]:
			a.resize(n)
		mw.resize(n)
		color.resize(n)
		plan.resize(n)
		path.resize(n)
	hi += 1
	return hi - 1


## Fahrzeug auf Bahn l bei s einsetzen. md: FLOW, GUIDED oder GHOST. Rückgabe Platznummer.
func add(l: int, at: float, v0: float, length: float, width: float, md: int, special := 0) -> int:
	var i := _slot()
	mode[i] = md
	ln[i] = length
	wd[i] = width
	v[i] = v0
	acc[i] = 0.0
	cmd[i] = 0.0
	lat[i] = 0.0
	lat_v[i] = 0.0
	odo[i] = 0.0
	go_t[i] = 0.0
	wait[i] = 0.0
	pat[i] = 0.0
	w_on[i] = -1
	w_hard[i] = 0
	free_t[i] = 0.0
	must_go[i] = 0.0
	lat_to[i] = 0.0
	by_t[i] = 0.0
	al_y[i] = 0.0
	al_lat[i] = 0.0
	al_r[i] = INF
	al_back[i] = 0.0
	goal_l[i] = -1
	stop_ok[i] = -1
	amber[i] = -1
	sig_l[i] = -1
	g_turn[i] = 0
	g_hold[i] = -1
	g_ex[i] = 0
	stop_t[i] = 0.0
	ind[i] = 0
	brk[i] = 0
	lc_t[i] = rng.randf() * 4.0
	lc_w[i] = 0.0
	lc_d[i] = 0
	coop[i] = -1
	why[i] = 0
	lead[i] = -1
	ext[i] = special
	knd[i] = CAR
	born[i] = time
	d0[i] = BIG
	dl[i] = 0.0
	dr[i] = 0.0
	p_len[i] = 0.0
	p_end[i] = 0
	_link(i, l, at)
	var de := net.l_de[l] if net.l_de[l] >= 0 else net.l_de[net.c_to[l]]
	plan[i] = PackedInt32Array([de])
	path[i] = PackedInt32Array([l])
	pi[i] = 0
	n_flow += 1
	return i


func driver(i: int, u: float, tmp: float, kind: int, top := 250.0) -> void:
	## Fahrereigenart, gleiche Verteilung wie AICar._make_driver. top = Höchsttempo des Wagens (km/h)
	var van := kind == VAN
	knd[i] = kind
	mw.driver(i, u, tmp, kind, top)
	fac[i] = u
	temper[i] = tmp
	amax[i] = lerpf(1.3, 1.9, tmp) if van else lerpf(1.6, 2.8, tmp)
	bcomf[i] = lerpf(2.0, 3.2, tmp)
	tgap[i] = lerpf(1.9, 1.0, tmp)
	gap0[i] = rng.randf_range(1.6, 2.4)
	alat[i] = lerpf(2.0, 2.8, tmp) if van else lerpf(2.0, 3.4, tmp)
	react[i] = rng.randf_range(0.4, 1.1) if rng.randf() > 0.05 else rng.randf_range(1.6, 2.6)
	yel[i] = lerpf(4.4, 3.0, tmp)
	vmax[i] = lerpf(28.0, 38.0, tmp) if van else lerpf(31.0, 47.0, tmp)
	if kind >= TRUCK:
		# Lkw: hält das Stadtlimit genauer ein, zieht langsam an, lässt mehr Luft (vorgeschrieben sind 50 m ab 50 km/h) und nimmt Kurven
		# behutsam, der Sattelzug noch einmal mehr
		var big := kind == TRAIN
		fac[i] = minf(u, 1.02)
		vmax[i] = 24.7
		amax[i] = lerpf(0.55, 0.85, tmp) if big else lerpf(0.9, 1.3, tmp)
		bcomf[i] = lerpf(1.4, 1.9, tmp) if big else lerpf(1.6, 2.3, tmp)
		tgap[i] = lerpf(2.4, 1.6, tmp)
		gap0[i] = rng.randf_range(2.2, 3.0)
		alat[i] = lerpf(1.1, 1.5, tmp) if big else lerpf(1.3, 1.8, tmp)
		yel[i] = lerpf(3.2, 2.5, tmp)


## Wunschtempo auf Bahn l
func wish(i: int, l: int) -> float:
	if net.l_mw[l] > 0:
		var w := mw.wish(i, l)
		return minf(w, vmax[i]) if ext[i] == 1 else w      # Linienbus: höchstens 80 km/h
	return minf(net.l_v[l] * fac[i], vmax[i])


func random_driver(i: int, kind: int, top := 250.0) -> void:
	var u := rng.randf()
	var f := 1.0
	if u < 0.12:
		f = rng.randf_range(0.80, 0.90)
	elif u < 0.91:
		f = clampf(rng.randfn(1.01, 0.035), 0.95, 1.08)
	else:
		f = rng.randf_range(1.08, 1.20)
	driver(i, f, clampf((f - 0.85) / 0.3 + rng.randf_range(-0.3, 0.3), 0.0, 1.0), kind, top)


func remove(i: int) -> void:
	if mode[i] == FREE:
		return
	_unlink(i)
	_unannounce(i)
	_leave_group(i)
	alleys.release(self, i)
	squeeze.erase(i)
	mode[i] = FREE
	plan[i] = PackedInt32Array()
	path[i] = PackedInt32Array()
	_free.append(i)
	n_flow -= 1


func _link(i: int, l: int, at: float) -> void:
	## in die nach Bogenlänge geordnete Liste der Bahn einreihen
	lane[i] = l
	s[i] = at
	var j := l_first[l]
	var b := -1
	while j >= 0 and s[j] < at:
		b = j
		j = ahead[j]
	ahead[i] = j
	behind[i] = b
	if j >= 0:
		behind[j] = i
	else:
		l_last[l] = i
	if b >= 0:
		ahead[b] = i
	else:
		l_first[l] = i


func _unlink(i: int) -> void:
	var l := lane[i]
	var a := ahead[i]
	var b := behind[i]
	if a >= 0:
		behind[a] = b
	else:
		l_last[l] = b
	if b >= 0:
		ahead[b] = a
	else:
		l_first[l] = a
	ahead[i] = -1
	behind[i] = -1


# --- Fahrtweg -------------------------------------------------------------------------------------------------
func _pick_turn(de: int, width := 0.0, i := -1) -> int:
	var tt := net.turn_to[de]
	if tt.is_empty():
		return -1
	if i >= 0 and knd[i] >= TRUCK and e_mw[de >> 1] > 0:
		var h := mw.pick(i, de)
		if h >= 0:
			return h
	if width > WIDE:
		# Lkw meiden Gassen: unter den übrigen Ausfahrten nach denselben Anteilen, ohne andere Ausfahrt bleibt es dabei
		var sum := 0.0
		var best := -1
		for k in tt.size():
			var w := net.turn_p[de][k] - (net.turn_p[de][k - 1] if k > 0 else 0.0)
			if w > 0.0 and not net.no_way_wide(tt[k]):
				sum += w
				if rng.randf() * sum < w:
					best = tt[k]
		if best >= 0:
			return best
	var u := rng.randf()
	var tp := net.turn_p[de]
	for k in tt.size():
		if u <= tp[k]:
			return tt[k]
	return tt[tt.size() - 1]


## Führt die Wahl nx über kurze Zwischenstücke zurück in die Gegenrichtung (Wende auf der Kreuzung)?
func _loops(p: PackedInt32Array, nx: int) -> bool:
	var q := p.size() - 1
	var short := 0.0
	if (-net._away(p[q] ^ 1)).dot(net._away(nx)) < -0.8:
		return true
	while q > 0 and short + float(net.edges[p[q] >> 1]["len"]) < 34.0:
		short += float(net.edges[p[q] >> 1]["len"])
		q -= 1
		var a := -net._away(p[q] ^ 1)
		if a.dot(net._away(nx)) < -0.75:
			return true
	return false


## Weg verlängern, Streifen bewerten und Bahnen voraus festlegen. Nach jedem Eintritt in einen Streifen.
func refresh(i: int) -> void:
	var p := plan[i]
	var gone := s[i] if net.l_de[lane[i]] >= 0 else 0.0
	var need := maxf(330.0, v[i] * 28.0) + gone
	var d := 0.0
	for de in p:
		d += float(net.edges[de >> 1]["len"])
	p_end[i] = 0
	while d < need and p.size() < PLAN_MAX:
		var de := p[p.size() - 1]
		net.ensure_node(net.dir_node(de))
		if ext[i] > 0:
			break                                    # Bus/Einsatzfahrt: Traffic hängt die Kanten an
		var cr := net.cross(de)
		if not cr.is_empty():
			var u := rng.randf() * float(cr[cr.size() - 1][0])
			for c in cr:
				if u <= c[0] or c == cr[cr.size() - 1]:
					for t in c[1]:
						p.append(t)
						d += float(net.edges[t >> 1]["len"])
					break
			continue
		var nx := _pick_turn(de, wd[i], i)
		if nx >= 0 and p.size() > 1 and _loops(p, nx):
			nx = _pick_turn(de, wd[i], i)
			if nx >= 0 and _loops(p, nx):
				nx = _pick_turn(de, wd[i], i)
		if nx < 0:
			p_end[i] = 1
			break
		p.append(nx)
		d += float(net.edges[nx >> 1]["len"])
	_fit()
	plan[i] = p
	p_len[i] = d
	_route(i)


func _route(i: int) -> void:
	var p := plan[i]
	var m := p.size()
	# Kommt eine Nachbarkachel dazu, löst sie die Verbindungen an den Randknoten (LaneNet._unbuild_node). Führt mein Weg
	# mitten hindurch, müssen sie jetzt neu entstehen, sonst endet er dort und ich stehe für immer.
	for q in m - 1:
		net.ensure_node(net.dir_node(p[q]))
	_fit()
	# rückwärts: wie weit kommt man auf jedem Streifen, ohne ihn zu verlassen
	var D: Array[PackedFloat32Array] = []
	D.resize(m)
	var last := PackedFloat32Array()
	last.resize(maxi(net.de_n[p[m - 1]], 1))
	last.fill(BIG)
	D[m - 1] = last
	for q in range(m - 2, -1, -1):
		var de := p[q]
		var nd := p[q + 1]
		var base := net.de_lane[de]
		var row := PackedFloat32Array()
		var nxt := D[q + 1]
		for k in net.de_n[de]:
			var best := 0.0
			for c in net.l_next[base + k]:
				var t := net.c_to[c]
				if net.l_de[t] == nd:
					best = maxf(best, nxt[net.l_k[t]])
			row.append(minf(net.len_[base + k] + best, BIG))
		D[q] = row
	var l := lane[i]
	var pa := PackedInt32Array()
	var old := path[i]
	if pi[i] < old.size() and old[pi[i]] == l:
		pa = old.slice(maxi(pi[i] - 5, 0), pi[i])       # Bahnen unter dem Heck merken
	var here := pa.size()
	pa.append(l)
	var cur := l
	if net.l_de[l] < 0:
		cur = net.c_to[l]
		pa.append(cur)
	else:
		var k := net.l_k[l]
		d0[i] = D[0][k] if k < D[0].size() else BIG
		dl[i] = D[0][k + 1] if k + 1 < D[0].size() else 0.0
		dr[i] = D[0][k - 1] if k > 0 else 0.0
	for q in range(1, m):
		var bc := -1
		var bd := -1.0
		for c in net.l_next[cur]:
			var t := net.c_to[c]
			if net.l_de[t] == p[q]:
				var w := D[q][net.l_k[t]]
				if w > bd:
					bd = w
					bc = c
		if bc < 0:
			break
		pa.append(bc)
		cur = net.c_to[bc]
		pa.append(cur)
	path[i] = pa
	pi[i] = here
	rev[i] += 1


## Weg ab Bahn l (der letzten, die ich noch erreiche) so ändern, dass er dort weitergeht. false = l ist wirklich zu Ende
func _follow_lane(i: int, l: int) -> bool:
	if ext[i] > 0 or mode[i] == GHOST or net.l_de[l] < 0:
		return false
	var de := net.l_de[l]
	net.ensure_node(net.dir_node(de))
	_fit()
	var nx := net.l_next[l]
	if nx.is_empty() or (nx.size() == 1 and wd[i] > WIDE and net.l_k[nx[0]] == LaneNet.Move.UTURN and net.inc[net.dir_node(de)].size() == 1):
		return false                                  # am Ende einer Sackgasse wendet kein Lkw
	# Die wievielte Kante meines Plans ist das? Über die Bahnen gezählt, denn an Plätzen kommt eine Kante auch zweimal vor.
	var pa := path[i]
	var at := -1
	for q in range(pi[i], pa.size()):
		if net.l_de[pa[q]] >= 0:
			at += 1
		if pa[q] == l:
			break
	var p := plan[i]
	if at < 0 or at >= p.size() or p[at] != de:
		p = PackedInt32Array([de])
	else:
		p = p.slice(0, at + 1)
	# unter den Zielen dieses Streifens nach den üblichen Abbiegeanteilen wählen
	var tt := net.turn_to[de]
	var tp := net.turn_p[de]
	var best := net.l_de[net.c_to[nx[0]]]
	var sum := 0.0
	for c in nx:
		var o := net.l_de[net.c_to[c]]
		var k := tt.find(o)
		var w := 0.0 if net.no_way_out(o) or (wd[i] > WIDE and net.no_way_wide(o)) else 0.02 + (tp[k] - (tp[k - 1] if k > 0 else 0.0) if k >= 0 else 0.0)
		sum += w
		if rng.randf() * sum < w:
			best = o
	p.append(best)
	plan[i] = p
	refresh(i)
	st["replan"] += 1
	return true


## Fahrzeug i steht vor der Verbindung an Stelle k seines Wegs und wartet schon zu lange auf die Gasse dahinter (Bahn shut): eine andere
## Ausfahrt nehmen. false = von diesem Streifen aus gibt es keine
func detour(i: int, k: int, shut: int) -> bool:
	var l := lane[i]
	if ext[i] > 0 or mode[i] == GHOST or net.l_de[l] < 0 or k != pi[i] + 1:
		return false
	var best := exit_from(l, shut)
	if best < 0:
		return false
	plan[i] = PackedInt32Array([net.l_de[l], best])
	refresh(i)
	return true


## Eine Ausfahrt von Bahn l, die weder auf Bahn shut führt noch zurück. -1 = keine
func exit_from(l: int, shut: int) -> int:
	var best := -1
	for c in net.l_next[l]:
		var o := net.l_de[net.c_to[c]]
		if net.c_to[c] != shut and o != net.l_de[l] ^ 1 and not net.no_way_out(o) and (best < 0 or rng.randf() < 0.5):
			best = o
	return best


# --- Anmeldungen an Kreuzungen --------------------------------------------------------------------------------
func _announce(i: int, c: int, t: float, sure: bool) -> void:
	var ex := time + 0.42
	if c_w0[c] == i or c_w0[c] < 0 or c_e0[c] < time:
		if c_w0[c] != i and c_w1[c] == i:
			c_w1[c] = -1
		c_w0[c] = i
		c_t0[c] = t
		c_e0[c] = ex
		c_q0[c] = 1 if sure else 0
	elif t < c_t0[c]:
		if c_w1[c] != i or true:
			c_w1[c] = c_w0[c]
			c_t1[c] = c_t0[c]
			c_e1[c] = c_e0[c]
			c_q1[c] = c_q0[c]
		c_w0[c] = i
		c_t0[c] = t
		c_e0[c] = ex
		c_q0[c] = 1 if sure else 0
	elif c_w1[c] == i or c_w1[c] < 0 or c_e1[c] < time or t < c_t1[c]:
		c_w1[c] = i
		c_t1[c] = t
		c_e1[c] = ex
		c_q1[c] = 1 if sure else 0


func _unannounce(i: int) -> void:
	var pa := path[i]
	for k in range(pi[i], mini(pi[i] + 9, pa.size())):
		var c := pa[k]
		if c_w0[c] == i:
			c_w0[c] = c_w1[c]
			c_t0[c] = c_t1[c]
			c_e0[c] = c_e1[c]
			c_q0[c] = c_q1[c]
			c_w1[c] = -1
		elif c_w1[c] == i:
			c_w1[c] = -1


# --- Denken ---------------------------------------------------------------------------------------------------
static func _idm(vi: float, g: float, lv: float, T: float, g0: float, am: float, b: float) -> float:
	var ss := g0 + maxf(0.0, vi * T + vi * (vi - lv) / (2.0 * sqrt(am * b)))
	var z := ss / maxf(g, 0.2)
	var a := am * (1.0 - z * z)
	if a < -0.5 * b and g > 1.2:
		# Knappe Lücke, aber kaum Tempounterschied (jemand ist eingeschert): nicht voll bremsen, sondern den Abstand in Ruhe
		# wiederherstellen. Maßstab ist die Verzögerung, mit der es gerade nicht kracht (Kesting und Treiber, ACC-Modell).
		var dv := maxf(vi - lv, 0.0)
		var c := -dv * dv / (2.0 * maxf(g - 0.8, 0.4))
		if a < c:
			a = c + b * tanh((a - c) / b)
	if g < g0 * 0.6 and lv < vi + 0.5:
		a = minf(a, -2.0)
	return maxf(a, -8.0)


## Beschleunigung, um in d Metern auf vt zu sein; INF = noch nichts zu tun
static func _ease(vi: float, vt: float, d: float, b: float) -> float:
	if vi <= vt:
		return INF if d > 4.0 else maxf((vt - vi) * 1.5, 0.0)
	var dec := (vi * vi - vt * vt) / (2.0 * maxf(d, 0.6))
	if dec > 0.5 * b:
		return -minf(dec, 6.0)
	return 0.0 if dec > 0.34 * b else INF


static func _travel(vi: float, d: float, a: float, vm: float) -> float:
	if d <= 0.0:
		return 0.0
	if vi >= vm:
		return d / maxf(vi, 0.5)
	var t1 := (vm - vi) / a
	var x1 := vi * t1 + 0.5 * a * t1 * t1
	if x1 >= d:
		return (sqrt(vi * vi + 2.0 * a * d) - vi) / a
	return t1 + (d - x1) / vm


func _think(i: int, dt: float) -> void:
	think_n += 1
	var l := lane[i]
	var x := s[i]
	var vi := v[i]
	var am := amax[i]
	var b := bcomf[i]
	var T := tgap[i]
	var g0 := gap0[i]
	var siren := ext[i] == 2
	if g_ex[i] == 1 and x > ln[i] + 0.3:
		_leave_group(i)
	if g_hold[i] >= 0 and not path[i].slice(pi[i]).has(g_hold[i]):
		g_hold[i] = -1
	elif g_hold[i] == l and x > net.c_hold[l] + 0.7:
		g_hold[i] = -1
	var mway := net.l_mw[l]                           # 1 Hauptfahrbahn der Autobahn, 2 Rampe
	var vlim := wish(i, l)
	if mway > 0:
		T = mw.headway(i, l, vi)
		if knd[i] < TRUCK and vi < vlim * 0.8:
			am *= 1.5                                    # auffahren: Beschleunigungsstreifen sind zum Beschleunigen da
	if siren:
		vlim = maxf(vlim, 9.0)                       # mit Blaulicht auch in der Zufahrt nicht im Schritttempo
	var look := clampf(vi * T + vi * vi / (1.5 * b) + 28.0, 38.0, 320.0 if mway == 0 else 520.0)
	if p_len[i] - x < look + 40.0 and p_end[i] == 0 and ext[i] == 0 and mode[i] != GHOST and net.l_de[l] >= 0:
		refresh(i)                                   # lange Kante: weiterplanen, bevor das Ende des Plans in Sicht kommt
	var q := vi / maxf(vlim, 0.5)
	var a := am * (1.0 - q * q * q * q) if q <= 1.0 else -minf((vi - vlim) * 0.8 + 0.1, b)
	if mway == 1 and q > 1.0:
		a = maxf(a, -minf((vi - vlim) * 0.3 + 0.1, 1.3))      # vom Gas gehen, nicht auf der freien Strecke bremsen
	var y := 0
	var ld := -1
	var on_conn := net.l_de[l] < 0
	var blink := 0
	var solid := false                            # Grund ist ein Hindernis von außen, kein Fahrzeug im Fluss
	var rail := false                                # das Hindernis gehört zu einer Straßenbahn
	var due := false                                 # sie kommt erst noch: Davor wartet auch eine Einsatzfahrt
	var al := net.l_al[l] == 1 or alleys.by.has(i)
	if al:
		var ag := alleys.drive(self, i, l, x, vi, am, b)
		if ag < a:
			a = ag
			y = alleys.stop_y
			if y > 0:
				w_on[i] = maxi(alleys.stop_on, -1)
				w_hard[i] = 1
		if mode[i] == FLOW:
			lat_to[i] = al_y[i]
			by_t[i] = time + 1.0
		if al_r[i] == INF:
			al_r[i] = Alleys.aside(self, i)
	elif al_r[i] != INF:
		al_r[i] = INF
	# enge Stellen auf dieser Bahn
	var sl := net.l_slow[l]
	for k in range(0, sl.size(), 2):
		if sl[k] > x - 1.5:
			a = minf(a, _ease(vi, sqrt(alat[i] * sl[k + 1]), sl[k] - x, b))
	# Vordermann auf dieser Bahn
	var j := ahead[i]
	var found := false
	if j >= 0:
		var g := s[j] - ln[j] - x
		var ai := _idm(vi, g, v[j], T, g0, am, b)
		if mway > 0:
			ai = mw.soft(ai, vi, g, j)
		if ai < a:
			a = ai
			y = 1
		ld = j
		found = true
	var js := l_sh[l]
	if js >= 0 and (mode[js] == FREE or lc_from[js] != l or absf(lat[js]) < 1.1):
		js = sh_next[js] if mode[js] != FREE and lc_from[js] == l else -1
		l_sh[l] = js
	for z in 3:
		if js < 0 or mode[js] == FREE or lc_from[js] != l:
			break
		if js != i and absf(lat[js]) >= 1.1:
			var g := _rel_pos(i, js) - ln[js]
			if g < INF and g > -ln[js] - 1.0:
				var ai := _idm(vi, maxf(g, 0.4), v[js], T * 0.6, g0 * 0.6, am, b)
				if mway > 0:
					ai = maxf(mw.soft(ai, vi, g, js), -3.0)      # er ist schon halb hinüber
				if ai < a:
					a = ai
					y = 1
					ld = js
		js = sh_next[js]
	if mway > 0 and not on_conn:
		var az := mw.squeeze(i, l, x, vi)
		if az < a:
			a = az
			y = 1
	_in_way = false
	_inside = false
	_along = blk_side.has(l) and _alongside(l, x, ln[i])
	if l_blk[l] == 1:
		var ab := _block_acc(l, x, 0.0, vi, T, g0, am, b, i)
		if ab < a:
			a = ab
			y = 1
			solid = true
			rail = blk_tram.has(l)
			due = _for_tram
	if blk_side.has(l):
		var ab := _beside(l, x, 0.0, vi, T, g0, am, b, i)
		if ab < a:
			a = ab
			y = 1
			ld = -1
			solid = _behind_tram
			rail = true
			due = false
	if on_conn:
		blink = -1 if net.l_k[l] == LaneNet.Move.LEFT or net.l_k[l] == LaneNet.Move.UTURN else (1 if net.l_k[l] == LaneNet.Move.RIGHT else 0)
		if not found:
			var gs := _sibling_gap(i, l, x, 0.0)
			if gs < INF:
				var ag := _idm(vi, gs, 0.5, T, g0, am, b)
				if ag < a:
					a = ag
					y = 1
					ld = _sj
		if not net.c_merge[l].is_empty():
			var am_ := _merge(i, l, net.len_[l] - x, vi, T, g0, am, b)
			if am_ < a:
				a = am_
				y = 1
				ld = _mj
		var aj := _join(i, l, x, 0.0, vi, T, g0, am, b)
		if aj < a:
			a = aj
			y = 1
			ld = _mj
		var h := net.c_hold[l]
		if h > 0.0 and x < h + 0.6 and not siren and _onc_blocked(i, l, -x, vi):
			var ah := _idm(vi, maxf(h - x, 0.0) + g0, 0.0, 0.8, g0, am, b)
			if ah < a:
				a = ah
				y = 3
	if not net.c_rel[l].is_empty():
		var dz := _cross_ahead(i, l, x, vi, am)
		if dz < INF:
			var az := _idm(vi, dz + g0, 0.0, 0.8, g0, am, b)
			if vi > 1.0 and vi * vi / (2.0 * maxf(dz, 0.3)) > b:
				az = minf(az, -minf(vi * vi / (2.0 * maxf(dz, 0.3)), 7.0))
			if az < a:
				a = az
				y = 3
	# voraus
	var pa := path[i]
	var np := pa.size()
	var k := pi[i] + 1
	var base := net.len_[l] - x
	var cur := l
	var ex := l if net.l_de[l] >= 0 else net.c_to[l]     # letzter Streifen der Hauptfahrbahn auf meinem Weg
	while base < look:
		if k >= np and net.l_mw[cur] > 0 and (ext[i] == 0 or net.map_end(cur)):
			# Autobahn: Am Kartenrand fährt man hinaus (_advance), und wer seine Ausfahrt verpasst, fährt weiter. Gehalten wird nie.
			if p_end[i] == 1 and not net.map_end(cur):
				p_end[i] = 0                              # inzwischen ist die Nachbarkachel da, es geht weiter
				refresh(i)
			elif p_end[i] == 0 and base < vi * 2.0 + 25.0:
				_follow_lane(i, cur)
			break
		if k >= np:
			# Zu spät für den Streifenwechsel: Dann geht es eben dorthin, wohin dieser Streifen führt, und zwar ohne Halt.
			# Wer hier stehen bliebe, sperrte die Ausfahrt der Kreuzung für alle dahinter.
			if base < 14.0 and (on_conn or net.len_[l] - x < 8.0 or wait[i] > 2.0) and _follow_lane(i, cur):
				break
			# Bahn führt nicht weiter: Sackgasse oder falscher Streifen
			var ae := _idm(vi, base + g0 - 0.6, 0.0, 0.9, g0, am, b)
			if vi > 1.5 and (dl[i] > d0[i] + 4.0 or dr[i] > d0[i] + 4.0) and net.l_de[l] >= 0:
				# Der Nachbarstreifen führt weiter: erst spät bremsen, sonst reißt neben mir die Lücke auf, die ich brauche
				ae = _ease(vi, 0.0, maxf(base - 4.0, 0.5), b * 0.9)
			if ae < a:
				a = ae
				y = 5
			break
		var nl := pa[k]
		if not found:
			j = l_first[nl]
			if j >= 0 and j != i:
				var g := base + s[j] - ln[j]
				var ai := _idm(vi, g, v[j], T, g0, am, b)
				if ai < a:
					a = ai
					y = 1
				ld = j
				found = true
		if base < 30.0:
			# ragt dort noch jemand aus dem Nachbarstreifen herein?
			js = l_sh[nl]
			if js >= 0 and js != i and mode[js] != FREE and lc_from[js] == nl and absf(lat[js]) >= 1.1 and net.l_de[lane[js]] >= 0:
				var g := base + s[js] * net.len_[nl] / net.len_[lane[js]] - ln[js]
				if g > -ln[js]:
					var ai := _idm(vi, maxf(g, 0.4), v[js], T * 0.6, g0 * 0.6, am, b)
					if ai < a:
						a = ai
						y = 1
						ld = js
		if net.l_de[nl] < 0:
			if base < 30.0 and (not found or ld == j):
				var gs := _sibling_gap(i, nl, 0.0, base)
				if gs < INF:
					var ag := _idm(vi, gs, 0.5, T, g0, am, b)
					if ag < a:
						a = ag
						y = 1
						ld = _sj
			if al and alleys.halts_on(i, cur):
				break                                         # vorher ist in einer Lücke Schluss
			var ds := base - (net.len_[cur] - net.l_stop[cur])
			if blink == 0 and base < maxf(45.0, vi * 3.5):
				var mv := net.l_k[nl]
				blink = -1 if mv == LaneNet.Move.LEFT or mv == LaneNet.Move.UTURN else (1 if mv == LaneNet.Move.RIGHT else 0)
			var w := _must_stop(i, nl, cur, ds, base, k, vi, dt)
			if net.l_al[net.c_to[nl]] == 1:
				if w > 0:
					alleys.give_back(self, i, k)
				elif base < maxf(vi * vi / (1.4 * b) + vi * 0.6 + 8.0, 14.0):
					w = alleys.enter(self, i, k, ds, vi)
			if net.l_ph[cur] >= 0:
				# Wer sich zum Fahren entschließt, ist sofort angemeldet: So fahren nie zwei gleichzeitig in dieselbe Lücke
				if w == 0 and sig_l[i] != cur and base < vi * vi / (2.0 * b) + 2.5:
					_enter_group(i, cur)
				elif w > 0 and sig_l[i] == cur:
					_leave_group(i)
			if w > 0:
				var gd := maxf(ds, 0.0) if ds > -1.2 else base
				var as_ := _idm(vi, gd + g0 - 0.35, 0.0, 0.8, g0, am, b)
				if vi > 1.0 and vi * vi / (2.0 * maxf(gd, 0.3)) > b:
					as_ = minf(as_, -minf(vi * vi / (2.0 * maxf(gd, 0.3)), 8.0))
				if as_ < a:
					a = as_
					y = w
				if not found and k + 1 < np and net.len_[nl] < 9.0:
					# Hinter einer kurzen Verbindung kann einer stehen, dessen Heck bis über meine Haltelinie zurückragt
					j = l_first[pa[k + 1]]
					if j >= 0 and j != i:
						var g := base + net.len_[nl] + s[j] - ln[j]
						var ai := _idm(vi, g, v[j], T, g0, am, b) if g < gd + g0 else INF
						if ai < a:
							a = ai
							y = 1
							ld = j
				break
			if net.c_open[nl] == 0:
				if net.l_ph[cur] < 0 and net.l_lvl[cur] < 3 and base > 0.5:
					# gleichrangig oder wartepflichtig: langsam heranfahren und schauen
					a = minf(a, _ease(vi, 6.2 if net.l_lvl[cur] == 2 else 4.8, base, b))
				var arr := _travel(vi, base, am, maxf(vlim, 3.0))
				if arr < 9.0 and not (vi < 0.5 and (y == 1 or why[i] == 1)):   # wer hinter einem Stehenden steht, kommt noch nicht
					_announce(i, nl, time + arr, base < vi * vi / (2.0 * b) + 1.5)
				var h := net.c_hold[nl]
				if h > 0.0 and base < 40.0 and _onc_blocked(i, nl, base, vi):
					var ah := _idm(vi, base + h + g0, 0.0, 0.8, g0, am, b)
					if ah < a:
						a = ah
						y = 3
			if base < 25.0:
				var aj := _join(i, nl, 0.0, base, vi, T, g0, am, b)
				if aj < a:
					a = aj
					y = 1
					ld = _mj
			if not net.c_merge[nl].is_empty():
				var am_ := _merge(i, nl, base + net.len_[nl], vi, T, g0, am, b)
				if am_ < a:
					a = am_
					y = 1
					ld = _mj
		if l_blk[nl] == 1:
			var ab := _block_acc(nl, 0.0, base, vi, T, g0, am, b, i)
			if ab < a:
				a = ab
				y = 1
				solid = true
				rail = blk_tram.has(nl)
				due = _for_tram
		if blk_side.has(nl):
			var ab := _beside(nl, 0.0, base, vi, T, g0, am, b, i)
			if ab < a:
				a = ab
				y = 1
				ld = -1
				solid = _behind_tram
				rail = true
				due = false
		if net.l_de[nl] >= 0 and base < 20.0 and (on_conn or net.l_ph[l] == -2) and not net.c_rel[nl].is_empty():
			# Kurzes Bahnstück auf dem Platz: vorher schauen, ob dort gerade jemand quert. Mit der Front schon darauf ist es zu spät
			var dz := _cross_ahead(i, nl, -base, vi, am)
			if dz < INF:
				var az := _idm(vi, dz + g0, 0.0, 0.8, g0, am, b)
				if az < a:
					a = az
					y = 3
		var vn := wish(i, nl)
		var bq := b
		if mway == 1:
			if net.l_mw[nl] == 1 and net.l_de[nl] >= 0:
				ex = nl
			elif net.l_mw[nl] == 2 and net.de_n[net.l_de[ex]] > net.de_n[net.l_de[l if net.l_de[l] >= 0 else net.c_to[l]]]:
				bq = b * 1.5                              # noch nicht auf dem Verzögerungsstreifen: erst dort bremsen
		if vn < vlim:
			a = minf(a, _ease(vi, vn, base, bq) if mway != 1 or net.l_mw[nl] != 1 else maxf(_ease(vi, vn, base, b), -1.5))
		sl = net.l_slow[nl]
		for kk in range(0, sl.size(), 2):
			a = minf(a, _ease(vi, sqrt(alat[i] * sl[kk + 1]), base + sl[kk], bq))
		base += net.len_[nl]
		cur = nl
		k += 1
	if net.l_tight[l] > 0 and wd[i] > WIDE:
		var gt := _tight_gap(i, l, x, vi)
		if gt < INF:
			var at := maxf(_idm(vi, maxf(gt, 0.4), v[_tj], T, g0, am, b), -b * 1.5)
			if at < a:
				a = at
				y = 1
				ld = _tj
	# jemanden einscheren lassen
	var cj := coop[i]
	if cj >= 0:
		if mode[cj] == FREE or lc_d[cj] == 0:
			coop[i] = -1
		else:
			var gc := _rel_pos(i, cj) - ln[cj]
			if gc > -ln[cj] and gc < 40.0:
				a = minf(a, maxf(_idm(vi, maxf(gc, 0.5), v[cj], T * 0.6, g0, am, b), -1.8))
			else:
				coop[i] = -1
	if not on_conn and goal_l[i] < 0 and (net.l_left[l] >= 0 or net.l_right[l] >= 0):
		a = mw.lanes(i, l, x, vi, a, dt) if mway == 1 else _lanes(i, l, x, vi, a, ld, dt)
		if lc_d[i] != 0:
			blink = lc_d[i]
	if al:
		var off := Alleys.aside(self, i)
		if absf(al_y[i] - off) > 0.4:
			blink = 1 if al_y[i] > off else -1
	elif absf(lat[i]) > 0.5 and mode[i] != GUIDED and mw.jam[i] < 3.0:
		blink = 1 if lat[i] < 0.0 else -1
	if mway == 1 and not on_conn:
		var cy := mw.corridor(i, l, vi, dt)
		if cy != 0.0:
			lat_to[i] = cy
			by_t[i] = time + 1.5
	elif mw.jam[i] > 0.0:
		mw.jam[i] = 0.0
	if goal_l[i] == l:
		# einparken: Blinker, langsamer werden, neben der Lücke zum Rand ziehen und anhalten
		var gd := goal_s[i] - x
		a = minf(a, minf(_ease(vi, 2.3, gd - 13.0, b * 0.8), _ease(vi, 0.0, maxf(gd, 0.05), 1.0)))
		if gd < 13.0:
			a = minf(a, (2.3 - vi) * 1.5) if gd > 0.15 else -1.5
			lat_to[i] = goal_y[i]
			by_t[i] = time + 30.0
		if gd < 45.0:
			blink = 1
	if mway == 1:
		# Warnblinker: beim harten Bremsen vor einem Hindernis oder Stauende und solange dahinter noch Schnelle ankommen
		if y == 1 and vi > 12.0 and a < -2.6 or solid and vi < 12.0:
			mw.haz[i] = time + 4.0
		if mw.haz[i] > time and lc_d[i] == 0 and lat[i] == lat_to[i]:
			blink = 2
	ind[i] = blink
	if (y == 3 or y == 4) and vi < 0.5:
		pat[i] += dt
		if pat[i] > 5.0 and fmod(pat[i], 1.0) < dt and not al and not alleys.waits.has(i):
			_untie(i)                                     # in engen Straßen entscheidet Alleys, wer zuerst fährt
	elif vi > 1.5 or y == 2:
		pat[i] = 0.0
	if not squeeze.is_empty() and squeeze.has(i):
		var at: Array = squeeze[i]
		if float(at[1]) < time or mode[at[0]] == FREE:
			squeeze.erase(i)                              # sonst führe er sein Leben lang Schritttempo
		else:
			a = minf(a, (1.5 - vi) * 1.5)                 # Vorbeischieben nur im Schritttempo
			if not hidden_at(i) and _grazes(i, at[0]):
				a = minf(a, -b)                            # Vor den Augen des Spielers fährt niemand durch einen anderen
				st["ring_sicht"] = int(st.get("ring_sicht", 0)) + 1
	why[i] = y
	lead[i] = ((-3 if due else -2) if solid else ld) if y == 1 else -1
	cmd[i] = a
	if solid and not rail and mode[i] == FLOW and vi < 0.5 and mway != 1:      # auf der Autobahn nie vorbeischieben, dort kommt von hinten jemand
		pat[i] += dt
		if pat[i] > 5.0 + 6.0 * (1.0 - temper[i]) and net.l_de[l] >= 0 and _free_beside(i, l, x):
			by_t[i] = time + 14.0
			lat_to[i] = -2.7
			pat[i] = 0.0


const TIGHT_ROOM := 9.0                      # so viel Weg braucht ein stehendes breites Fahrzeug noch zum Hinüberziehen
const WIDE := 2.3                             # ab dieser Breite (m) gilt ein Fahrzeug als breit: Busse und Lkw
var _tj := -1


## Engstelle: Ist auf einem Nachbarstreifen schon ein breites Fahrzeug weiter vorn, bleibt dieses dahinter. Rückgabe: Platz bis zu
## dessen Heck (das Fahrzeug steht in _tj), INF = niemand. Vor der Engstelle darf es noch bis an ihren Anfang heranfahren.
func _tight_gap(i: int, l: int, x: float, vi: float) -> float:
	var room := 0.0
	if net.l_tight[l] == 1:
		if pi[i] + 1 >= path[i].size() or net.l_tight[path[i][pi[i] + 1]] < 2:
			return INF
		room = net.len_[l] - x
	var p := net.at(l, x)
	var h := net.dir_at(l, x)
	var best := INF
	for t in net.tight_l:
		var j := l_first[t]
		while j >= 0:
			if j != i and t != l and wd[j] > WIDE and mode[j] != GHOST:
				var q := net.at(t, s[j])
				var d := (q.x - p.x) * h.x + (q.z - p.z) * h.y
				if (d > 0.05 or (d > -0.05 and j < i)) and d - ln[j] < best and not (vi < 0.5 and _waits_for(j, i, true)):
					best = d - ln[j]
					_tj = j
			j = ahead[j]
	return maxf(best, room) if best < INF else INF


func _rel_pos(i: int, j: int) -> float:
	## Abstand Front zu Front, wenn j auf einem Nachbarstreifen derselben Kante fährt
	var a := lane[i]
	var b := lane[j]
	if net.l_de[a] >= 0 and net.l_de[a] == net.l_de[b]:
		return s[j] * net.len_[a] / net.len_[b] - s[i]
	return INF


## Hindernisse von außen auf Bahn l. Tempo -99 kennzeichnet den Fahrweg einer nahenden Straßenbahn: davor warten, wer schon
## darauf steht, räumt ihn. Tempo -98 ist der Streifen neben einer haltenden Bahn, solange dort Fahrgäste über die Fahrbahn
## gehen: ebenso, aber gebremst wird nur, wenn es ohne Vollbremsung noch reicht.
func _block_acc(l: int, x: float, base: float, vi: float, T: float, g0: float, am: float, b: float, i: int) -> float:
	var r := INF
	_for_tram = false
	var o: PackedFloat32Array = blk.get(l, PackedFloat32Array())
	for k in range(0, o.size(), 3):
		if o[k + 1] <= x:
			if base == 0.0 and o[k + 2] < -98.5 and o[k + 1] > maxf(x - ln[i], net.len_[l] - 0.8):
				_in_way = true                        # mein Heck steht noch darin
			continue
		var g := base + o[k] - x
		if o[k + 2] < -90.0:
			# Dieselbe Grenze wie in _clear_first: Wer für die Bahn schon im Weg steht, muss auch selbst weiterfahren
			var edge := -0.3 if o[k + 2] < -98.5 else -0.6
			if must_go[i] > time and o[k + 2] < -98.5 and g < 1.0:
				_inside = true                        # sie wartet schon auf mich
				continue
			if g < edge and base == 0.0 and o[k + 2] < -98.5:
				_inside = true
				_in_way = _in_way or o[k + 1] > net.len_[l] - 0.8
			elif _in_way and base > 0.0 and o[k] < 0.8 and base < 4.0:
				continue                              # ich stehe schon im Fahrweg, das hier ist seine Fortsetzung: räumen
			if g >= edge and (g > 0.6 or vi < 3.0) and vi * vi / (12.0 if o[k + 2] < -98.5 else 6.0) < g + 1.0:
				# Das gesperrte Stück gilt für die Breite eines Pkw. Wo Straße und Gleis sich schräg schneiden, ragt die Ecke eines
				# Busses oder Lkw weiter vor, und zwar umso mehr, je flacher der Winkel ist.
				var room := 0.6
				if wd[i] > WIDE:
					room += clampf((wd[i] * 0.5 - 0.75) / maxf(flat.get(l, 1.0), 0.15), 0.5, 3.0) if o[k + 2] < -98.5 else 0.5
				var h := _idm(vi, g + g0 - room, 0.0, 0.8, g0, am, b)
				if h < r:
					r = h
					_for_tram = o[k + 2] < -98.5
			continue
		if by_t[i] > time and o[k + 2] < 1.0 and not blk_tram.has(l):
			# fährt gerade daran vorbei: erst ausscheren, dann langsam entlang
			var out := lat[i] < -1.9
			r = minf(r, (4.0 - vi) if out else ((1.8 - vi) if g > 1.0 else -vi * 2.0))
			continue
		if _along and blk_tram.has(l):
			# Mein Streifen führt gleich auf das Gleis und die Bahn ist noch neben mir: davor stehen bleiben, bis sie vorbei ist
			r = minf(r, _idm(vi, maxf(g, 0.1), 0.0, 0.5, g0 * 0.5, am, b))
			continue
		if net.l_mw[l] == 1 and o[k + 2] < 1.0:
			g = maxf(g - STAND_OFF, 0.3)               # so weit davor, dass der Wagen noch auf den Nachbarstreifen hinüberkommt
		var h := _idm(vi, g, maxf(o[k + 2], 0.0), T, g0, am, b)
		if h < r:
			r = h
			_for_tram = false
	return r


const STAND_OFF := 11.0


var _for_tram := false                        # gehalten wird, weil gleich eine Straßenbahn kommt


const PASS_AIR := 0.2                         # so viel Luft (m) braucht ein Fahrzeug neben dem Wagenkasten, sonst bleibt es dahinter
const PASS_SLOW := 0.55                       # darunter fährt es nur langsam vorbei
var _behind_tram := false
var _along := false                           # das gerade betrachtete Fahrzeug fährt neben einer Straßenbahn
var _inside := false                          # es steht im Fahrweg einer nahenden
var _in_way := false                          # und dieser reicht bis auf die nächste Bahn


func _alongside(l: int, x: float, L: float) -> bool:
	var o: PackedFloat32Array = blk_side[l]
	for k in range(0, o.size(), 5):
		if o[k + 2] > -90.0 and o[k] < x - 0.3 and o[k + 1] > x - L:
			return true
	return false


## Fahrstreifen neben einer Straßenbahn. Ob man vorbeikommt, entscheidet die eigene Breite: Bei wenig Platz geht es nur langsam
## vorbei, bei zu wenig wartet man dahinter. Wird es erst voraus zu eng (Kurve, der Streifen führt auf das Gleis), hält man vor
## dieser Stelle. Tempo -99 ist eine Stelle, die die Bahn erst noch erreicht.
func _beside(l: int, x: float, base: float, vi: float, T: float, g0: float, am: float, b: float, i: int) -> float:
	var r := INF
	_behind_tram = false
	var o: PackedFloat32Array = blk_side[l]
	for k in range(0, o.size(), 5):
		# Wer noch vom Gleis herüberzieht, ist näher am Wagenkasten, als sein neuer Streifen liegt
		var air := o[k + 3] - wd[i] * 0.5 + minf(lat[i] * o[k + 4], 0.0)
		if o[k + 1] <= x or (air >= PASS_SLOW and o[k + 4] != 0.0):
			continue
		var g := base + o[k] - x
		var h := INF
		if o[k + 4] == 0.0:
			# Vor dem Abbiegen schwenkt die hintere Ecke nach außen (_bow_out): Sie liegt um den Überhang hinter der Achse
			if air >= minf(sqrt(ln[i] * ln[i] * 0.036 + wd[i] * wd[i] * 0.25) - wd[i] * 0.5 + 0.15, 1.5) or g < 0.0 or must_go[i] > time:
				continue
			if vi * vi / 6.0 < g + 1.0:
				h = _idm(vi, g + g0 - 0.6, 0.0, 0.8, g0, am, b)
		elif air >= PASS_AIR:
			if o[k + 2] > -90.0:
				var e := _ease(vi, maxf(o[k + 2] + 2.2, 5.5), maxf(g, 1.0), b)
				if e < r:
					r = e
					_behind_tram = false
			continue
		elif o[k + 2] < -90.0:
			if _inside:
				continue                              # erst heraus aus ihrem Weg, sie wartet darauf
			if g > -0.6 and (g > 0.6 or vi < 3.0) and vi * vi / 6.0 < g + 1.0:
				h = _idm(vi, g + g0 - 0.6, 0.0, 0.8, g0, am, b)
		elif g > 0.0:
			h = _idm(vi, g, 0.0, 0.5, g0 * 0.5, am, b) if _along else _idm(vi, g, maxf(o[k + 2], 0.0), T, g0, am, b)
		else:
			h = (1.5 - vi) * 1.5 if air > 0.02 else -5.0       # steckt schon darin: höchstens kriechen
		if h < r:
			r = h
			_behind_tram = true
	return r


## Passt Fahrzeug i auf Bahn l neben die Straßenbahnen, die dort gerade sind?
func _fits_beside(i: int, l: int, from: float, to: float) -> bool:
	var o: PackedFloat32Array = blk_side.get(l, PackedFloat32Array())
	for k in range(0, o.size(), 5):
		if o[k + 1] > from and o[k] < to and o[k + 3] - wd[i] * 0.5 < PASS_AIR:
			return false
	return true


## Gegenfahrbahn oder linker Nachbarstreifen frei, um an einem Hindernis vorbeizufahren?
func _free_beside(i: int, l: int, x: float) -> bool:
	if net.l_left[l] >= 0 or net.l_al[l] == 1:
		return false                                  # dort hilft der Fahrstreifenwechsel, und in der Gasse ist kein Platz
	var de := net.l_de[l] ^ 1
	if de >= net.de_lane.size() or net.de_lane[de] < 0:
		return true
	var ll := net.de_lane[de] + net.de_n[de] - 1    # innerer Gegenstreifen
	var y := net.len_[l] - x                         # meine Stelle, von dort aus gesehen
	var j := l_first[ll]
	while j >= 0:
		if s[j] - ln[j] < y + 6.0 and s[j] > y - 60.0:
			return false
		j = ahead[j]
	if rail_soon.has(ll):
		return false                                  # auf dem Gegengleis kommt eine Bahn
	return l_blk[ll] == 0 or i < 0


func _sibling_gap(i: int, c: int, x: float, base: float) -> float:
	## Heck eines Abbiegers, der dieselbe Bahn eben verlassen hat und sie seitlich noch nicht geräumt hat
	var r := INF
	var f := net.c_from[c]
	if f < 0:
		return r
	for o in net.l_next[f]:
		if o == c:
			continue
		var j := l_first[o]
		var tail := 0.0
		if j >= 0:
			tail = s[j] - ln[j]
		else:
			# schon auf der Folgebahn, das Heck steckt aber noch in der Verbindung
			j = c_last[o]
			if j < 0 or mode[j] == FREE or lane[j] != net.c_to[o]:
				continue
			tail = net.len_[o] + s[j] - ln[j]
		# (bin ich noch davor, ist er auf jeden Fall vor mir, auch wenn erst seine Front auf dem anderen Bogen steht)
		if j != i and (base > 0.0 or tail + ln[j] > x + 0.5) and tail < _apart(c, o) and base + tail - x < r:
			r = base + tail - x
			_sj = j
		# Spitz zurück abbiegende Bögen holen erst aus und schneiden meinen Weg weiter vorn noch einmal. Wer vor mir abgebogen
		# ist, muss dort erst mit dem Heck durch sein.
		var w := _recross(c, o)
		if w.x < 0.0 or base + w.z - x < 0.3 or base + w.z - x >= r:
			continue
		var vi := v[i]
		var ta := _travel(vi, base + w.z - x, amax[i], maxf(vi, 8.0))
		while j >= 0:
			var t := s[j] - ln[j] + (net.len_[o] if lane[j] != o else 0.0)
			if j != i and mode[j] != GHOST and (base > 0.0 or t + ln[j] > x + 0.5) and t < w.y + 0.3 \
					and (w.y + 0.3 - t) / maxf(v[j], 0.7) > ta - 0.3:
				r = base + w.z - x - 0.4
				_sj = j
				break
			j = ahead[j] if lane[j] == o else -1
	return r


## Kreuzt Verbindung o, die im selben Streifen beginnt, den Weg c nach dem Auseinanderlaufen noch einmal? (Anfang, Ende auf o,
## Anfang auf c), x < 0 = nein
func _recross(c: int, o: int) -> Vector3:
	var k := Vector2i(c, o)
	if _recross_c.has(k):
		return _recross_c[k]
	var res := Vector3(-1.0, 0.0, 0.0)
	var L := net.len_[o]
	var d := _apart(c, o) + 2.0
	while d <= L:
		var p := net.at(o, d)
		var q := net.project(c, p.x, p.z)
		var m := net.at(c, q.x)
		if q.x > 0.5 and Vector2(p.x - m.x, p.z - m.z).length() < 1.95:
			res = Vector3(d if res.x < 0.0 else res.x, d, q.x if res.x < 0.0 else minf(res.z, q.x))
		d += 0.7
	# Reicht das gemeinsame Stück bis ans Ende, liegt auch der Anfang der Ausfahrt noch in meinem Weg
	if res.x >= 0.0 and res.y > L - 0.8 and net.c_to[c] != net.c_to[o]:
		res.y = L + 1.5
	elif res.x >= 0.0 and net.c_to[c] == net.c_to[o]:
		res.x = -1.0
	_recross_c[k] = res
	return res


var _recross_c := {}


var _sj := -1                                 # wer beim letzten _sibling_gap im Weg stand
var _apart_c := {}


## Wie weit zwei Verbindungen vom selben Streifen zusammen laufen, bis zwei Wagen nebeneinander Platz haben
func _apart(c: int, o: int) -> float:
	var k := Vector2i(mini(c, o), maxi(c, o))
	if _apart_c.has(k):
		return _apart_c[k]
	var d := 1.5
	var m := minf(net.len_[c], net.len_[o])
	while d < m:
		var p := net.at(c, d)
		var q := net.at(o, d)
		if Vector2(p.x - q.x, p.z - q.z).length() > 2.35:
			break
		d += 1.0
	_apart_c[k] = d
	return d


var _mj := -1                                 # Vordermann im Reißverschluss
var _mg := 0.0
var _mv := 0.0


func _merge(i: int, c: int, dm: float, vi: float, T: float, g0: float, am: float, b: float) -> float:
	## Reißverschluss: wer im anderen zulaufenden Streifen vor mir liegt, ist mein Vordermann
	if dm > 130.0:
		return INF
	_mg = INF
	var mine := net.c_from[c]
	for o in net.c_merge[c]:
		var lo := net.len_[o]
		if net.l_mw[c] == 1 and mine >= 0 and net.l_end[mine] == 0 and dm > 40.0:
			var other := net.c_from[o]
			if other >= 0 and (net.l_end[other] > 0 or net.l_mw[other] == 2):
				continue                             # wer auffährt, wartet auf die Lücke. Erst ganz am Ende gilt das Reißverschlussverfahren
		_merge_scan(i, o, o, lo, dm)
		var f := net.c_from[o]
		var d := lo + net.len_[f]
		_merge_scan(i, o, f, d, dm)
		# kurze Bahnen: noch zwei Stück weiter zurück
		var guard := 0
		while d < dm and guard < 2 and not net.l_prev[f].is_empty():
			guard += 1
			var pc := net.l_prev[f][0]
			d += net.len_[pc]
			_merge_scan(i, o, pc, d, dm)
			f = net.c_from[pc]
			if f < 0:
				break
			d += net.len_[f]
			_merge_scan(i, o, f, d, dm)
	if _mg == INF:
		return INF
	var a := _idm(vi, maxf(_mg, 0.4), _mv, T * 0.7, g0, am, b)
	if net.l_mw[c] == 1 and mine >= 0 and net.l_end[mine] == 0:
		return maxf(a, -2.0)                          # auf dem durchgehenden Streifen geht man vom Gas, mehr nicht
	return maxf(a, -b * 1.25) if dm > 20.0 else maxf(a, -6.0)


## Fahrzeuge auf Bahn l, die über Verbindung o einfädeln. lo = Weg vom Anfang der Bahn l bis zum gemeinsamen Punkt
func _merge_scan(i: int, o: int, l: int, lo: float, dm: float) -> void:
	var j := l_last[l]
	var guard := 0
	while j >= 0 and guard < 7:
		guard += 1
		var dj := lo - s[j]
		if dj > dm:
			return
		# Wer drüben bei Rot oder in einer Schlange steht, kommt jetzt nicht: Ihm den Vortritt zu lassen hielte beide Ströme auf
		var still := v[j] < 0.5 and (why[j] >= 2 or (l != o and dj > net.len_[o] + 3.0))
		if (dj < dm or j < i) and j != i and not still and dm - dj - ln[j] < _mg:
			var pj := path[j]
			if (l == o or pj.slice(pi[j], pi[j] + 6).has(o)) and not (v[j] < 0.5 and v[i] < 0.5 and _waits_for(j, i, true)):
				_mg = dm - dj - ln[j]
				_mv = v[j]
				_mj = j
		j = behind[j]


## Auf der Kreuzung: Wer auf einer anderen Verbindung schon weiter vorn in denselben Streifen mündet, ist mein Vordermann, auch
## wenn ich Vorrang habe. x = Ort auf der Verbindung c, base = Weg bis zu ihrem Anfang. Solange sich die Bögen noch nicht nahe
## sind, genügt es, vor der gemeinsamen Stelle zu halten.
func _join(i: int, c: int, x: float, base: float, vi: float, T: float, g0: float, am: float, b: float) -> float:
	var r := net.c_rel[c]
	var to := net.c_to[c]
	var dm := base + net.len_[c] - x
	var best := INF
	var vj := 0.0
	for q in r.size():
		var d := r[q]
		if net.c_to[d] != to:
			continue
		var j := l_first[d]
		while j >= 0:
			var dj := net.len_[d] - s[j]
			# Wer schon auf seinem Bogen rollt und die Mündung vor mir erreicht, zählt auch vor der Engstelle: Sonst fällt er
			# mir erst auf, wenn nur noch eine Vollbremsung hilft
			var first := dj < dm - 0.05 or (dj < dm + 0.05 and j < i)
			var seen := s[j] > net.c_rel_b[c][q] - 0.5
			if not seen and s[j] > 1.0 and v[j] > 1.0:
				var za := net.c_rel_a[c][q] - x - 0.3
				if base > 0.0:
					seen = dj * maxf(vi, 2.0) < dm * maxf(v[j], 2.0)
				elif za > 0.0:
					# Beide sind schon auf ihrem Bogen und noch vor der Engstelle. Einigen sie sich erst darin, stehen sie nebeneinander.
					# Es weicht, wer noch halten kann, sonst der Hintere. Die Regel ist gegenseitig, also weicht immer genau einer.
					seen = true
					var mine := vi * vi < 10.0 * za
					if mine != (v[j] * v[j] < 10.0 * (net.c_rel_b[c][q] - s[j] - 0.3)):
						first = mine
			if j != i and mode[j] != FREE and seen and first:
				var g := maxf(dm - dj - ln[j], base + net.c_rel_a[c][q] - x - 0.3)
				if g < best:
					best = g
					vj = v[j]
					_mj = j
			j = ahead[j]
	if best == INF:
		return INF
	return maxf(_idm(vi, maxf(best, 0.3), vj, T * 0.7, g0 * 0.7, am, b), -6.0)


func _must_stop(i: int, c: int, from: int, ds: float, base: float, k: int, vi: float, dt: float) -> int:
	## Vor dieser Verbindung halten? 0 nein, sonst Grund (2 Ampel, 3 Vorfahrt, 4 Rückstau)
	var ph := net.l_ph[from]
	var siren := ext[i] == 2
	if ph >= 0 and ds > -1.2:
		var sg := SignalCtl.state(net.l_ctl[from], ph, sig_t)
		if sg == SignalCtl.RED or sg == SignalCtl.RED_YELLOW:
			if siren:
				if vi > 4.5:
					return 2 if ds < vi * vi / 5.0 else 0
			elif not (vi > 3.0 and vi * vi / 13.0 > maxf(ds, 0.0) + 0.4):
				return 2
		elif sg == SignalCtl.YELLOW and not siren:
			# Der Entschluss zu halten gilt bis zum Ende der Phase. Sonst wird aus sanftem Bremsen ein zu langer Bremsweg, der Fahrer
			# gibt wieder Gas und kommt bei Rot über die Linie.
			if ds > vi * vi / (2.0 * yel[i]) + (0.4 if vi > 3.0 else 0.0) or (amber[i] == from and ds > vi * vi / 12.0):
				amber[i] = from
				return 2
		elif amber[i] == from:
			amber[i] = -1
	if net.c_open[c] == 1:
		return 0
	if net.l_sign[from] == 2 and stop_ok[i] != from and not siren:
		if vi < 0.3 and base < 3.5:
			stop_t[i] += dt
			if stop_t[i] > 0.7:
				stop_ok[i] = from
				stop_t[i] = 0.0
		return 3
	if base > maxf(vi * vi / (1.4 * bcomf[i]) + vi * 0.6 + 6.0, 14.0):
		return 0                                     # noch weit genug weg, um später zu entscheiden
	if not siren and _square_full(c):
		w_on[i] = -1
		return 4
	# Auch ohne Ampel und nach langem Warten fährt niemand in eine Kreuzung ein, in der er stehen bliebe: Er versperrte sonst
	# anderen den Weg, bis sich die ganze Schlange dahinter bewegt. Warten alle im Kreis, löst _untie das auf.
	if vi < 0.5 and base < 3.5 and pat[i] > EAGER_T and ph_free(c) and not alleys.waits.has(i):
		_plead(i, c)
	if not siren and free_t[i] < time and _lets_in(i, c, ds, vi):
		return 3
	if free_t[i] < time and _exit_full(i, k):
		return 4
	if ph >= 0:
		if _group_busy(i, net.l_grp[from], k, base, vi, false):
			return 3
	elif ph == -2 and sig_l[i] >= 0 and _group_busy(i, net.l_grp[sig_l[i]], k, base, vi, true):
		return 3
	if _yield(i, c, base, vi, net.c_hold[c] > 0.0, false):
		return 3
	return 0


func _exit_full(i: int, k: int) -> bool:
	## Kreuzung freihalten: Wo käme ich zum Stehen, wenn ich jetzt einfahre? Liegt dann eine fremde Fahrlinie unter dem
	## Wagen, bleibe ich vor der Kreuzung. Gilt auch über mehrere Knoten einer großen Kreuzung hinweg.
	var pa := path[i]
	var L := ln[i]
	var off := 0.0
	var shift := 0.0
	var xs := -INF
	var stop := INF
	# Ohne Ampel wartet man auch dann vor der Kreuzung, wenn man noch vor der fremden Fahrlinie zum Stehen käme: Sonst rückt in einer
	# zähen Schlange einer nach dem anderen hinein, und der Querverkehr kommt nie durch.
	var free := ph_free(pa[k])
	var queue := false
	for q in range(k, mini(k + 14, pa.size())):
		var t := pa[q]
		if l_blk[t] == 1:
			var o: PackedFloat32Array = blk.get(t, PackedFloat32Array())
			for z in range(0, o.size(), 3):
				if o[z + 2] < 1.5:
					stop = minf(stop, off + o[z] - 1.5 - shift)
		var j := l_first[t]
		while j >= 0:
			if j != i:
				if v[j] < 2.0 or (v[j] < 5.0 and cmd[j] < -0.7):
					stop = minf(stop, off + s[j] - ln[j] - 1.6 - shift)
					w_on[i] = j
					w_hard[i] = 1
					queue = free and cmd[j] < 0.4         # wer gerade anfährt, macht gleich Platz
					break
				shift += ln[j] + 2.0
			j = ahead[j]
		if net.l_de[t] < 0 or net.l_ph[t] == -2:
			var r := net.c_rel[t]
			var ra := net.c_rel_a2[t]
			for z in r.size():
				if net.c_to[r[z]] != net.c_to[t] and (queue or off + net.c_rel_a[t][z] < stop):
					xs = maxf(xs, off + ra[z])
		if stop < INF:
			break
		off += net.len_[t]
		if net.l_de[t] >= 0 and net.l_ph[t] != -2:
			if net.l_ph[t] >= 0:
				# Nicht die Farbe von jetzt zählt, sondern die bei meiner Ankunft: Sonst stehe ich nach dem Umschalten mitten drin
				var sg := SignalCtl.state(net.l_ctl[t], net.l_ph[t], sig_t + maxf(off, 0.0) / maxf(v[i], 7.0) + (1.5 if v[i] < 1.0 else 0.0))
				# Liegen zwei Ampeln so, dass die hintere immer gerade rot wird, käme sonst nie jemand weiter (Zufahrt zur Akademiestraße).
				# Nach einem vollen Umlauf zählen deshalb nur noch die Wagen, die wirklich im Weg stehen
				if (sg == SignalCtl.RED or sg == SignalCtl.YELLOW) and wait[i] <= SignalCtl.cycle_of(net.l_ctl[t]):
					stop = off - net.len_[t] + net.l_stop[t] - shift
					break
			if off - shift - L > xs + 0.3:
				return false
	return stop < INF and stop - L < xs + 0.3


## Räumen und Reihenfolge in einer Ampelanlage, auch wenn sie aus mehreren Knoten besteht. Vor der Haltelinie: Kreuzt noch
## jemand, der schon darin ist, meinen Weg und ist bis zu meiner Ankunft nicht fort, bleibe ich trotz Grün stehen. Darin: Wer
## früher eingefahren ist, fährt zuerst. Weil so nie zwei gegenseitig aufeinander warten, kann sich die Anlage nicht verklemmen.
func _group_busy(i: int, grp: int, k: int, base: float, vi: float, inside: bool) -> bool:
	var g: PackedInt32Array = grp_in.get(grp, PackedInt32Array())
	if g.is_empty():
		return false
	var forced := free_t[i] > time                   # Verklemmung gelöst: Vorrang zählt nicht mehr, wer wirklich quer fährt oder steht aber schon
	var pa := path[i]
	var mt := PackedInt32Array()                     # meine Fahrlinien bis zur Ausfahrt und der Weg dorthin
	var mo := PackedFloat32Array()
	var off := base
	for q in range(k, mini(k + 14, pa.size())):
		var t := pa[q]
		if net.l_de[t] >= 0 and net.l_ph[t] != -2:
			break
		if not net.c_rel[t].is_empty():
			mt.append(t)
			mo.append(off)
		off += net.len_[t]
		if inside and q > k:
			break
	var am := amax[i]
	var vm := maxf(vi, 8.0)
	for j in g:
		if j == i or mode[j] == FREE or (inside and adm[j] > adm[i]) or (forced and v[j] < 0.5 and not squeeze.is_empty() and _squeezes(i, j)):
			continue
		var pj := path[j]
		var z := pi[j]
		var oj := -s[j]
		while oj + ln[j] > 0.0 and z > 0:              # Bahnen unter seinem Heck gehören dazu
			z -= 1
			oj -= net.len_[pj[z]]
			if oj + ln[j] + net.len_[pj[z]] <= 0.0:
				break
		var held := g_hold[j] >= 0 and g_turn[i] != -1 and not forced
		while z < pj.size():
			var d := pj[z]
			if net.l_de[d] >= 0 and net.l_ph[d] != -2:
				if z > pi[j] or g_ex[j] == 1:
					break
			elif held and d == g_hold[j]:
				# wartet als Linksabbieger auf den Gegenverkehr, also auch auf mich: nur sein Stück bis zum Wartepunkt zählt
				for q in mt.size():
					var w := net.c_rel[mt[q]].find(d)
					if w >= 0 and net.c_rel_b[mt[q]][w] < s[j] - (0.0 if lane[j] == d else 1.0e4):
						if _waits_for(j, i):
							break
						return _note(i, d, j, "drin")
				break
			else:
				for q in mt.size():
					var w := net.c_rel[mt[q]].find(d)
					if w < 0:
						continue
					# Linksabbieger rücken trotz Gegenverkehr bis zu ihrem Wartepunkt in die Kreuzung vor und räumen sie bei Gelb. Blieben
					# sie an der Haltelinie, käme bei dichtem Gegenverkehr einen ganzen Umlauf lang keiner von ihnen durch.
					if not inside and mt[q] == pa[k] and net.c_hold[pa[k]] > 0.0 and net.c_rel_k[mt[q]][w] == LaneNet.REL_YIELD | LaneNet.REL_ONC:
						continue
					var left := oj + net.c_rel_b2[mt[q]][w] + ln[j] + 0.3
					if left > 0.0 and (not forced or v[j] > 0.5 or oj + net.c_rel_b[mt[q]][w] < 0.2):
						# Wer noch langsam ist, kann aufgehalten werden: dann erst fahren, wenn er wirklich fort ist
						if (v[j] < 3.0 and left > 1.0) or left / maxf(v[j], 0.5) > _travel(vi, mo[q] + net.c_rel_a[mt[q]][w] - 0.3, am, vm) - 0.6:
							if inside and v[j] < 0.5 and (_waits_for(j, i) or (wait[i] > maxf(wait[j], 4.0) and _waits_for(j, i, true))):
								continue                  # er war zuerst da, kommt aber an mir nicht vorbei
							return _note(i, d, j, "räumt")
			oj += net.len_[d]
			z += 1
	return false


## Knoten -> Zahl der Fahrzeuge, die erst nach EAGER_T durchgelassen wurden (Prüfstand). Kommt es an einer Einmündung immer
## wieder vor, liegt die Ursache dort und nicht in der Geduld.
var let_n := {}
var _let_at := {}                             # Fahrzeug -> (Verbindung, Zeitpunkt des Einsetzens), damit jedes nur einmal zählt


func _count_let(i: int, c: int) -> void:
	var k := Vector2i(c, int(born[i] * 10.0))
	if _let_at.get(i) != k:
		_let_at[i] = k
		let_n[net.l_node[c]] = int(let_n.get(net.l_node[c], 0)) + 1


## Verbindung -> [Fahrzeug, das ihretwegen schon lange wartet, bis wann die Bitte gilt, seine Verbindung]
var plea := {}


## Fahrzeug i kommt seit EAGER_T nicht in die Verbindung c: Bei dichtem Verkehr oder zäher Schlange entsteht von allein keine
## Lücke mehr. Es bittet alle, die vor ihm fahren dürften, eine zu lassen.
func _plead(i: int, c: int) -> void:
	var r := net.c_rel[c]
	var kd := net.c_rel_k[c]
	for q in r.size():
		if kd[q] & 3 != LaneNet.REL_PRIO:
			plea[r[q]] = [i, time + 1.5, c]


## Lässt Fahrzeug i vor der Verbindung c jemanden vor? Nur, wer dafür normal bremsen kann und nicht selbst schon lange steht.
func _lets_in(i: int, c: int, ds: float, vi: float) -> bool:
	var e = plea.get(c)
	if e == null:
		return false
	if e[1] < time or mode[e[0]] == FREE:
		plea.erase(c)
		return false
	if e[0] == i or pat[i] > LET_T or vi * vi / (2.0 * bcomf[i]) > maxf(ds, 0.0) + 0.3:
		return false
	_count_let(e[0], e[2])
	return _note(i, c, e[0], "lässt vor")


const LET_T := 12.0                           # so lange (s) hält einer dafür höchstens an


## Durchgelassene Fahrzeuge je Knoten, häufigste zuerst: [[Zahl, x, z], ...]
func let_list() -> Array:
	var res: Array = []
	for n in let_n:
		var p: Array = net.nodes[n]["pos"]
		res.append([let_n[n], roundi(p[0]), roundi(p[2])])
	res.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
	return res


## Schon auf der Kreuzung: Fährt oder steht quer vor mir jemand? Weg bis kurz vor den gemeinsamen Bereich, INF = frei.
## Vor der Einfahrt gilt das Tempo, das der andere gerade hat. Bremst er danach (Fußgänger, Rückstau) oder darf jemand nach einer
## Verklemmung vor (free_t), stimmt diese Rechnung nicht mehr, und ohne diesen Blick führen beide durcheinander hindurch.
func _cross_ahead(i: int, l: int, x: float, vi: float, am: float) -> float:
	var r := net.c_rel[l]
	var ra := net.c_rel_a[l]
	var res := INF
	var vm := maxf(vi, 8.0)
	for q in r.size():
		var d := r[q]
		var gap := ra[q] - x - 0.4
		# Wer schon im gemeinsamen Bereich ist oder nicht mehr halten kann, fährt durch. Beim Halten ein paar Handbreit zu weit gerollt
		# zählt nicht als darin: Sonst wartet einer erst brav und fährt dann dem anderen durchs Heck.
		var late := gap < 0.0
		if gap < (-0.9 if vi < 1.0 else 0.0) or gap >= res or vi * vi / 14.0 > maxf(gap, 0.0) + 0.3 or net.c_to[d] == net.c_to[l] and net.l_de[d] < 0 and net.l_de[l] < 0:
			continue
		var xb := net.c_rel_b[l][q]
		var xe := net.c_rel_b2[l][q]
		var ta := _travel(vi, maxf(gap, 0.0) + 0.4, am, vm)
		var j := l_first[d]
		while j >= 0:
			if j != i and mode[j] != GHOST and s[j] - ln[j] < xe + 0.3 and (squeeze.is_empty() or not _squeezes(i, j)) and not (late and _waits_for(j, i, true)):
				var out := INF if _holds(j, i) else (xe + ln[j] + 0.3 - s[j]) / maxf(v[j], 0.7)
				if s[j] > xb - 0.2:
					if out > ta - 0.3:
						res = gap
						_note(i, d, j, "drin")
						break
				elif v[j] > 0.4 and free_t[i] < time and (_goes_first(j, i, net.c_rel_k[l][q] & 3) or v[j] * v[j] / 14.0 > xb - s[j] - 0.1):
					# auch der Spätere hat Vorrang, wenn er vor der Stelle nicht mehr halten kann
					if (xb - s[j]) / v[j] < _travel(vi, net.c_rel_a2[l][q] - x + ln[i], am, vm) + 0.3 and out > ta - 0.3:
						res = gap
						_note(i, d, j, "kreuzt")
						break
			j = ahead[j]
		var jt := c_last[d]
		if res > gap and jt >= 0 and jt != i and mode[jt] != FREE and odo[jt] >= c_odo[d] and not (late and _waits_for(jt, i, true)):
			var tl := net.len_[d] + odo[jt] - c_odo[d] - ln[jt]      # sein Heck ragt noch zurück
			if tl < xe + 0.3 and (_holds(jt, i) or (xe + 0.3 - tl) / maxf(v[jt], 0.7) > ta - 0.3) and (squeeze.is_empty() or not _squeezes(i, jt)):
				res = gap
				_note(i, d, jt, "Heck")
	return res


## Steht j und fährt auch nicht gerade an, etwa an einer roten Ampel? Dann ist nicht abzusehen, wann er Platz macht. Ein Mindesttempo
## anzunehmen hieße, durch sein Heck zu fahren. Wartet er selbst auf i, gilt das nicht, sonst stünden beide für immer.
func _holds(j: int, i: int) -> bool:
	return v[j] < 0.3 and cmd[j] < 0.1 and not _waits_for(j, i)


## Beide sind schon auf der Kreuzung und noch vor dem gemeinsamen Bereich: Fährt j vor i?
func _goes_first(j: int, i: int, kind: int) -> bool:
	if sig_l[i] >= 0 and sig_l[j] >= 0 and net.l_grp[sig_l[i]] == net.l_grp[sig_l[j]]:
		return adm[j] < adm[i]
	return kind == LaneNet.REL_YIELD or (kind == LaneNet.REL_FREE and j < i)


func _onc_blocked(i: int, c: int, base: float, vi: float) -> bool:
	return _yield(i, c, base, vi, false, true)


const EAGER_T := 40.0                         # so lange (s) wartet man höchstens auf eine richtige Lücke


## Regelt hier keine Ampel?
func ph_free(c: int) -> bool:
	return net.l_ph[net.c_from[c]] == -1


func _yield(i: int, c: int, base: float, vi: float, skip_onc: bool, only_onc: bool) -> bool:
	## Muss Fahrzeug i vor den Fahrlinien warten, die Verbindung c kreuzen? base = Weg bis zum Anfang von c
	var r := net.c_rel[c]
	if r.is_empty():
		return false
	var rk := net.c_rel_k[c]
	var ra := net.c_rel_a[c]
	var ra2 := net.c_rel_a2[c]
	var rb := net.c_rel_b[c]
	var rb2 := net.c_rel_b2[c]
	var am := amax[i]
	var vm := maxf(minf(net.l_v[c], 9.0 if net.l_k[c] != LaneNet.Move.STRAIGHT else 40.0), vi)
	var li := ln[i]
	var marg := 1.1 - minf(pat[i] * 0.05, 0.8) - temper[i] * 0.3
	var forced := free_t[i] > time or ext[i] == 2
	# Wer lange auf Vorfahrt wartet, wird durchgelassen: von jedem, der dafür nur normal bremsen muss oder selbst in der
	# Schlange steht. Sonst stünde er bei dichtem Verkehr minutenlang.
	var eager := pat[i] > EAGER_T and ph_free(c)
	var me_in := base <= 0.0
	var my_sig := sig_l[i] if net.l_ph[net.c_from[c]] == -2 else -1
	var to := net.c_to[c]
	for q in r.size():
		var kd := rk[q]
		var kind := kd & 3
		var onc := kd & 4 != 0
		var hold_rel := onc and kind == LaneNet.REL_YIELD
		if skip_onc and hold_rel or (only_onc and not hold_rel):
			continue
		var d := r[q]
		var xa := ra[q]                               # gemeinsamer Bereich auf meiner und auf seiner Fahrlinie
		var xb := rb[q]
		var xe := rb2[q]
		if net.c_to[r[q]] == to:
			xa = net.len_[c]                          # gleicher Zielstreifen: es zählt, wer zuerst einmündet
			xb = net.len_[r[q]]
		var j := l_first[d]
		var same := net.c_to[d] == to
		var jt := c_last[d]
		if jt >= 0 and (mode[jt] == FREE or odo[jt] - c_odo[d] > ln[jt] or odo[jt] < c_odo[d]):
			jt = -1
			c_last[d] = -1
		var occ := j >= 0 or jt >= 0
		var busy := c_w0[d] >= 0 and c_e0[d] >= time
		if not occ and not busy:
			continue
		if base + xa < -0.3 and not same:
			continue                                      # bin schon darin, jetzt nur noch durch
		var ta := _travel(vi, base + xa - 0.3, am, vm)
		var tb := _travel(vi, base + ra2[q] + li + 0.3, am, vm)
		if occ:
			while j >= 0:
				var tail := s[j] - ln[j]
				if tail < xe + 0.3 and j != i and (squeeze.is_empty() or not _squeezes(i, j)):
					if same:
						# mündet vor mir in denselben Streifen: folgen, wenn er deutlich vorn liegt. Stehen beide, fährt der
						# vordere zuerst, sonst warteten sie aufeinander.
						var mine := base + net.len_[c]
						var his := net.len_[d] - s[j]
						var first := my_sig >= 0 and sig_l[j] >= 0 and adm[i] < adm[j] and s[j] < rb[q] - 0.2
						if mine - his < ln[j] + 1.5 and not forced and not first and not (v[j] < 0.4 and vi < 0.5 and mine < his - 0.3 and mine > his - ln[j] - 20.0):
							return _note(i, d, j, "mündet")
					elif s[j] < xb - 0.2 and v[j] < 0.4 and (kind != LaneNet.REL_YIELD or wait[j] > 4.0):
						pass                                # wartet selbst vor meiner Linie
					else:
						var clr := (xe + ln[j] + 0.3 - s[j]) / maxf(v[j] + (1.2 if cmd[j] > 0.0 else 0.0), 0.7)
						if clr > ta - 0.2 or base < 1.5 or _holds(j, i):
							return _note(i, d, j, "drin")
				j = ahead[j]
			if jt >= 0 and not same:
				var tl := net.len_[d] + odo[jt] - c_odo[d] - ln[jt]
				if tl < xe + 0.3 and (_holds(jt, i) or (xe + 0.3 - tl) / maxf(v[jt], 0.7) > ta - 0.2) and (squeeze.is_empty() or not _squeezes(i, jt)):
					return _note(i, d, jt, "Heck")
		if busy:
			for z in 2:
				var who := c_w0[d] if z == 0 else c_w1[d]
				if who < 0 or who == i or (c_e0[d] if z == 0 else c_e1[d]) < time:
					continue
				var sure := (c_q0[d] if z == 0 else c_q1[d]) == 1
				if forced and (not sure or v[who] < 1.0):
					continue
				var t0 := (c_t0[d] if z == 0 else c_t1[d]) - time
				if my_sig >= 0 and kind == LaneNet.REL_FREE:
					# in der Anlage regelt die Reihenfolge der Einfahrt, nur Linksabbieger lassen den Gegenverkehr vor
					var isin := sig_l[who] >= 0
					var lw := sig_l[who] if isin else lane[who]
					if g_turn[i] != -1 or net.l_ph[lw] != net.l_ph[my_sig] or net.l_grp[lw] != net.l_grp[my_sig]:
						continue
					if isin and (g_hold[i] != c or g_turn[who] == -1):
						continue
					kind = LaneNet.REL_YIELD
				if ext[who] == 2:
					kind = LaneNet.REL_YIELD
				if kind == LaneNet.REL_PRIO and (not sure or v[who] < 1.0):
					continue
				if kind == LaneNet.REL_FREE and not sure and t0 > (0.0 if me_in else _travel(vi, base, am, vm)) - 0.05:
					continue
				var vo := maxf(v[who], 4.0)
				var oa := t0 + maxf(xb - 0.3, 0.0) / vo
				var oe := oa + (xe - xb + ln[who] + 0.6) / vo
				# Einmünden: dahinter einfädeln oder mit genug Vorsprung davor
				var clash := (oa < tb + marg + 0.8 and oa + 0.8 > ta - 0.6) if same else (oa < tb + marg and oe + 0.3 > ta)
				if clash:
					var u := v[who]
					if eager and ext[who] != 2 and ((u < 0.4 and wait[who] > 4.0) or (u >= 0.4 and maxf(t0, 0.0) * u > u * u / 5.0 + u + 3.0)):
						_count_let(i, c)
						continue
					return _note(i, d, who, "kommt, mündet" if same else "kommt %d" % kind)
	return false


## Warten im Kreis: i wartet auf j, j auf k und k wieder auf i. Wer dabei nur auf fremden Vorrang wartet und freie Bahn hat,
## darf fahren, so wie sich Fahrer an einer verstopften Kreuzung untereinander einigen.
var ring_log: Array = []


func _untie(i: int) -> void:
	var ring := PackedInt32Array()
	var j := i
	for q in 40:
		ring.append(j)
		var nx := w_on[j] if why[j] == 3 or why[j] == 4 else (lead[j] if why[j] == 1 else -1)
		if nx < 0 or mode[nx] == FREE:
			return
		var at := ring.find(nx)
		if at >= 0:
			ring = ring.slice(at)
			break
		j = nx
		if q == 39:
			return
	st["ring"] = int(st.get("ring", 0)) + 1
	if debug and ring_log.size() < 200:
		ring_log.append([time, ring])
	for r in ring:
		if free_t[r] > time:
			return
	for r in ring:
		if why[r] == 3 and w_hard[r] == 0:
			free_t[r] = time + 3.0
			return
	for r in ring:
		if why[r] == 4:
			free_t[r] = time + 4.0                    # hält die Kreuzung frei, obwohl gerade das alle aufhält
			return
	st["ring_fest"] = int(st.get("ring_fest", 0)) + 1
	if pat[i] < 10.0:
		return
	# Alle stehen sich wirklich im Weg (kurze Stücke zwischen zwei Knoten). Einer muss sich vorbeischieben: zuerst der, dem nur
	# noch ein Heck im Weg ist. Sonst stünde die ganze Kreuzung, bis niemand mehr hinsieht.
	var who := -1
	for r in ring:
		if why[r] == 3 and w_hard[r] > 0 and (who < 0 or w_hard[r] > w_hard[who]) and net.l_al[lane[r]] == 0:
			who = r                                       # in einer Gasse kommt niemand an einem anderen vorbei
	if who >= 0:
		squeeze[who] = [w_on[who], time + 6.0]
		free_t[who] = time + 6.0
		st["ring_eng"] = int(st.get("ring_eng", 0)) + 1


var squeeze := {}                             # Fahrzeug -> [an wem es sich vorbeischiebt, bis wann]


## Berührt i den Wagen j, jetzt oder einen halben Meter weiter?
func _grazes(i: int, j: int) -> bool:
	var p := _body(i)
	var q := _body(j)
	for ahead: float in [0.0, 0.5]:
		var d: Vector2 = q[0] - p[0] - p[1] * ahead
		var apart := false
		for u: Vector2 in [p[1], (p[1] as Vector2).orthogonal(), q[1], (q[1] as Vector2).orthogonal()]:
			var rp: float = p[2] * absf(u.dot(p[1])) + p[3] * absf(u.dot((p[1] as Vector2).orthogonal()))
			var rq: float = q[2] * absf(u.dot(q[1])) + q[3] * absf(u.dot((q[1] as Vector2).orthogonal()))
			apart = apart or absf(d.dot(u)) > rp + rq
		if not apart:
			return true
	return false


## Grundriss von Fahrzeug i: [Mitte, Richtung, halbe Länge, halbe Breite]
func _body(i: int) -> Array:
	var ax := axles(i)
	var f := Vector2(ax[0].x, ax[0].z)
	var h := (f - Vector2(ax[1].x, ax[1].z)).normalized()
	return [f + h * ln[i] * (0.19 - 0.5), h, ln[i] * 0.5 - 0.05, wd[i] * 0.5 - 0.05]


func _squeezes(i: int, j: int) -> bool:
	var e = squeeze.get(i)
	if e == null or e[0] != j:
		return false
	if e[1] < time:
		squeeze.erase(i)
		return false
	return true


func _note(i: int, d: int, j: int, w: String) -> bool:
	w_on[i] = j
	w_hard[i] = 2 if w == "Heck" else (1 if w == "drin" else 0)
	if debug:
		dbg[i] = [d, j, w, time]
	return true


# --- Fahrstreifenwechsel ----------------------------------------------------------------------------------------
func _lanes(i: int, l: int, x: float, vi: float, a: float, ld: int, dt: float) -> float:
	lc_t[i] += dt
	var L := net.len_[l]
	var left := net.l_left[l]
	var right := net.l_right[l]
	var rem := d0[i] - x
	var dir := 0
	var must := false
	if d0[i] < BIG * 0.5:
		var bl := dl[i] if left >= 0 else 0.0
		var br := dr[i] if right >= 0 else 0.0
		if maxf(bl, br) > d0[i] + 4.0 and rem < maxf(260.0, vi * 26.0):
			dir = -1 if bl >= br else 1
			must = rem < maxf(110.0, vi * 12.0)
	if net.l_tight[l] > 0 and wd[i] > WIDE and ext[i] < 2 and l_blk[l] == 0:
		if right < 0 or net.l_tight[l] == 3:
			lc_d[i] = 0
			lc_w[i] = 0.0
			return a
		dir = 1                                      # vor der Engstelle nach rechts, breite Fahrzeuge fahren nur dort durch
		must = true
		if net.l_tight[l] == 2:
			# Hier bleiben nur rund 20 m zum Wechseln: langsam fahren und nötigenfalls auf eine Lücke warten, aber nicht ewig
			a = minf(a, maxf(4.5 - vi, -1.5))
			if wait[i] < 10.0:
				a = minf(a, _ease(vi, 0.0, maxf(L - TIGHT_ROOM - x, 0.05), bcomf[i]))
	if dir == 0 and l_blk[l] == 1:
		# liegengebliebenes Fahrzeug auf meinem Streifen: rechtzeitig auf den freien Nachbarstreifen
		var o: PackedFloat32Array = blk.get(l, PackedFloat32Array())
		for z in range(0, o.size(), 3):
			if o[z + 1] > x and o[z] - x < 90.0 and absf(o[z + 2]) < 0.5:
				for d in [-1, 1]:
					var t := left if d < 0 else right
					if t >= 0 and l_blk[t] == 0 and _fits_beside(i, t, x - ln[i], x + 60.0):
						dir = d
						must = not blk_tram.has(l)      # eine Bahn fährt gleich weiter: nur wechseln, wenn es ohne Drängeln geht
						break
				break
	if dir == 0 and lc_t[i] > 4.0 and vi > 2.0 and ext[i] == 0:
		var fast := net.l_v[l] > 21.0
		var want := minf(net.l_v[l] * fac[i], vmax[i])
		if ld >= 0 and v[ld] < want - 2.5 and a < 0.7:
			# aufgehalten: nebenan schneller voran?
			var own := s[ld] - ln[ld] - x if lane[ld] == l else L - x + 10.0
			for d in ([-1] if fast else [-1, 1]):
				var t := left if d < 0 else right
				var rt := dl[i] if d < 0 else dr[i]
				if t < 0 or rt - x < maxf(220.0, vi * 22.0):
					continue
				var f := _first_ahead(t, x * net.len_[t] / L)
				var g := s[f] - ln[f] - x if f >= 0 else L - x + 40.0
				var gv := v[f] if f >= 0 else want
				if g > own + 14.0 or (gv > v[ld] + 2.0 and g > vi * 1.2 + 6.0):
					dir = d
					break
		elif fast and right >= 0 and dr[i] - x > maxf(300.0, vi * 25.0) and lc_t[i] > 6.0:
			# Rechtsfahrgebot auf Schnellstraßen
			var f := _first_ahead(right, x * net.len_[right] / L)
			if f < 0 or s[f] - x > vi * 6.0 + 20.0 or v[f] > want - 0.5:
				dir = 1
	if dir == 0:
		lc_d[i] = 0
		lc_w[i] = 0.0
		return a
	if lc_d[i] != dir:
		lc_d[i] = dir
		lc_w[i] = 0.0
	lc_w[i] += dt
	var tl := left if dir < 0 else right
	var x2 := x * net.len_[tl] / L
	var f := _first_ahead(tl, x2)
	var r := behind[f] if f >= 0 else l_last[tl]
	if lc_w[i] > (0.7 if must else 1.1) and absf(lat[i]) < 0.6 and L - x > (clampf(vi * 1.3, 3.0, 12.0) if must else maxf(12.0, vi * 2.5)) and x > 1.0:
		var gf := INF
		var vf := vi
		if f >= 0:
			gf = s[f] - ln[f] - x2
			vf = v[f]
		elif L - x < 90.0:
			gf = _front_gap(tl, x2)
			vf = _fv
		var dv := maxf(vi - vf, 0.0)
		var ok := gf > (1.0 if must else 2.0) + maxf(dv * 1.6, dv * dv / 7.0) + vi * (0.15 if must else 0.4)
		if ok and r >= 0:
			var gr := x2 - ln[i] - s[r]
			ok = gr > (0.8 if must else 2.0) + maxf(v[r] - vi, 0.0) * (1.8 if must else 3.0) + v[r] * (0.12 if must else 0.35)
		elif ok:
			ok = _rear_free(i, tl, x2, vi, must)
		if ok and l_blk[tl] == 1:
			var o: PackedFloat32Array = blk.get(tl, PackedFloat32Array())
			for z in range(0, o.size(), 3):
				if o[z + 1] > x2 - ln[i] - 2.0 and o[z] < x2 + 8.0 + vi * 1.5:
					ok = false
		if ok and blk_side.has(tl) and not _fits_beside(i, tl, x2 - ln[i] - 2.0, x2 + 8.0 + vi * 1.5):
			ok = false
		if ok and rail_soon.has(tl):
			var rs: Vector2 = rail_soon[tl]           # nicht knapp vor eine Bahn setzen, sie bremst schlecht
			if x2 > rs.x - 2.0 and x2 - ln[i] < rs.y:
				ok = false
		if ok and wd[i] > WIDE:
			# Beim Ausscheren schwenkt ein Bus mit Heck oder vorderer Ecke zum Gegengleis: erst die Bahn vorbeilassen
			var inner := l if dir > 0 else tl
			if rail_onc.has(inner):
				var ro: Vector2 = rail_onc[inner]
				if x - ln[i] - 2.0 < ro.y and x + 45.0 > ro.x:
					ok = false
		if ok and vi < 3.0 and (gf < 7.0 or L - x < 8.0):
			ok = false                                # ohne Platz nach vorn bliebe er schräg über zwei Streifen stehen
		if ok and x < ln[i] and pi[i] > 0:
			# Erst ganz um die Ecke fahren, dann den Streifen wechseln: Das Heck liegt noch auf dem Abbiegebogen, und wer dort
			# hinter mir quert, sucht es auf meinem ersten Streifen
			var from := path[i][pi[i] - 1]
			if net.l_de[from] < 0 and net.l_k[from] != LaneNet.Move.STRAIGHT:
				ok = false
		if ok and ahead[i] >= 0:
			# Auf etwa 8 m Weg ist der alte Streifen frei. So lange darf ich dem alten Vordermann nicht ins Heck fahren.
			var o := ahead[i]
			if s[o] - ln[o] - x < 1.0 + 8.0 * clampf(1.0 - v[o] / maxf(vi, 0.5), 0.0, 1.0):
				ok = false
		if ok and blk_tram.has(l):
			# Ebenso das Heck einer Straßenbahn: Erst nach rund 13 m ist man so weit drüben, dass man an ihr vorbeikommt
			var o: PackedFloat32Array = blk[l]
			for z in range(0, o.size(), 3):
				if o[z + 1] > x and o[z + 2] > -90.0 and o[z] - x < 1.0 + 13.0 * clampf(1.0 - o[z + 2] / maxf(vi, 0.5), 0.0, 1.0):
					ok = false
		if ok and net.l_ph[tl] >= 0 and net.l_ph[tl] != net.l_ph[l]:
			# Der neue Streifen hat eine eigene Ampel: nur hinüber, wenn ich davor noch halten kann
			var ds := net.l_stop[tl] - x2
			if vi * vi / (2.0 * bcomf[i]) + vi * 0.8 > ds and SignalCtl.state(net.l_ctl[tl], net.l_ph[tl], sig_t + ds / maxf(vi, 2.0)) != SignalCtl.GREEN:
				ok = false
		if ok:
			_change(i, tl)
			return a
	if must:
		# In der Engstelle: Wer schon neben mir ist, fährt vorbei. Hielte er für mich an, stünden wir beide nebeneinander.
		if r >= 0 and coop[r] < 0 and mode[r] != GHOST and (net.l_tight[l] < 2 or x2 - ln[i] - s[r] > -2.0):
			coop[r] = i
		if f >= 0:
			var gf := s[f] - ln[f] - x2
			a = minf(a, maxf(_idm(vi, maxf(gf, 0.6), v[f], tgap[i] * 0.5, gap0[i], amax[i], bcomf[i]), -1.6))
	return a


## Reihenfolge auf der Bahn richtigstellen, wenn ein AICar an seinem Vordermann vorbeigefahren ist
func resort(i: int) -> void:
	var a := ahead[i]
	if a >= 0 and s[a] < s[i]:
		var l := lane[i]
		_unlink(i)
		_link(i, l, s[i])


func _first_ahead(l: int, x: float) -> int:
	var j := l_first[l]
	while j >= 0 and s[j] < x:
		j = ahead[j]
	return j


## Abstand zum letzten Fahrzeug auf den Bahnen, in die Streifen tl führt. Dessen Tempo steht danach in _fv.
func _front_gap(tl: int, x2: float) -> float:
	var r := INF
	_fv = 0.0
	for c in net.l_next[tl]:
		var g := net.len_[tl] - x2
		for t in [c, net.c_to[c]]:
			var j := l_first[t]
			if j >= 0:
				if g + s[j] - ln[j] < r:
					r = g + s[j] - ln[j]
					_fv = v[j]
				break
			g += net.len_[t]
	return r


var _fv := 0.0


func _rear_free(i: int, tl: int, x2: float, vi: float, must: bool) -> bool:
	for c in net.l_prev[tl]:
		var j := l_last[c]
		var g := x2 - (ln[i] if i >= 0 else 0.0)
		if j < 0:
			g += net.len_[c]
			var f := net.c_from[c]
			j = l_last[f]
			if j < 0:
				continue
			g += net.len_[f] - s[j]
		else:
			g += net.len_[c] - s[j]
		if g < (0.8 if must else 2.0) + maxf(v[j] - vi, 0.0) * 2.5 + v[j] * 0.2:
			return false
	return true


func _change(i: int, tl: int) -> void:
	var p := net.at(lane[i], s[i])
	var q := net.project(tl, p.x, p.z)
	_unannounce(i)
	_unlink(i)
	var o := l_sh[lane[i]]
	sh_next[i] = o if o != i and o >= 0 and lc_from[o] == lane[i] else -1
	l_sh[lane[i]] = i
	lc_from[i] = lane[i]
	lat[i] += q.y
	_link(i, tl, clampf(q.x, 0.01, net.len_[tl] - 0.01))
	lc_t[i] = 0.0
	lc_w[i] = 0.0
	lc_d[i] = 0
	lc_rev[i] += 1
	st["lc"] += 1
	_route(i)


# --- Bewegen ----------------------------------------------------------------------------------------------------
func _advance(i: int) -> bool:
	## Bahnwechsel am Ende. false = Fahrzeug wurde entfernt
	while s[i] > net.len_[lane[i]]:
		var l := lane[i]
		var L := net.len_[l]
		var pa := path[i]
		var k := pi[i] + 1
		if k >= pa.size():
			if net.map_end(l) and mode[i] != GHOST:
				st["rand"] = int(st.get("rand", 0)) + 1
				remove(i)                             # Kartenrand: Die Autobahn geht weiter, die Karte nicht
				return false
			s[i] = L
			v[i] = 0.0
			return true
		if net.l_de[l] >= 0:
			if net.l_ph[l] >= 0 and sig_l[i] != l:
				_enter_group(i, l)
			if count_pass:
				passes[net.l_de[l]] = int(passes.get(net.l_de[l], 0)) + 1
		var nl := pa[k]
		var x := s[i] - L
		if net.l_al[l] == 1:
			alleys.left(self, i, l, odo[i] - x)
		_unlink(i)
		if net.l_de[l] < 0 or not net.c_rel[l].is_empty():
			# Auch ein kurzes Bahnstück mitten auf dem Platz kann eine fremde Fahrlinie kreuzen: Das Heck steht dort länger als die Front
			c_last[l] = i
			c_odo[l] = odo[i] - x
		_link(i, nl, x)
		pi[i] = k
		if net.l_de[nl] < 0:
			var p := plan[i]
			if p.size() > 1:
				p.remove_at(0)
				plan[i] = p
			if c_w0[nl] == i:
				c_w0[nl] = c_w1[nl]
				c_t0[nl] = c_t1[nl]
				c_e0[nl] = c_e1[nl]
				c_q0[nl] = c_q1[nl]
				c_w1[nl] = -1
			elif c_w1[nl] == i:
				c_w1[nl] = -1
		else:
			if net.l_ph[nl] != -2 and sig_l[i] >= 0:
				g_ex[i] = 1
			if mode[i] == FLOW and e_act[net.l_de[nl] >> 1] == 0:
				_gone(i)
				return false
			refresh(i)
	return true


## Tempo beim Zurücksetzen (m/s), wenn noch d Meter fehlen: ein Stück weit im Schritt, über längere Strecken etwas zügiger
static func back_speed(d: float) -> float:
	return clampf(1.3 + (d - 6.0) * 0.12, 1.3, 2.4)


## Rückwärts über den Anfang der Bahn hinaus: zurück auf die vorige
func step_back(i: int) -> void:
	while s[i] < 0.0 and pi[i] > 0:
		var old := lane[i]
		var l := path[i][pi[i] - 1]
		var x := s[i] + net.len_[l]
		_unlink(i)
		_link(i, l, x)
		pi[i] -= 1
		if net.l_de[l] >= 0:
			var p := plan[i]
			p.insert(0, net.l_de[l])
			plan[i] = p
		else:
			alleys.undone(self, i, old)
	s[i] = maxf(s[i], 0.0)


func _enter_group(i: int, l: int) -> void:
	_leave_group(i)
	sig_l[i] = l
	_adm_n += 1
	adm[i] = _adm_n
	var g: PackedInt32Array = grp_in.get(net.l_grp[l], PackedInt32Array())
	g.append(i)
	grp_in[net.l_grp[l]] = g
	# Abbiegerichtung über die ganze Anlage
	var pa := path[i]
	var d := net.dir_at(l, net.len_[l])
	g_turn[i] = 0
	for q in range(pi[i] + 1, mini(pi[i] + 14, pa.size())):
		var t := pa[q]
		if net.l_de[t] >= 0 and net.l_ph[t] != -2:
			var a := d.angle_to(net.dir_at(t, 0.0))
			g_turn[i] = 0 if absf(a) < 0.6 else (1 if a > 0.0 else -1)
			break
		if g_hold[i] < 0 and net.l_de[t] < 0:
			if net.c_hold[t] > 0.0 or net.c_rel_k[t].has(LaneNet.REL_YIELD | LaneNet.REL_ONC) or (net.l_k[t] != LaneNet.Move.RIGHT and _meets_oncoming(t, d)):
				g_hold[i] = t
	if g_turn[i] != -1 and g_hold[i] >= 0 and net.c_hold[g_hold[i]] <= 0.0:
		g_hold[i] = -1


## Kreuzt die Verbindung t eine Geradeausspur, die meiner Einfahrtsrichtung d entgegenkommt?
func _meets_oncoming(t: int, d: Vector2) -> bool:
	for o in net.c_rel[t]:
		if net.l_de[o] < 0 and net.l_k[o] == LaneNet.Move.STRAIGHT and net.c_to[o] != net.c_to[t] and absf(net.dir_at(o, 0.0).angle_to(d)) > 2.4:
			return true
	return false


func _leave_group(i: int) -> void:
	if sig_l[i] < 0:
		return
	var id := net.l_grp[sig_l[i]]
	sig_l[i] = -1
	g_hold[i] = -1
	g_ex[i] = 0
	var g: PackedInt32Array = grp_in.get(id, PackedInt32Array())
	var p := g.find(i)
	if p >= 0:
		g[p] = g[g.size() - 1]
		g.resize(g.size() - 1)
		grp_in[id] = g


func _gone(i: int) -> void:
	st["gone"] += 1
	if not hidden_at(i):
		st["out_view"] += 1
	remove(i)


func hidden(x: float, z: float) -> bool:
	## nicht zu sehen: weit weg oder außerhalb des Blickfelds und nicht in der Nähe
	var dx := x - cam_p.x
	var dz := z - cam_p.y
	var d := dx * dx + dz * dz
	if d > 720.0 * 720.0:
		return true
	if d < 140.0 * 140.0:
		return false
	return dx * cam_f.x + dz * cam_f.y < cam_cos * sqrt(d)


func hidden_at(i: int) -> bool:
	var p := net.at(lane[i], s[i])
	return hidden(p.x, p.z)


func _move(dt: float) -> void:
	for i in hi:
		var m := mode[i]
		if m != FLOW:
			continue
		var vi := v[i]
		var c := cmd[i]
		if vi < 0.05 and c > 0.0:
			go_t[i] += dt
			if go_t[i] < react[i]:
				c = 0.0
		elif vi > 0.5:
			go_t[i] = 0.0
		var a := acc[i]
		a = maxf(c, a - 14.0 * dt) if c < a else minf(c, a + (12.0 if a < 0.0 else 4.0) * dt)
		if vi <= 0.0 and a < 0.0:
			a = 0.0
		acc[i] = a
		vi = maxf(vi + a * dt, 0.0)
		v[i] = vi
		if vi < 0.3:
			wait[i] += dt
		elif vi > 1.5:
			wait[i] = 0.0
		brk[i] = 1 if a < -0.8 or (brk[i] == 1 and a < -0.25) or (vi < 0.15 and c <= 0.05) else 0
		if lat_to[i] != 0.0 and by_t[i] < time:
			lat_to[i] = 0.0
		if al_back[i] > 0.0 and vi < 0.1:
			# Rückwärts in die Lücke: Das Heck zieht zuerst hinein, die Front folgt
			var back := minf(back_speed(al_back[i]) * dt, al_back[i])
			al_back[i] = maxf(al_back[i] - back, 0.0)
			s[i] -= back
			odo[i] -= back
			step_back(i)
			al_r[i] += (al_y[i] - al_r[i]) * minf(back / 1.8, 1.0)
			lat[i] += (al_r[i] - lat[i]) * minf(back / (ln[i] * 0.62), 1.0)
			continue
		var y := lat[i] - lat_to[i]
		if al_r[i] != INF:
			al_r[i] += (Alleys.aside(self, i) - al_r[i]) * minf(vi * dt / (ln[i] * 0.62), 1.0)
		if y != 0.0:
			var rate := clampf(absf(y) * 0.95, 0.3, 1.35) * clampf(vi / 5.0, 0.0, 1.0)
			if al_y[i] != 0.0 or net.l_al[lane[i]] == 1:
				rate = clampf(vi * 0.5, 0.1, 1.35) * clampf(absf(y) * 2.0, 0.25, 1.0)      # Lücke am Rand: im Schritttempo stark eingeschlagen
			lat_v[i] = move_toward(lat_v[i], rate, 1.6 * dt)
			var st_ := lat_v[i] * dt
			if absf(y) <= st_ + 0.002:
				lat[i] = lat_to[i]
				lat_v[i] = 0.0
			else:
				lat[i] = lat_to[i] + y - signf(y) * st_
		if vi > 0.0:
			s[i] += vi * dt
			odo[i] += vi * dt
			if net.l_ph[lane[i]] >= 0:
				check_red(i, s[i] - vi * dt)
			if s[i] > net.len_[lane[i]] and not _advance(i):
				continue
			if ahead[i] >= 0 and s[ahead[i]] < s[i]:
				resort(i)
		if wait[i] > 3.0:
			_stuck(i, dt)


## Rotlichtverstoß: Die Front überquert die Haltelinie bei Rot. Wer vorher darüber war, räumt nur. was = Front im Schritt davor.
## Wer beim Bremsen im Schritttempo ein Stück über die Linie rollt und dort stehen bleibt, zählt getrennt ("red_roll").
func check_red(i: int, was: float) -> void:
	var l := lane[i]
	var at := net.l_stop[l]
	if net.l_ph[l] < 0 or net.l_ctl[l] == null or was > at or s[i] <= at or mode[i] == GHOST or ext[i] == 2:
		return
	if SignalCtl.state(net.l_ctl[l], net.l_ph[l], sig_t) == SignalCtl.RED:
		if v[i] < 1.5 and why[i] == 2 and cmd[i] < 0.0:
			st["red_roll"] += 1
			return
		st["red"] += 1
		if debug:
			red_log.append([time, i, l, v[i], odo[i], time - born[i], why[i], cmd[i], free_t[i] - time, sig_l[i], yel[i]])


func _stuck(i: int, _dt: float) -> void:
	var w := wait[i]
	if why[i] == 5 and w > 3.5:
		var l := lane[i]
		# kam nicht auf den richtigen Streifen: anders weiterfahren, auch von einer Kreuzungsverbindung aus
		if _follow_lane(i, l if net.l_de[l] >= 0 else net.c_to[l]):
			wait[i] = 0.0
		elif hidden_at(i):
			_gone(i)                                  # Sackgasse: abgestellt
		return
	if w > 75.0 and why[i] != 2 and hidden_at(i):
		st["patt"] += 1
		remove(i)


# --- Umkreis, Menge, Nachschub ------------------------------------------------------------------------------------
func hour_share() -> float:
	var h := fposmod(hour, 24.0)
	var k := int(h)
	return maxf(lerpf(DAY_CURVE[k], DAY_CURVE[(k + 1) % 24], h - float(k)), NIGHT_MIN) * PEAK_SHARE


func rate(de: int) -> float:
	## Fahrzeuge je Sekunde in dieser Richtung zur jetzigen Stunde
	if net.no_way_out(de):
		return 0.0
	return net.flow_day(de) * share_of(de) * level / 3600.0


## Stundenanteil: Die Autobahn hat ihre eigene Ganglinie mit mehr Nachtverkehr
func share_of(de: int) -> float:
	return mw.share() if e_mw[de >> 1] > 0 else hour_share()


func expected(de: int) -> float:
	var e: Dictionary = net.edges[de >> 1]
	if e_mw[de >> 1] > 0:
		return rate(de) * float(e["len"]) / mw.v_eff(e)
	return rate(de) * float(e["len"]) / float(LaneNet.V_EFF.get(String(e["cls"]), 6.0))


func _scan_edges(n: int) -> void:
	var m := e_mx.size()
	if m == 0:
		return
	var r2 := radius * radius
	var r3 := (radius + 90.0) * (radius + 90.0)
	for q in mini(n, m):
		_scan += 1
		if _scan >= m:
			_scan = 0
			for c in classes.size():
				cls_len_need[c] = _need_acc[c]
				_need_acc[c] = 0.0
		var dx := e_mx[_scan] - center.x
		var dz := e_mz[_scan] - center.y
		var d := dx * dx + dz * dz
		if e_half[_scan] > 0.0:
			d = pow(maxf(sqrt(d) - e_half[_scan], 0.0), 2.0)
		if e_act[_scan] == 0:
			if d < r2 and (net.de_ok[_scan * 2] == 1 or net.de_ok[_scan * 2 + 1] == 1):
				_activate(_scan)
		elif d > r3:
			_deactivate(_scan)
		if e_act[_scan] == 1:
			for de in [_scan * 2, _scan * 2 + 1]:
				if net.de_ok[de] == 1:
					_need_acc[e_cls[_scan]] += expected(de)


func _activate(ei: int) -> void:
	e_act[ei] = 1
	act.append(ei)
	_dirty[int(net.edges[ei]["a"])] = true
	_dirty[int(net.edges[ei]["b"])] = true
	var way := e_half[ei] > 0.0
	if settled and time - e_born[ei] > 6.0 and not way and not hidden(e_mx[ei], e_mz[ei]):
		return
	for de in [ei * 2, ei * 2 + 1]:
		if net.de_ok[de] == 0:
			continue
		var want := expected(de)
		var k := int(want)
		if rng.randf() < want - float(k):
			k += 1
		for z in k:
			var u := rng.randf()
			if way and settled and time - e_born[ei] > 6.0:
				var q := net.at(net.ensure_edge(de), u * float(net.edges[ei]["len"]))
				if not hidden(q.x, q.z):
					continue
			place(de, u, 0.0)


func _deactivate(ei: int) -> void:
	e_act[ei] = 0
	var p := act.find(ei)
	if p >= 0:
		act[p] = act[act.size() - 1]
		act.resize(act.size() - 1)
	_dirty[int(net.edges[ei]["a"])] = true
	_dirty[int(net.edges[ei]["b"])] = true
	for de in [ei * 2, ei * 2 + 1]:
		src_t.erase(de)
		src_r.erase(de)
		if net.de_lane[de] < 0:
			continue
		for k in net.de_n[de]:
			var j := l_first[net.de_lane[de] + k]
			while j >= 0:
				var nx := ahead[j]
				if mode[j] == FLOW:
					_gone(j)
				j = nx


## Neues Fahrzeug auf einer gerichteten Kante. u = Lage 0..1. gap = verlangter freier Raum (0 = Mindestabstand)
func place(de: int, u: float, gap: float) -> int:
	net.ensure_node(net.dir_node(de))
	net.ensure_edge(de)
	_fit()
	var kmw := e_mw[de >> 1]
	var md := pick_model(String(net.edges[de >> 1]["cls"]))
	var n := net.de_n[de]
	var k := rng.randi() % n
	if int(models[md][4]) >= TRUCK:
		net.ensure_node(net.dir_node(de))             # erst danach steht fest, welcher Streifen endet
		k = 0                                         # Lkw gehören nach rechts
		while k < n - 1 and net.l_end[net.de_lane[de] + k] == 1:
			k += 1
		if net.len_[net.de_lane[de] + k] < float(models[md][1]) + 8.0 or (kmw == 2 and int(models[md][4]) == TRAIN and not net.to_motorway(de)):
			md = pick_model("")                       # zu kurz für ihn, oder die Rampe führt in die Stadt
	var m: Array = models[md]
	var L: float = m[1]
	var l := net.de_lane[de] + k
	var x := lerpf(minf(L, net.len_[l] * 0.5), net.len_[l] - 0.5, u)
	if net.len_[l] < (12.0 if u > 0.0 and gap != 4.0 else 6.0) or net.l_ph[l] == -2:
		return -1                                     # nicht mitten in einer Kreuzung
	var f := _first_ahead(l, x)
	var r := behind[f] if f >= 0 else l_last[l]
	var need := maxf(gap, 2.5) if kmw != 1 else maxf(gap, 24.0)      # bei 130 km/h setzt man niemanden 3 m hinter einen anderen
	var ga := s[f] - ln[f] - x if f >= 0 else 1.0e4
	if f < 0:
		for c in net.l_next[l]:
			var g := net.len_[l] - x
			for t in [c, net.c_to[c]]:
				var j := l_first[t]
				if j >= 0:
					ga = minf(ga, g + s[j] - ln[j])
				g += net.len_[t]
	if ga < need:
		return -1
	if r >= 0 and x - L - s[r] < need:
		return -1
	if l_blk[l] == 1 or (net.l_al[l] == 1 and not alleys.vacant(self, l)) or (float(m[2]) > WIDE and net.no_way_wide(de)):
		return -1
	for t in [net.l_left[l], net.l_right[l]]:
		if t < 0:
			continue
		var j := l_first[t]
		while j >= 0:
			if absf(lat[j]) > 1.0 and absf(s[j] - x) < L + 4.0:
				return -1                                # wechselt gerade den Streifen
			j = ahead[j]
	if r < 0 and x - L < 0.0:
		for c in net.l_prev[l]:
			if l_last[c] >= 0 and net.len_[c] - s[l_last[c]] + x - L < need:
				return -1
	var i := add(l, x, 0.0, L, float(m[2]), FLOW)
	model[i] = md
	color[i] = colors[rng.randi() % colors.size()] if models[md].size() < 6 or int(models[md][5]) < 0 else models[md][6]
	random_driver(i, int(m[4]), TOP.get(String(m[0]), 250.0))
	if knd[i] >= TRUCK:
		color[i] = truck_colors[mw.rng.randi() % truck_colors.size()]
	refresh(i)
	if kmw == 1:
		var t := mw.start_lane(i, de)
		if t != l:
			var y := minf(x, net.len_[t] - 0.3)
			var o := _first_ahead(t, y)
			var h := behind[o] if o >= 0 else l_last[t]
			if (o < 0 or s[o] - ln[o] - y > need) and (h < 0 or y - L - s[h] > need) and l_blk[t] == 0:
				_unlink(i)
				_link(i, t, y)
				_route(i)
	if net.l_al[l] == 1 and not alleys.settle(self, i):
		remove(i)
		return -1
	# gleich auf einem Streifen, der zum Ziel führt
	if d0[i] < BIG * 0.5:
		for kk in n:
			var t := net.de_lane[de] + kk
			if t != l and _first_ahead(t, 0.0) < 0 and l_blk[t] == 0:      # auch dort darf keine Straßenbahn stehen
				_unlink(i)
				_link(i, t, minf(x, net.len_[t] - 0.3))
				_route(i)
				if d0[i] >= BIG * 0.5:
					break
	# Tempo nach dem freien Weg voraus
	var g := net.len_[lane[i]] - s[i]
	ga = 1.0e4
	var va := 0.0
	if ahead[i] >= 0:
		ga = s[ahead[i]] - ln[ahead[i]] - s[i]
		va = v[ahead[i]]
	else:
		var pa := path[i]
		for q in range(pi[i] + 1, pa.size()):
			var t := pa[q]
			if l_first[t] >= 0:
				ga = g + s[l_first[t]] - ln[l_first[t]]
				va = v[l_first[t]]
				break
			g += net.len_[t]
			if g > (220.0 if kmw != 1 else 480.0):
				break
	if kmw > 0:
		var gb := mw.block(lane[i], s[i], 520.0)
		if gb < ga:
			ga = gb - STAND_OFF
			va = mw.bv
			need = 60.0
	if ga < need:
		remove(i)
		return -1
	# Eine rote Ampel voraus zählt wie ein stehender Wagen, sonst wäre der Neue beim Einsetzen schon zu schnell zum Halten
	var gl := -s[i]
	for q in range(pi[i], path[i].size()):
		var t := path[i][q]
		if net.l_de[t] >= 0 and net.l_ph[t] >= 0 and gl + net.l_stop[t] > -0.5:
			if SignalCtl.state(net.l_ctl[t], net.l_ph[t], sig_t) != SignalCtl.GREEN and gl + net.l_stop[t] < ga:
				ga = maxf(gl + net.l_stop[t] - 0.5, 0.0)
				va = 0.0
			break
		gl += net.len_[t]
		if gl > 120.0:
			break
	var ve := wish(i, lane[i]) * (0.85 if kmw == 0 else 0.98)
	if kmw == 1:
		ve = minf(ve, mw.entry(i))
	ve = minf(ve, sqrt(va * va + 3.0 * maxf(ga - 2.5 - va * 0.7, 0.0)))   # Tempo des Vordermanns übernehmen, wenn es fließt
	v[i] = minf(ve, sqrt(4.0 * maxf(net.len_[lane[i]] - s[i], 0.0)) + 3.0) if kmw != 1 else ve
	st["spawn"] += 1
	return i


## Höchsttempo der Modelle (km/h), gerundet nach heutigen Wagen dieser Klassen
const TOP := {"kleinwagen_modern.glb": 172.0, "kompakt_modern.glb": 206.0, "suv_kompakt.glb": 196.0, "kombi_nord.glb": 228.0,
	"limousine_ober.glb": 250.0, "suv_gross.glb": 225.0, "elektro_limo.glb": 182.0, "transporter_modern.glb": 158.0, "van.glb": 150.0}
var truck_colors: Array = [Color.WHITE]
var _truck_sum := 0.0


## Fahrzeugart wählen. Lkw nur auf der Autobahn, ihr Anteil folgt Straße und Uhrzeit. Ohne Klasse: kein Lkw
func pick_model(cls: String) -> int:
	if _model_sum <= 0.0:
		for m in models:
			if int(m[4]) < TRUCK:
				_model_sum += float(m[3])
			else:
				_truck_sum += 1.0
	if _truck_sum > 0.0 and MotorwayFlow.HEAVY.has(cls) and mw.rng.randf() < mw.heavy_share(cls):
		var want := TRAIN if mw.rng.randf() < MotorwayFlow.TRAINS else TRUCK
		for k in models.size():
			if int(models[k][4]) == want:
				return k
	var u := rng.randf() * _model_sum
	for k in models.size():
		if int(models[k][4]) >= TRUCK:
			continue
		u -= float(models[k][3])
		if u <= 0.0:
			return k
	return 0


func _sources() -> void:
	## Zufluss an Rändern des Umkreises und aus Sackgassen: was dort laut Zählung fährt, aber nicht von einer aktiven
	## Straße kommen kann, trifft in zufälligen Abständen ein.
	if not _dirty.is_empty():
		var done := 0
		for n in _dirty.keys():
			_dirty.erase(n)
			_source_node(int(n))
			done += 1
			if done > 25:
				break
	for de in src_t:
		if time < float(src_t[de]):
			continue
		if settled and not hidden_node(net.start_node(de)) and not _from_outside(de):
			src_t[de] = time + 0.5
			continue
		var L := net.len_[net.ensure_edge(de)]
		var i := place(de, clampf(5.5 / maxf(L, 5.6), 0.0, 1.0), 4.0)
		if i >= 0:
			src_t[de] = time - log(maxf(rng.randf(), 0.0001)) / maxf(float(src_r[de]), 0.0001)
		else:
			src_t[de] = time + 0.6
			break                                     # höchstens ein Fehlversuch je Schritt


## Beginnt die Autobahn hier am Kartenrand? Von dort kommt auch dann Verkehr, wenn jemand hinsieht, nur nicht aus nächster Nähe
func _from_outside(de: int) -> bool:
	if e_mw[de >> 1] != 1 or net.inc[net.start_node(de)].size() != 1:
		return false
	var p: Array = net.nodes[net.start_node(de)]["pos"]
	return Vector2(float(p[0]), float(p[p.size() - 1])).distance_to(cam_p) > 260.0


func hidden_node(n: int) -> bool:
	var p: Array = net.nodes[n]["pos"]
	return hidden(float(p[0]), float(p[p.size() - 1]))


func _source_node(n: int) -> void:
	net.ensure_node(n)
	_fit()
	for gd in net.inc[n]:
		if net.de_ok[gd] == 0 or e_act[gd >> 1] == 0:
			src_t.erase(gd)
			src_r.erase(gd)
			continue
		var q := net.flow_day(gd) if not net.no_way_out(gd) else 0.0
		var fed := 0.0
		var outer := net.inc[n].size() == 1
		for g2 in net.inc[n]:
			var di := g2 ^ 1
			if net.de_ok[di] == 0 or di == gd ^ 1:
				continue
			if e_act[di >> 1] == 0:
				outer = true
				continue
			var tt := net.turn_to[di]
			var tp := net.turn_p[di]
			for k in tt.size():
				if tt[k] == gd:
					fed += net.flow_day(di) * (tp[k] - (tp[k - 1] if k > 0 else 0.0))
		var r := maxf(q - fed, 0.0) if outer else 0.0
		if r < 1.0:
			src_t.erase(gd)
			src_r.erase(gd)
			continue
		var per := r * share_of(gd) * level / 3600.0
		src_r[gd] = per
		if not src_t.has(gd):
			src_t[gd] = time - log(maxf(rng.randf(), 0.0001)) / maxf(per, 0.00001)


func _balance() -> void:
	## Menge je Straßenklasse nachführen, nur wo es niemand sieht
	cls_have.fill(0)
	for i in hi:
		if mode[i] == FLOW or mode[i] == GUIDED:
			var l := lane[i]
			var de := net.l_de[l] if net.l_de[l] >= 0 else net.l_de[net.c_to[l]]
			cls_have[e_cls[de >> 1]] += 1
	if act.is_empty():
		return
	for t in 40:
		var ei := act[rng.randi() % act.size()]
		var c := e_cls[ei]
		var need := cls_len_need[c]
		var way := e_mw[ei] == 1       # bis 1,5 km lange Kanten: dort zählt die Stelle, nicht die Kantenmitte
		if float(cls_have[c]) > need * 0.96 - 0.5 or not (way or hidden(e_mx[ei], e_mz[ei])):
			continue
		var de := ei * 2 + (rng.randi() & 1)
		if net.de_ok[de] == 0 or net.no_way_out(de):
			de ^= 1                                       # nicht in eine Sackgasse hinein, dort stünde er am Ende herum
		if net.no_way_out(de):
			continue
		if rng.randf() * 30.0 > float(net.edges[ei]["len"]) or net.de_ok[de] == 0:
			continue
		var u := rng.randf()
		if way:
			var q := net.at(net.ensure_edge(de), u * float(net.edges[ei]["len"]))
			if not hidden(q.x, q.z):
				continue
		if place(de, u, 9.0) >= 0:
			cls_have[c] += 1
	for t in 12:
		var i := rng.randi() % maxi(hi, 1)
		if i >= hi or mode[i] != FLOW or ext[i] > 0:
			continue
		var l := lane[i]
		var de := net.l_de[l] if net.l_de[l] >= 0 else net.l_de[net.c_to[l]]
		var c := e_cls[de >> 1]
		if float(cls_have[c]) > cls_len_need[c] * 1.12 + 1.5 and hidden_at(i):
			remove(i)
			cls_have[c] -= 1


# --- Hindernisse von außen (Spieler, Bahnen, Wracks) -----------------------------------------------------------------
## list: je Hindernis [x, z, Richtung x, Richtung z, halbe Länge, halbe Breite, Tempo, Vorschau]. Vorschau = 1: hier fährt
## gleich eine Straßenbahn durch, gilt nur für Fahrlinien, die ihren Weg kreuzen.
## Eintrag: [x, z, Richtung x, z, halbe Länge, halbe Breite, Tempo, Art, Straßenbahn, Zusatz, Höhe, Krümmung], die letzten fünf
## wahlweise. Krümmung (1/m, rechts positiv) nur beim Fahrweg einer Bahn: In Kurven schert der Wagenkasten aus.
## Art 0 = Körper, 1 = Fahrweg einer nahenden Bahn (Zusatz: ihr Streckenstand dort, statt des Tempos die Sekunden bis dahin),
## 2 = haltende Bahn mit Fahrgastwechsel (Zusatz: seitlicher Abstand einer Insel), 3 = wie 1, aber noch weit voraus: Die Bahn
## sieht nur nach, ob dort jemand steht.
const PERSON := 9                             # Art eines Hindernisses: jemand zu Fuß, zählt nur auf der Autobahn (sonst regelt es AICar)


func set_blockers(list: Array) -> void:
	for l in blk:
		l_blk[l] = 0
	blk.clear()
	flat.clear()
	blk_tram.clear()
	blk_side.clear()
	rail_soon.clear()
	rail_onc.clear()
	tram_gap.clear()
	mw.any = false
	var zone := {}                                # querende Bahn -> {Straßenbahn: [Anfang, Ende, Streckenstand der Straßenbahn am Anfang des Stücks, am Ende]}
	var tails := {}                               # Straßenbahn -> [Mitte und halbe Länge ihrer Wagenteile]
	var soon: Array = []                          # davon die, die sie in den nächsten Sekunden erreicht: [Bahn, Straßenbahn]
	var ways := {}                                # Straßenbahn -> Stücke ihres Fahrwegs
	var owner := {}                               # Bahn -> Straßenbahn, von der ihr letztes Hindernis stammt
	var rooms := {}                               # Bahn -> Stücke neben einer entgegenkommenden Bahn [Anfang, Ende, nötiger Platz]
	var same := {}                                # Bahn -> Straßenbahn, deren Wagenkasten in gleicher Richtung darauf fährt
	for o in list:
		var x: float = o[0]
		var z: float = o[1]
		var d := Vector2(o[2], o[3])
		var hl: float = o[4]
		var hw: float = o[5]
		var kind := int(o[7]) if o.size() > 7 else 0
		var tram: bool = o.size() > 8 and int(o[8]) != 0
		if tram and (kind == 1 or kind == 3):
			if not ways.has(int(o[8])):
				ways[int(o[8])] = []
			(ways[int(o[8])] as Array).append(o)
		elif tram and kind == 0:
			if not tails.has(int(o[8])):
				tails[int(o[8])] = []
			(tails[int(o[8])] as Array).append(o)
		var far := 8.0 if kind == 2 else hl + 1.5
		for l in net.near(x, z, hl + (8.0 if kind == 2 else 2.0)):
			if l >= l_blk.size() or (kind == PERSON and net.l_mw[l] != 1):
				continue
			var bx := net.l_box[l]                    # die genaue Rechnung lohnt nur bei wenigen Bahnen
			if x < bx.position.x - far or z < bx.position.y - far or x > bx.end.x + far or z > bx.end.y + far:
				continue
			if tram and kind < 2 and net.l_de[l] < 0 and net.l_k[l] != LaneNet.Move.STRAIGHT:
				_bow_out(l, Vector2(x, z), d, hl)
			var q := net.project(l, x, z)
			if absf(q.y) > far + 0.5:
				continue
			var t := net.dir_at(l, q.x)
			var td := t.dot(d)
			var c := absf(td)
			var sn := sqrt(maxf(1.0 - c * c, 0.0))
			var along := hl * c + hw * sn
			var side := hl * sn + hw * c
			if tram and kind < 2 and td < -0.95 and absf(q.y) < 4.2:
				var ro: Vector2 = rail_onc.get(l, Vector2(INF, -INF))
				rail_onc[l] = Vector2(minf(ro.x, q.x - along), maxf(ro.y, q.x + along))
			var off := absf(q.y) > (8.0 if kind == 2 else (side + (1.1 if td < 0.985 else 2.9) if tram else side + 0.95))
			if off and not (tram and kind != 2 and net.l_de[l] < 0 and net.l_k[l] != LaneNet.Move.STRAIGHT and td < 0.985):
				continue                              # Ein Linksabbieger beginnt weit daneben und biegt erst dann auf die Bahn zu
			if o.size() > 10 and absf(net.at(l, q.x).y - float(o[10])) > 3.5:
				continue                              # Brücke darüber oder Straße darunter
			if q.x <= 0.01 or q.x >= net.len_[l] - 0.01:
				# Die Mitte liegt vor oder hinter dieser Bahn. Zählt nur, was wirklich bis auf sie reicht: Sonst gälte der Wagen
				# kurz vor einer haltenden Straßenbahn als eingeklemmt, bliebe stehen, und sie wartete auf ihn.
				var p0 := net.at(l, q.x)
				if Vector2(p0.x - x, p0.z - z).length() > along + side:
					continue
				q.x += (x - p0.x) * t.x + (z - p0.z) * t.y
				if q.x + along <= 0.0 or q.x - along >= net.len_[l]:
					continue
			var spd := float(o[6]) * td
			# 1 = in Fahrtrichtung der Bahn, -1 = Gegenverkehr daneben, 0 = quert. Spitz abzweigende Straßen queren das Gegengleis
			# unter weniger als 30 Grad, deshalb gilt für den Gegenverkehr die engere Grenze.
			var rel := 1 if td > 0.85 else (-1 if td < -0.985 else 0)
			if tram and td >= 0.985 and kind != 2 and absf(q.y) - LaneLayout.BODY >= CAR_ROOM:
				# Fahrstreifen neben dem Gleis: Platz bis zum Wagenkasten, in Kurven weniger. Liegt er näher, gehört er zum Gleis.
				if kind == 0:
					_side_by(l, q.x, Vector2(x, z), d, hl, spd)
					continue
				var swing := 0.0
				if o.size() > 11:
					swing = absf(float(o[11])) * (23.0 if float(o[11]) * q.y > 0.0 else 6.0)
				var room := absf(q.y) - LaneLayout.BODY - swing
				if kind == 1 and room < WIDE_ROOM:
					var e: PackedFloat32Array = blk_side.get(l, PackedFloat32Array())
					e.append_array(PackedFloat32Array([q.x - along, q.x + along, -99.0, room, -signf(q.y)]))
					blk_side[l] = e
				continue
			var from := q.x - along
			var to := q.x + along
			if tram and kind != 2 and (c < 0.985 or (rel == -1 and net.l_de[l] < 0)):
				# Schräg zum Gleis ist die Schätzung zu grob: Wer schon vorbei ist, gälte noch als versperrt und die Bahn wartete
				# auf ihn, er auf sie. Beide müssen dasselbe Stück meinen. Ein Linksabbieger beginnt als Gegenverkehr und quert
				# erst weiter vorn, auch dann zählt das Stück und nicht die Richtung an einer einzelnen Stelle.
				var ex := _covered(l, q.x, along + side, Vector2(x, z), d, hl + 0.2, hw + 0.95, float(o[11]) if o.size() > 11 else 0.0)
				if ex.x <= ex.y:
					from = ex.x
					to = ex.y
					if rel == -1:
						rel = 0
				elif rel != -1 or off:
					continue
			elif off:
				continue
			if tram and rel == -1 and kind < 2 and absf(q.y) < 2.8:
				# Gegenverkehr weicht zum Rand aus, und zwar schon, bevor die Bahn neben ihm ist
				var bow := 0.0
				if o.size() > 11:
					bow = absf(float(o[11])) * (23.0 if float(o[11]) * q.y < 0.0 else 6.0)
				if not rooms.has(l):
					rooms[l] = []
				(rooms[l] as Array).append([q.x - along, q.x + along, LaneLayout.BODY + PASS_AIR + minf(bow, BOW_MAX) - absf(q.y)])
			if kind == 1 or kind == 3:
				if tram and rel == 0:
					if not zone.has(l):
						zone[l] = {}
					var z0: Array = zone[l].get(int(o[8]), [INF, -INF, INF, -INF, 1.0])
					zone[l][int(o[8])] = [minf(z0[0], from), maxf(z0[1], to), minf(z0[2], float(o[9]) - hl), maxf(z0[3], float(o[9]) + hl), minf(z0[4], sn)]
					if kind == 1:
						blk_tram[l] = true
						soon.append([l, int(o[8])])
					continue                          # wird als Ganzes gesperrt (_close_ways)
				if kind == 3:
					continue
				# Von der Seite kommend wartet man die Bahn ab, statt sich vor sie zu setzen
				var joins := rel == 1 and net.l_de[l] < 0 and not rail_soon.has(net.c_from[l]) and not blk_tram.has(net.c_from[l])
				if rel != 0 and not joins:
					var r: Vector2 = rail_soon.get(l, Vector2(INF, -INF))
					rail_soon[l] = Vector2(minf(r.x, q.x - along), maxf(r.y, q.x + along))
					continue                          # auf gemeinsamem Gleis fährt man vor der Bahn her und räumt es nicht
				spd = -99.0
			elif kind == 2:
				# Fahrgäste gehen über die Fahrbahn: Alle Streifen rechts der Bahn warten, außer hinter einer Insel
				if td < 0.85 or q.y > -(side + 0.95) or -q.y > float(o[9]) + 0.9 or not _by_track(l):
					continue
				spd = -98.0
			elif tram and rel == -1:
				continue
			elif tram and rel == 0:
				spd = 0.0                             # sie fährt quer durch, nicht vor einem her: erst fahren, wenn auch ihr Heck fort ist
			if tram:
				blk_tram[l] = true
				if kind == 0 and rel == 1:
					same[l] = int(o[8])
			var a: PackedFloat32Array = blk.get(l, PackedFloat32Array())
			# Überlappende Stücke derselben Straßenbahn zusammenfassen. Kommen zwei zugleich, bleibt jedes für sich: Wer das Gleis der
			# einen gerade räumt, muss vor dem der anderen trotzdem anhalten. Ebenso bleibt der Wagenkasten vom Fahrweg getrennt.
			var id := int(o[8]) if tram else 0
			if not a.is_empty() and int(owner.get(l, 0)) == id and (a[a.size() - 1] < -90.0) == (spd < -90.0) and a[a.size() - 3] <= to and a[a.size() - 2] >= from:
				a[a.size() - 3] = minf(a[a.size() - 3], from)
				a[a.size() - 2] = maxf(a[a.size() - 2], to)
			else:
				a.append(from)
				a.append(to)
				a.append(spd)
			owner[l] = id
			blk[l] = a
			l_blk[l] = 1
			if net.l_mw[l] > 0:
				mw.any = true
	_close_ways(zone, soon, ways, tails)
	for l: int in same:
		_await_tail(l, tails[same[l]])
	_clear_first(zone, ways)
	for l: int in rooms:
		_make_room(l, rooms[l], 0.0, l, 0)
	for id: int in ways:
		_in_path(id, ways[id])


## Eine Straßenbahn schwenkt von der Seite auf Bahn l ein, und ihr Heck kommt noch: Dann ist sie kein Vordermann, dem man folgt.
## Die Stelle, an der sie den Streifen berührt, bleibt stehen, bis ihr letzter Wagen vorbei ist, also hält man davor.
func _await_tail(l: int, parts: Array) -> void:
	for p: int in ([net.c_from[l]] if net.l_de[l] < 0 else net.l_prev[l]):
		if blk_tram.has(p):
			return                                    # sie fährt schon auf meinem Streifen, ihr Heck ist vor mir
	var a: PackedFloat32Array = blk[l]
	var from := INF
	for k in range(0, a.size(), 3):
		if a[k + 2] > -90.0:
			from = minf(from, a[k])
	if from < 0.5 or from == INF:
		return
	var t: Array = parts[parts.size() - 1]
	var d := Vector2(t[2], t[3])
	var q := net.at(l, from)
	if (Vector2(q.x - float(t[0]), q.z - float(t[1]))).dot(d) + float(t[4]) < 1.0:
		return
	for k in range(0, a.size(), 3):
		if a[k + 2] > 0.0:
			a[k + 2] = 0.0
	blk[l] = a


const CAR_ROOM := 1.0                         # weniger Platz zwischen Streifenmitte und Bahn reicht auch keinem Pkw
const WIDE_ROOM := 1.9                        # ab hier fährt jeder ungehindert vorbei


## Im Bogen braucht ein Fahrzeug mehr Platz, als sein Streifen breit ist, ein langes am meisten: Vor dem Abbiegen schwenkt das
## Heck nach außen, beim Einbiegen die vordere Ecke. Läuft dort eine Straßenbahn daneben (Stück at, Richtung d), wartet es davor.
func _bow_out(l: int, at: Vector2, d: Vector2, hl: float) -> void:
	var L := net.len_[l]
	var t0 := net.dir_at(l, 0.0)
	var t1 := net.dir_at(l, L)
	var turn := signf(t0.angle_to(t1))
	for e in 2:
		var t := t0 if e == 0 else t1
		if absf(t.dot(d)) < 0.95:
			continue
		var p := net.at(l, 0.0 if e == 0 else L)
		var rel := at - Vector2(p.x, p.z)
		var u := rel.dot(t)
		var y := t.cross(rel) * turn                  # negativ: auf der Außenseite des Bogens
		if y > 0.0 or -y - LaneLayout.BODY > 2.7 or u + hl < (-9.0 if e == 0 else -4.0) or u - hl > (3.0 if e == 0 else 9.0):
			continue
		var o: PackedFloat32Array = blk_side.get(l, PackedFloat32Array())
		o.append_array(PackedFloat32Array([0.0, L, -99.0, -y - LaneLayout.BODY, 0.0]))
		blk_side[l] = o
		return


## Bahn l neben einem Wagenteil der Straßenbahn (Mitte at, Richtung d, halbe Länge hl): Platz zwischen Streifenmitte und
## Wagenkasten, stückweise. Lange Wagenteile stehen in Kurven über, und mancher Streifen führt weiter vorn auf das Gleis.
func _side_by(l: int, x: float, at: Vector2, d: Vector2, hl: float, spd: float) -> void:
	var e: PackedFloat32Array = blk_side.get(l, PackedFloat32Array())
	var u := maxf(x - hl - 0.4, 0.0)
	var end := minf(x + hl + 0.4, net.len_[l])
	while u < end:
		var w := minf(u + 2.0, end)
		var p := net.at(l, u)
		var q := net.at(l, w)
		var room := minf(absf((Vector2(p.x, p.z) - at).cross(d)), absf((Vector2(q.x, q.z) - at).cross(d))) - LaneLayout.BODY
		if room < 3.5:
			e.append_array(PackedFloat32Array([u, w, spd, room, signf((Vector2(p.x, p.z) - at).cross(d)) * -1.0]))
		u = w
	if not e.is_empty():
		blk_side[l] = e


## Wo der Fahrweg einer Straßenbahn eine Straße schräg quert, wird das ganze gemeinsame Stück auf einmal gesperrt, auch über mehrere
## kurze Bahnen hinweg. Sonst hält ein Linksabbieger am Anfang des Teils, den sie zuerst erreicht. Das liegt noch in ihrem Weg, weil
## sich das gesperrte Stück auf ihn zu verlängert, je näher sie kommt: Dann stünden sich beide gegenüber.
## Gesperrt bleibt es, bis ihr letzter Wagen vorbei ist: Im Bogen schwenken die hinteren Teile weiter aus als die Front. Und nach
## einem Halt vor Querverkehr noch einen Augenblick, sonst rollte beim Anfahren gleich der Nächste hinein.
func _close_ways(zone: Dictionary, soon: Array, ways: Dictionary, tails: Dictionary) -> void:
	var done := {}
	while not soon.is_empty():
		var e: Array = soon.pop_back()
		if done.has(e):
			continue
		done[e] = true
		var l: int = e[0]
		var z: Array = zone[l][e[1]]
		var h: Array = closed.get(e, [z[0], z[1], z[2], z[3], time, z[4]])
		h = [minf(h[0], z[0]), maxf(h[1], z[1]), minf(h[2], z[2]), maxf(h[3], z[3]), time, minf(h[5], z[4])]
		closed[e] = h
		_close(l, h)
		if float(z[0]) > JOINED:
			continue
		for p: int in ([net.c_from[l]] if net.l_de[l] < 0 else net.l_prev[l]):
			if zone.has(p) and zone[p].has(e[1]) and float(zone[p][e[1]][1]) > net.len_[p] - JOINED:
				soon.append([p, e[1]])
	for e: Array in closed.keys():
		if done.has(e):
			continue
		var h: Array = closed[e]
		if not ways.has(e[1]) or not tails.has(e[1]):
			closed.erase(e)
			continue
		var o: Array = ways[e[1]][0]
		var front := float(o[9]) - 3.0
		var back := 0.0
		for t: Array in tails[e[1]]:
			back = maxf(back, Vector2(o[0], o[1]).distance_to(Vector2(t[0], t[1])) + float(t[4]))
		if front - back > float(h[3]) or (front < float(h[2]) - 0.5 and time - float(h[4]) > 1.5):
			closed.erase(e)
		else:
			_close(e[0], h)


func _close(l: int, h: Array) -> void:
	var a: PackedFloat32Array = blk.get(l, PackedFloat32Array())
	a.append_array(PackedFloat32Array([h[0], h[1], -99.0]))
	blk[l] = a
	l_blk[l] = 1
	blk_tram[l] = true
	flat[l] = minf(flat.get(l, 1.0), h[5])


var flat := {}                                # querende Bahn -> Sinus des flachsten Winkels zum Gleis
var closed := {}                              # [Bahn, Straßenbahn] -> [Anfang, Ende, ihr Streckenstand am Anfang und Ende, zuletzt nah, Sinus]
const JOINED := 1.5                           # Lücke (m) zwischen zwei Stücken, die noch als eines gelten


## Wer schon im gemeinsamen Stück steht, muss es erst verlassen können: Die Straßenbahn hält vor dessen Anfang. Hielte sie erst
## kurz vor dem Wagen, stünde sie dem Linksabbieger auf seinem weiteren Bogen im Weg und beide warteten aufeinander.
func _clear_first(zone: Dictionary, ways: Dictionary) -> void:
	for l: int in zone:
		for id: int in zone[l]:
			var z: Array = zone[l][id]
			var o: Array = ways[id][0]
			var front := float(o[9]) - 3.0
			var u := 3.0 / maxf(float(o[6]), 0.1)
			var j := l_first[l]
			while j >= 0:
				if s[j] > float(z[0]) + 0.3 and s[j] - ln[j] < float(z[1]) and mode[j] != GHOST:
					# Sein Weg führt oft auf den nächsten Bahnen weiter durch dasselbe Stück
					var stand: float = z[2]
					var last: float = z[1]
					var rest := last - s[j] + ln[j] + 0.5      # Weg, bis auch sein Heck heraus ist
					var m := l
					for q in range(pi[j] + 1, mini(pi[j] + 6, path[j].size())):
						if last < net.len_[m] - JOINED:
							break
						m = path[j][q]
						if not zone.has(m) or not zone[m].has(id) or float(zone[m][id][0]) > JOINED:
							break
						stand = minf(stand, zone[m][id][2])
						last = zone[m][id][1]
						rest += last + net.len_[path[j][q - 1]] - float(zone[path[j][q - 1]][id][1])
					if v[j] < 2.5 or rest / v[j] > (stand - front) / u - 0.7:
						_report(id, stand, 0.0, true)
				j = ahead[j]


## Stück der Bahn l (Anfang, Ende), das in einem Rechteck um at liegt: Richtung d, halbe Länge hl, halbe Breite hw. Ende vor
## Anfang heißt: Sie führt daran vorbei. In einer Kurve (bend, rechts positiv) schert der Wagenkasten aus. Wo die Bahn l dem
## Rechteck genau entgegenläuft und daneben Platz ist, quert sie nicht.
func _covered(l: int, x: float, reach: float, at: Vector2, d: Vector2, hl: float, hw: float, bend := 0.0) -> Vector2:
	var r := Vector2(INF, -INF)
	# Feste Stellen auf der Bahn, unabhängig vom Messpunkt: Sonst wanderte der Anfang des Stücks von Aufruf zu Aufruf hin und her
	var u := floorf(maxf(x - reach, 0.0) / 0.7) * 0.7
	var end := minf(x + reach, net.len_[l])
	while u <= end:
		var p := net.at(l, u)
		var rel := Vector2(p.x, p.z) - at
		var y := d.cross(rel)
		var bow := minf(absf(bend) * (23.0 if bend * y < 0.0 else 6.0), 0.9)
		if absf(rel.dot(d)) < hl and absf(y) < hw + bow and (absf(y) < 2.0 or net.dir_at(l, u).dot(d) > -0.985):
			r = Vector2(minf(r.x, u), maxf(r.y, u))
		u += 0.7
	return r


## Wer steht oder fährt der Straßenbahn wirklich im Weg? Es zählt der Umriss des Fahrzeugs, nicht seine Stelle auf der Bahn: Ein
## Gelenkbus, dessen Front schon in der Seitenstraße ist, sperrt das Gleis noch mit dem Heck, und ein Fahrzeug, das schräg quert,
## ragt weiter vor als seine Mitte. Gemeldet wird der Erste vor ihr. Wer quert, zählt nur, wenn er nicht fort ist, bis sie kommt.
func _in_path(id: int, ps: Array) -> void:
	var box := Rect2(ps[0][0], ps[0][1], 0.0, 0.0)
	for o: Array in ps:
		box = box.expand(Vector2(o[0], o[1]))
	box = box.grow(4.0)
	var front := float(ps[0][9]) - 3.0            # das erste Stück liegt 3 m vor ihrer Front
	for i in hi:
		if mode[i] == FREE or mode[i] == GHOST or not net.l_box[lane[i]].grow(ln[i] + 1.0).intersects(box):
			continue
		var ax := axles(i)
		var f := Vector2(ax[0].x, ax[0].z)
		var h := (f - Vector2(ax[1].x, ax[1].z)).normalized()
		var hl := ln[i] * 0.5
		var hw := wd[i] * 0.5
		var m := f - h * ln[i] * 0.31
		if not box.grow(hl).has_point(m):
			continue
		for o: Array in ps:
			var rel := m - Vector2(o[0], o[1])
			if rel.length_squared() > (hl + hw + 3.5) * (hl + hw + 3.5) or o.size() > 10 and absf(ax[0].y - float(o[10])) > 3.5:
				continue
			var d := Vector2(o[2], o[3])
			var c := h.dot(d)
			var sn := d.cross(h)                      # rechts positiv
			var with := c > 0.85
			if not with and int(o[7]) == 3 and v[i] > 1.5:
				continue                              # noch weit weg, und er fährt
			# In Kurven schert der Wagenkasten aus, vorn nach außen
			var k := float(o[11]) if o.size() > 11 else 0.0
			# Neben einem Wagen in gleicher Richtung kommt sie nur mit PASS_AIR vorbei, sonst fährt sie hinter ihm her (wie er hinter ihr)
			# Gegenverkehr rückt nach derselben Rechnung beiseite (_make_room), hier etwas knapper: Sonst wartete sie auf eine stehende
			# Schlange, an der sie vorbeikommt, und die Schlange auf einen Linksabbieger, der vor ihr steht.
			var air := PASS_AIR if with else (0.0 if v[i] < 1.0 else 0.1)
			var left := -LaneLayout.BODY - air - minf(absf(k) * (23.0 if k > 0.0 else 6.0), BOW_MAX)
			var right := LaneLayout.BODY + air + minf(absf(k) * (23.0 if k < 0.0 else 6.0), BOW_MAX)
			var hit := _clip(rel.dot(d), d.cross(rel), Vector2(c, sn), hl, hw, left, right)
			if hit.x > float(o[4]) or hit.y < -float(o[4]):
				continue
			var at := float(o[9]) + maxf(hit.x, -float(o[4]))
			if not with and at - front < 1.0:
				# Sie steht schon neben ihm. Dann zählt nur, was sie wirklich berühren würde, sonst warteten beide aufeinander.
				hit = _clip(rel.dot(d), d.cross(rel), Vector2(c, sn), hl, hw, 0.05 - LaneLayout.BODY, LaneLayout.BODY - 0.05)
				if hit.x > float(o[4]) or hit.y < -float(o[4]):
					continue
			var u := 0.0
			if with:
				u = v[i] * c
			elif v[i] >= 1.0:
				if absf(sn) > 0.15:
					# Weg, bis auch das Heck heraus ist
					var y := d.cross(rel) * signf(sn)
					var need := (right if sn > 0.0 else -left) + hl * absf(sn) + hw * absf(c) - y
					if need / absf(sn) / v[i] < float(o[6]) - 0.5:
						break
				elif mode[i] != FLOW or lat_to[i] - lat[i] > hw - left - absf(d.cross(rel)) - 0.12:
					break                             # Gegenverkehr, der gerade zur Seite rückt
			if not with and v[i] < 1.5 and at - front > 0.3:
				must_go[i] = time + 0.5               # sie hält davor und lässt ihn heraus
			_report(id, at, u, not with)
			break


## Für die Straßenbahn zählt nicht der Nächste vor ihr, sondern wer sie zuerst zum Bremsen zwingt: Hinter einem fahrenden Wagen
## kann einer stehen, und den sähe sie sonst erst, wenn der vordere vorbei ist.
func _report(id: int, at: float, u: float, cross: bool) -> void:
	var was: Array = tram_gap.get(id, [])
	if was.is_empty() or at + u * u / 2.4 < float(was[0]) + float(was[1]) * float(was[1]) / 2.4:
		tram_gap[id] = [at, u, cross]


## Rechteck (Mitte u längs, w quer; Richtung h; halbe Länge hl, halbe Breite hw) im Streifen left bis right: Anfang und Ende
## längs. Ende vor Anfang heißt: Es liegt ganz daneben.
static func _clip(u: float, w: float, h: Vector2, hl: float, hw: float, left: float, right: float) -> Vector2:
	var a := h * hl
	var b := Vector2(-h.y, h.x) * hw
	var p := [Vector2(u, w) + a + b, Vector2(u, w) + a - b, Vector2(u, w) - a - b, Vector2(u, w) - a + b]
	var r := Vector2(INF, -INF)
	for i in 4:
		var p0: Vector2 = p[i]
		var p1: Vector2 = p[(i + 1) % 4]
		if p0.y >= left and p0.y <= right:
			r = Vector2(minf(r.x, p0.x), maxf(r.y, p0.x))
		for e: float in [left, right]:
			if (p0.y - e) * (p1.y - e) < 0.0:
				var x := lerpf(p0.x, p1.x, (e - p0.y) / (p1.y - p0.y))
				r = Vector2(minf(r.x, x), maxf(r.y, x))
	return r


## Gehört die Bahn zu einer Straße mit Gleisen in der Fahrbahn?
func _by_track(l: int) -> bool:
	var de := net.l_de[l] if net.l_de[l] >= 0 else net.l_de[net.c_to[l]]
	return net.edges[de >> 1].has("tracks")


## Gegenverkehr rückt neben einer Straßenbahn an den Rand, und zwar rechtzeitig: Wer noch auf einer der Bahnen davor fährt (off =
## Weg bis zum Anfang von goal), erfährt es auch schon. In den Straßendaten sind manche Stücke nur wenige Meter lang.
func _make_room(l: int, list: Array, off: float, goal: int, depth: int) -> void:
	var j := l_last[l]
	while j >= 0:
		if mode[j] == FLOW and goal_l[j] < 0 and (depth == 0 or path[j].find(goal, pi[j]) >= 0):
			var x := s[j] - off
			var by := -INF
			for q: Array in list:
				if x - ln[j] < q[1] and x > q[0] - ROOM_AHEAD:
					by = maxf(by, q[2])
			var y := by + wd[j] * 0.5
			if y > 0.02:
				# Die engste Stelle zählt, und zwar bis die ganze Bahn vorbei ist: Im Bogen rückte er sonst schon neben ihrer Mitte zurück
				lat_to[j] = clampf(y, lat_to[j] if by_t[j] > time else 0.0, 0.75)
				by_t[j] = time + 1.5
		j = behind[j]
	if depth > 7:
		return
	var near := INF
	for q: Array in list:
		near = minf(near, q[0])
	if near + off > ROOM_AHEAD:
		return
	if net.l_de[l] < 0:
		_make_room(net.c_from[l], list, off + net.len_[net.c_from[l]], goal, depth + 1)
	else:
		for c in net.l_prev[l]:
			_make_room(c, list, off + net.len_[c], goal, depth + 1)


const ROOM_AHEAD := 45.0                      # so weit vorher (m) rückt der Gegenverkehr zur Seite
const BOW_MAX := 0.4                          # höchstens so viel (m) schert der Wagenkasten in den Bögen der Straßen aus


## Fahrzeug von außen (Bus, Einsatzfahrt, Rückkehr nach einem Unfall) auf Bahn l einsetzen, wenn dort Platz ist
func put(l: int, x: float, L: float, W: float, special: int, need: float) -> int:
	x = clampf(x, 0.05, net.len_[l] - 0.05)
	var f := _first_ahead(l, x)
	var r := behind[f] if f >= 0 else l_last[l]
	if f >= 0 and s[f] - ln[f] - x < need:
		return -1
	if r >= 0 and x - L - s[r] < need:
		return -1
	if f < 0:
		for c in net.l_next[l]:
			if l_first[c] >= 0 and net.len_[l] - x + s[l_first[c]] - ln[l_first[c]] < need:
				return -1
	var i := add(l, x, 0.0, L, W, GUIDED, special)
	model[i] = 0
	random_driver(i, CAR)
	return i


func clear_all() -> void:
	for i in hi:
		if mode[i] == FLOW:
			remove(i)


var refill_next := false                     # Traffic besetzt beim nächsten Abgleich alles neu


## Nach dem Leeren alle Straßen im Umkreis neu besetzen, ohne Rücksicht auf das Blickfeld
func refill() -> void:
	# alle Kanten abmelden: der nächste Schritt geht den ganzen Umkreis durch und besetzt ihn wie beim Start
	settled = false
	src_t.clear()
	src_r.clear()
	for ei in act:
		e_act[ei] = 0
	act.clear()


## Spieler: Fährt er auf einem Streifen, reiht er sich wie jedes andere Fahrzeug in die Liste ein. So hält der Verkehr
## Abstand zu ihm, lässt ihn einfädeln und achtet an der Kreuzung auf seine Vorfahrt.
var fresh := false                           # der Spieler steht plötzlich woanders (traffic.gd)
var _blk_was: Array = []
var new_blk = null                           # Hindernisliste für den nächsten Schritt
var player_in: Array = []                    # [x, z, Richtung x, Richtung z, Tempo, halbe Länge, halbe Breite] oder leer
var pl := -1
var pl_queue := false                        # der Spieler steht, weil es vor ihm nicht weitergeht (Rot, Schlange)


func _player_step() -> void:
	var bl := -1
	var bx := 0.0
	var by := 0.0
	if not player_in.is_empty():
		var x: float = player_in[0]
		var z: float = player_in[1]
		var d := Vector2(player_in[2], player_in[3])
		var best := 1.5
		for l in net.near(x, z, 3.0):
			if l >= l_first.size():
				continue
			var q := net.project(l, x, z)
			var w := absf(q.y) - (0.4 if pl >= 0 and lane[pl] == l else 0.0) + (0.3 if net.l_de[l] < 0 else 0.0)
			if w < best and q.x > 0.02 and q.x < net.len_[l] - 0.02 and net.dir_at(l, q.x).dot(d) > 0.86:
				best = w
				bl = l
				bx = q.x
				by = q.y
	# Steht er grundlos herum, ist er kein Verkehrsteilnehmer mehr, dem man an der Kreuzung Vorrang lässt, sondern ein
	# Hindernis (set_blockers): Wer nicht genau dort entlang muss, fährt weiter
	if player_in.size() > 7 and float(player_in[7]) > 6.0:
		bl = -1
	if bl < 0:
		if pl >= 0:
			remove(pl)
			pl = -1
		pl_queue = false
		return
	var vp := maxf(float(player_in[4]), 0.0)
	var hl: float = player_in[5]
	var front := minf(bx + hl, net.len_[bl])
	if pl < 0:
		pl = add(bl, front, vp, hl * 2.0, float(player_in[6]) * 2.0, GHOST)
	else:
		_unlink(pl)
		_link(pl, bl, front)
	path[pl] = PackedInt32Array([bl])
	pi[pl] = 0
	v[pl] = vp
	ln[pl] = front - bx + hl
	lat[pl] = by
	var to_end := net.len_[bl] - front
	pl_queue = (ahead[pl] >= 0 and s[ahead[pl]] - ln[ahead[pl]] - front < 9.0) \
			or (to_end < 45.0 and net.l_de[bl] >= 0 and net.l_ph[bl] >= 0 and SignalCtl.state(net.l_ctl[bl], net.l_ph[bl], sig_t) != SignalCtl.GREEN)
	if net.l_de[bl] >= 0 and vp > 1.5:
		var d := net.len_[bl] - front
		if d < 70.0:
			for c in net.l_next[bl]:
				_announce(pl, c, time + d / vp, d < vp * vp / 8.0 + 2.0)


# --- Rechenschritt ----------------------------------------------------------------------------------------------------
func step(dt: float) -> void:
	time += dt
	_tick += 1
	if new_blk != null:
		set_blockers(new_blk)
		_blk_was = new_blk
		new_blk = null
	_player_step()
	_scan_edges(1500 if settled else 100000)
	if fresh or not settled:
		# Umkreis eben erst besetzt oder der Spieler versetzt: Die Bahnen um ihn sind jetzt erst da
		fresh = false
		set_blockers(_blk_was)
		mw.clear_way()
	_sources()
	if _tick % 6 == 0:
		_count_squares()
	var every := clampi(roundi(0.13 / dt), 1, 12)
	var ph := _tick % every
	var tdt := dt * float(every)
	for i in hi:
		if i % every == ph and (mode[i] == FLOW or mode[i] == GUIDED):
			_think(i, tdt)
	_move(dt)
	_corr_t -= dt
	if _corr_t <= 0.0:
		_corr_t = 0.7
		_balance()
	if not settled and time > 0.5:
		settled = true


## Fahrzeuge auf den großen Plätzen zählen, siehe LaneNet._find_squares
const SQUARE_FILL := 0.4                      # bis zu diesem Anteil des Stauraums darf eingefahren werden
var square_n := PackedInt32Array()


func _count_squares() -> void:
	square_n.resize(net.square_room.size())
	square_n.fill(0)
	if square_n.is_empty():
		return
	for i in hi:
		if mode[i] == FLOW or mode[i] == GUIDED:
			var q := net.square_of(lane[i])
			if q >= 0:
				square_n[q] += 1


## Ist der Platz, auf den Verbindung c von außen führt, schon zu voll?
func _square_full(c: int) -> bool:
	if square_n.is_empty() or net.square_of(net.c_from[c]) >= 0:
		return false
	var q := net.square_of(net.c_to[c])
	return q >= 0 and q < square_n.size() and square_n[q] >= int(net.square_room[q] * square_fill)


var square_fill := SQUARE_FILL


## Wartet j, vielleicht über mehrere Vordermänner, darauf, dass i Platz macht? polite = auch, wenn i nur Vorrang hat
func _waits_for(j: int, i: int, polite: bool = false) -> bool:
	for q in 8:
		if v[j] > 0.5 or mode[j] == FREE:
			return false
		if why[j] == 1:
			j = lead[j]
		elif (why[j] == 3 and (polite or w_hard[j] > 0)) or why[j] == 4:
			j = w_on[j]
		else:
			return false
		if j < 0:
			return false
		if j == i:
			return true
	return false


# --- Lage im Raum -----------------------------------------------------------------------------------------------------
## Vorder- und Hinterachse eines Fahrzeugs als [Vector3 vorn, Vector3 hinten]. Beide liegen auf dem Fahrweg. Um eine enge Ecke ist
## die Luftlinie zwischen ihnen kürzer als der Achsstand, dann liegt die Hinterachse weiter zurück: Mit dem Weg entlang der Bahn
## gerechnet stünde das Heck nach außen über den Streifen hinaus, bis in die Straßenbahn daneben.
func axles(i: int) -> Array:
	if knd[i] >= TRUCK and models[model[i]].size() > 7:
		var t: Dictionary = models[model[i]][7]
		return [_pt(i, s[i] - float(t["f"]), lat[i]), _pt(i, s[i] - float(t["f"]) - float(t["b"]), _late(i, float(t["b"])))]
	var over := ln[i] * 0.19
	var base := ln[i] * 0.62
	var y := lat[i]
	if y != 0.0:
		y += lat_v[i] * signf(y - lat_to[i]) * base / maxf(v[i], 1.0)
	if al_r[i] != INF:
		y = al_r[i]
	var f := _pt(i, s[i] - over, lat[i])
	var x := s[i] - ln[i] + over
	var r := _pt(i, x, y)
	for q in 2:
		var miss := base - f.distance_to(r)
		if miss < 0.08:
			break
		x -= miss * 1.2
		r = _pt(i, x, y)
	return [f, r]


## Versatz, den eine d Meter hinter der Vorderachse laufende Achse noch hat: Sie folgt beim Fahrstreifenwechsel später
func _late(i: int, d: float) -> float:
	var y := lat[i]
	return y if y == 0.0 else y + lat_v[i] * signf(y - lat_to[i]) * d / maxf(v[i], 1.0)


## Achse des Aufliegers: back = Weg vom Stoßfänger bis dorthin
func tail(i: int, back: float) -> Vector3:
	return _pt(i, s[i] - back, _late(i, back))


## Steht das Fahrzeug am Ende der Karte?
func at_map_end(i: int) -> bool:
	return net.map_end(lane[i]) and s[i] > net.len_[lane[i]] - 1.0


func _pt(i: int, x: float, y: float) -> Vector3:
	var l := lane[i]
	if x < 0.0:
		var pa := path[i]
		var q := pi[i] - 1
		while x < 0.0 and q >= 0 and q < pa.size():
			l = pa[q]
			x += net.len_[l]
			q -= 1
	var p := net.pts[l]
	var c := net.cum[l]
	var n := p.size()
	var k := 1
	while k < n - 1 and c[k] < x:
		k += 1
	var a := p[k - 1]
	var b := p[k]
	var d := c[k] - c[k - 1]
	var t := (x - c[k - 1]) / d if d > 0.001 else 0.0
	var r := a.lerp(b, t)
	if y != 0.0 and d > 0.001:
		r.x -= (b.z - a.z) / d * y
		r.z += (b.x - a.x) / d * y
	return r


