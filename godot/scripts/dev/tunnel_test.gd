class_name TunnelTest
extends Node
## Entwickler: Durchfahrt durch einen Tunnel mit echter Fahrphysik.
##   godot --path . -- --tunneltest=<kachel>:<index>[,<kachel>:<index>…] [--tunnelgas=0.5] [--shot=<png>]
## Mehrere Ketten laufen nacheinander. Zwei Zahlen melden, was man beim Fahren als Fehler spürt: der stärkste Ruck längs (Aufprall,
## m/s je Physikschritt) und die größte Stufe (Sprung der Wagenhöhe gegen das Mittel der Nachbarschritte in cm).
## Setzt das Auto 25 m vor das Anfangsportal der Tunnelkette (city["tunnels"][index] der Kachel), fährt mit
## Pure-Pursuit-Lenkung entlang der Kette und meldet je Sekunde Ort, Höhe über Fahrbahn und Tempo; am Ende, ob
## die Röhre ohne Rücksetzen/Absturz durchfahren wurde.

## Strecke zwischen Waldschlößchenbrücke und Portal je Kette der Kachel 414_5656: Fahrstreifenmitte x, Fahrbahnhöhe, z. So fährt der Test
## vom Deck bis in die Röhre und zurück und misst die Stöße am Brückenende und an der Stirnwand mit
const VORPLATZ := {
	1: [[3282.0, 4.55, -1696.0], [3281.75, 3.8, -1727.8], [3280.95, 3.19, -1749.8], [3280.3, 2.65, -1770.0], [3280.7, 2.51, -1775.0]],
	3: [[3285.7, 4.55, -1696.0], [3286.4, 3.8, -1727.8], [3285.55, 3.19, -1749.8], [3284.9, 2.63, -1770.0], [3285.5, 2.42, -1776.0]],
	0: [[3273.65, 2.66, -1769.4], [3274.95, 3.19, -1749.8], [3276.35, 3.8, -1727.6], [3278.3, 4.55, -1696.0]],
	2: [[3266.8, 2.38, -1774.6], [3269.0, 2.62, -1769.4], [3270.3, 3.19, -1749.8], [3271.7, 3.8, -1727.6], [3275.2, 4.55, -1696.0]],
}

## Straße über dem Tunnel, Mitte: <kachel>:oben0 fährt sie in dieser Richtung, oben1 zurück, 3 m rechts der Mitte
const OBEN := {
	"414_5658": [[3267.7, -1849.0], [3265.8, -1865.7], [3263.9, -1882.6], [3261.4, -1905.3], [3260.3, -1913.2], [3254.4, -1957.8], [3251.4, -1973.6],
		[3247.7, -2002.1], [3245.4, -2019.3], [3243.4, -2034.6], [3242.8, -2049.4], [3241.3, -2063.2]],
}

var main: Node
var pts: Array = []
var _art := ""
var _t := 0.0
var _started := false
var _resets := 0
var _last := Vector3.ZERO
var _min_dy := 99.0
var _max_dy := -99.0
var _s := 0.0
var _gas := 0.5
var _tile := ""
var _idx := 0
var _shot := ""
var _shot_done := false
var _ai_max := 0
var _liste: PackedStringArray = []
var _nr := -1
var _ruck := 0.0
var _ruck_s := 0.0
var _stufe := 0.0
var _stufe_s := 0.0
var _v := 0.0
var _y := PackedFloat32Array()
var _warte := 0.0
var _ruhe := 0.0
var _vorn := 0
var _hinten := false
var _steht := 0.0


func start(m: Node, args: Dictionary) -> void:
	main = m
	_liste = String(args.get("tunneltest", "")).split(",")
	_naechste()
	_gas = float(args.get("tunnelgas", 0.5))
	_shot = String(args.get("tunnelshot", ""))


func _naechste() -> bool:
	_nr += 1
	if _nr >= _liste.size():
		main.get_tree().quit()
		return false
	var spec := _liste[_nr].split(":")
	_tile = spec[0]
	_art = spec[1] if spec.size() > 1 and not spec[1].is_valid_int() else ""
	_idx = int(spec[1]) if spec.size() > 1 and _art == "" else 0
	pts = []
	_started = false
	_vorn = 0
	_hinten = false
	_steht = 0.0
	_t = 0.0
	_resets = 0
	_min_dy = 99.0
	_max_dy = -99.0
	_ruck = 0.0
	_stufe = 0.0
	_y = PackedFloat32Array()
	_warte = 0.0
	_ruhe = 0.0
	return true


static func _nah(a: Vector3, b: Vector3) -> bool:
	return Vector2(a.x - b.x, a.z - b.z).length() < 2.5


func _physics_process(delta: float) -> void:
	if main.get("player") == null:
		return
	var player: PlayerCar = main.player
	if not _started:
		var t = main.world.tiles.get(_tile)
		if t == null:
			# ferne Kachel: über das Spiel dorthin versetzen, es lädt die Umgebung und stellt das Auto ab
			if not main._teleporting and _warte <= 0.0:
				_warte = 0.001
				var k := _tile.split("_")
				var c := Tile.center_of(int(k[0]), int(k[1]))
				main._teleport_to(c.x, c.y, _tile)
			return
		if main._teleporting:
			return
		# Am Anfang der Kette warten, bis auch die Nachbarkacheln stehen: Sonst endet die Röhre am Kachelrand im Leeren
		var alle: Array = (t as Tile).city.get("tunnels", [])
		if _idx < alle.size():
			var q: Array = alle[_idx]["pts"][0]
			if _tile == "414_5656" and _idx in [1, 3]:
				q = [3282.0, -1696.0, 4.6]
			if _art.begins_with("oben"):
				q = OBEN[_tile][0 if _art == "oben0" else -1] + [0.0]
			if _art in ["wege", "luecken", "begehung"]:                # oben hinter der Wand, Leute erscheinen nur bis 125 m um den Spieler
				var g := Tunnels.Bramsch.Grube.new(_tile)
				var o := g.pg[g.pg.size() / 2] + g.aus[g.pg.size() / 2] * 8.0
				q = [o.x, o.y, 0.0]
			if _art == "verkehr" and OBEN.has(_tile):          # über dem Tunnel abstellen, unten soll niemand im Weg stehen
				q = [3259.0, -1978.0, 0.0]
			player.global_position = Vector3(float(q[0]), maxf(main.world.height_at(float(q[0]), float(q[1])), float(q[2])) + 1.5, float(q[1]))
		player.linear_velocity = Vector3.ZERO
		_warte += delta
		if main.world.is_busy() or not main.world._attaching.is_empty():
			_ruhe = 0.0
		_ruhe += delta
		if (_ruhe < 4.0 or _warte < 8.0) and _warte < 90.0:
			return
		var tl: Array = (t as Tile).city.get("tunnels", [])
		if _idx >= tl.size():
			print("TUNNELTEST: keine Kette ", _idx, " in ", _tile)
			_naechste()
			return
		if _art == "boden":
			_boden(tl)
			_naechste()
			return
		if _art == "verkehr":
			_verkehr(tl, delta)
			return
		if _art == "wege":
			_wege(delta)
			return
		if _art == "luecken":
			_luecken(tl)
			_naechste()
			return
		if _art == "begehung":
			if _begehung():
				_naechste()
			return
		if _art == "frei":
			_frei(tl)
			_naechste()
			return
		if _art.begins_with("oben"):
			_weg_oben()
			_fahre(player, "Straße darüber", true)
			return
		for p in tl[_idx]["pts"]:
			pts.append(Vector3(float(p[0]), float(p[2]), float(p[1])))
		if _tile == "414_5656" and VORPLATZ.has(_idx):
			var ein := _idx in [1, 3]
			var roh := []
			for q: Array in VORPLATZ[_idx]:
				roh.append(Vector3(q[0], q[1], q[2]))
			if ein:
				roh.append(pts[0])
			else:
				roh.push_front(pts[-1])
				_hinten = true
			var weg := []
			for i in roh.size() - 1:
				var n := roundi((roh[i] as Vector3).distance_to(roh[i + 1]) / 2.0)
				for k in n:
					weg.append((roh[i] as Vector3).lerp(roh[i + 1], (k + (0.0 if ein else 1.0)) / n))
			if ein:
				_vorn = weg.size()
				pts = weg + pts
			else:
				pts.append_array(weg)
		# Fortsetzung in Nachbarkacheln anhängen (Teilketten überlappen um ±30 m)
		var grew := not (_tile == "414_5656" and _hinten)
		while grew:
			grew = false
			var last: Vector3 = pts[pts.size() - 1]
			for tk in main.world.tiles:
				if tk == _tile:
					continue
				for tn in (main.world.tiles[tk] as Tile).city.get("tunnels", []):
					var q: Array = tn["pts"]
					var bi := -1
					for i in q.size():
						if Vector2(float(q[i][0]) - last.x, float(q[i][1]) - last.z).length() < 1.5:
							bi = i
					if bi >= 0 and bi < q.size() - 3:
						for i in range(bi + 1, q.size()):
							pts.append(Vector3(float(q[i][0]), float(q[i][2]), float(q[i][1])))
						grew = true
						break
				if grew:
					break
		# Rampen davor und dahinter mitfahren: Sie sind oft gekrümmt, 25 m geradeaus zurück läge das Auto auf der Wiese über der Wand
		for tk in main.world.tiles:
			for tr: Dictionary in (main.world.tiles[tk] as Tile).city.get("troughs", []):
				var rp := []
				for q: Array in tr["pts"]:
					rp.append(Vector3(float(q[0]), float(q[2]), float(q[1])))
				if rp.size() < 4:
					continue
				var weit := (rp[mini(12, rp.size() - 1)] as Vector3) - (rp[0] as Vector3)
				if _nah(rp[0], pts[0]) and weit.dot(pts[0] - pts[3]) > 0.0 and _vorn == 0:
					rp = rp.slice(1, 16)
					rp.reverse()
					_vorn = rp.size()
					pts = rp + pts
				elif _nah(rp[0], pts[pts.size() - 1]) and weit.dot(pts[pts.size() - 1] - pts[pts.size() - 4]) > 0.0 and not _hinten:
					_hinten = true
					pts.append_array(rp.slice(1, 16))
		_fahre(player, String(tl[_idx].get("name", "")), bool(tl[_idx].get("p0", false)))
		return
	_t += delta
	var p := player.global_position
	if p.distance_to(_last) > 12.0 * maxf(delta, 0.02) * 10.0:
		_resets += 1                                  # Sprung = Rücksetzen durch das Hauptprogramm
	_last = p
	var v := player.linear_velocity.length()
	if _t > 1.5 and _v - v > _ruck:
		_ruck = _v - v
		_ruck_s = _s
	_v = v
	_y.append(p.y)
	if _y.size() > 9:
		_y.remove_at(0)
		var mitte := absf(_y[4] - (_y[0] + _y[8]) * 0.5) * 100.0
		if _t > 1.5 and mitte > 0.3 and _tile == "414_5656" and p.z > -1800.0 and p.z < -1690.0:
			print("  STOSS %.2f cm bei x %.1f z %.1f" % [mitte, p.x, p.z])
		if _t > 1.5 and mitte > _stufe:
			_stufe = mitte
			_stufe_s = _s
	# nächster Kettenpunkt und Zielpunkt 10 m voraus
	var best := 0
	var bd := INF
	for i in pts.size():
		var d := Vector2(pts[i].x - p.x, pts[i].z - p.z).length()
		if d < bd:
			bd = d
			best = i
	_s = best * 2.0
	var tgt: Vector3 = pts[mini(best + 5, pts.size() - 1)]
	var fwd := -player.global_transform.basis.z
	var to := (tgt - p)
	to.y = 0.0
	var ang := atan2(fwd.cross(to.normalized()).y, fwd.dot(to.normalized()))
	player.in_steer = clampf(-ang * 2.0, -1.0, 1.0)
	player.in_throttle = _gas if player.linear_velocity.length() < 16.0 else 0.0
	player.in_brake = 0.0
	if bd < 8.0 and best > 0 and best < pts.size() - 1:
		var dy: float = p.y - (pts[best] as Vector3).y
		_min_dy = minf(_min_dy, dy)
		_max_dy = maxf(_max_dy, dy)
	if int(_t * 60.0) % 180 == 0:
		print("  t=%4.1f s  s=%5.0f m  Abstand Achse %4.1f m  Höhe über Fahrbahn %+5.2f m  %4.0f km/h  im Tunnel %s" % [
			_t, _s, bd, p.y - pts[best].y, player.linear_velocity.length() * 3.6, str(Tunnels.inside(p))])
	if int(_t * 60.0) % 300 == 0 and main.get("traffic") != null:
		var n_in := 0
		var bad := 0
		for c in main.traffic.cars:
			if is_instance_valid(c) and Tunnels.inside((c as Node3D).global_position):
				n_in += 1
		_ai_max = maxi(_ai_max, n_in)
		print("  KI-Autos im Tunnel: %d" % n_in)
	if _shot != "" and not _shot_done and _t > 12.0:
		_shot_done = true
		main.get_viewport().get_texture().get_image().save_png(_shot)
	var done := best >= pts.size() - 2 and bd < 8.0
	_steht = _steht + delta if player.linear_velocity.length() < 0.5 and _t > 3.0 else 0.0
	if done or _t > 240.0 or _steht > 6.0:
		print("TUNNELTEST %s %s: %.0f m von %.0f m, Rücksetzen %d, Höhe über Fahrbahn %.2f … %.2f m, Ruck %.2f m/s bei %.0f m, Stufe %.1f cm bei %.0f m, KI im Tunnel max %d" % [
			"DURCHFAHREN" if done else "ABBRUCH", _liste[_nr], _s, (pts.size() - 1) * 2.0, _resets, _min_dy, _max_dy, _ruck, _ruck_s, _stufe, _stufe_s, _ai_max])
		_naechste()


## Wagen an den Anfang der Strecke stellen
func _fahre(player: PlayerCar, name: String, portal: bool) -> void:
	var a: Vector3 = pts[0]
	var b: Vector3 = pts[3]
	var dir := (b - a)
	dir.y = 0.0
	dir = dir.normalized()
	var start := a - dir * (1.0 if _vorn > 0 else 25.0)
	start.y = maxf(main.world.height_at(start.x, start.z), a.y) + 0.9     # Anfahrt kann eine Brücke sein (A17)
	if not portal and _vorn == 0:            # Teilkette beginnt an der Kachelgrenze mitten in der Röhre
		start = a + Vector3(0, 0.6, 0)
	player.global_transform = Transform3D(Basis(Vector3.UP, atan2(-dir.x, -dir.z)), start)
	player.linear_velocity = Vector3.ZERO
	player.override_input = true
	_started = true
	_last = start
	_v = 0.0
	print("TUNNELTEST Start %s #%s: %s (%d Stützpunkte, %.0f m)" % [_tile, _liste[_nr].get_slice(":", 1), name, pts.size(), (pts.size() - 1) * 2.0])


func _weg_oben() -> void:
	var roh: Array = (OBEN[_tile] as Array).duplicate()
	if _art == "oben1":
		roh.reverse()
	for i in roh.size() - 1:
		var a := Vector2(roh[i][0], roh[i][1])
		var b := Vector2(roh[i + 1][0], roh[i + 1][1])
		var n := maxi(roundi(a.distance_to(b) / 2.0), 1)
		var re := (b - a).normalized().rotated(PI * 0.5) * 3.0
		for k in n:
			var q := a.lerp(b, float(k) / n) + re
			pts.append(Vector3(q.x, main.world.height_at(q.x, q.y), q.y))
	_vorn = 1


## Kollision über den Röhren gegen die sichtbare Oberfläche, im 0,5-m-Raster: Lücken und Absätze, auf die Wagen oder Fußgänger träten
## Zwei Minuten lang zählen, wer auf den Ketten der Kachel unterwegs ist: Fahrzeuge mit Tempo und Stillstand, dazu Personen in der Röhre
func _verkehr(ketten: Array, delta: float) -> void:
	var vorher := _t
	_t += delta
	if int(_t / 5.0) != int(vorher / 5.0) and _t > 20.0:
		# mit Höhe: Über der Röhre steht auf der Straße oft eine Ampelschlange
		var alle := []
		var fl: TrafficFlow = main.traffic.flow
		for i in fl.hi:
			if fl.mode[i] == TrafficFlow.FLOW or fl.mode[i] == TrafficFlow.GUIDED:
				alle.append([fl.net.at(fl.lane[i], fl.s[i]), fl.v[i], fl.why[i], fl.pat[i]])
		var z := "TUNNELTEST Verkehr %s %3.0f s:" % [_tile, _t]
		var vorn := []                                 # Grund: 1 Vordermann, 2 Ampel, 3 Vorfahrt, 4 Rückstau, 5 Bahnende
		for nr in ketten.size():
			var tempo := []
			for a: Array in alle:
				var o: Vector3 = a[0]
				for q: Array in ketten[nr]["pts"]:
					if o.distance_squared_to(Vector3(q[0], q[2], q[1])) < 10.0:
						tempo.append(float(a[1]) * 3.6)
						if float(a[1]) < 1.0:
							vorn.append("(%.0f %.1f %.0f Grund %d %.0f s)" % [o.x, o.y, o.z, a[2], a[3]])
						break
			var steht := tempo.filter(func(v: float) -> bool: return v < 3.0).size()
			var su := 0.0
			for v: float in tempo:
				su += v
			z += "  #%d %d Kfz, %d stehen, Mittel %.0f km/h" % [nr, tempo.size(), steht, su / maxi(tempo.size(), 1)]
		var drin := []
		for p in main.peds.peds:
			if is_instance_valid(p.node) and Tunnels.inside((p.node as Node3D).global_position + Vector3(0, 0.5, 0)):
				drin.append((p.node as Node3D).global_position.snappedf(0.1))
		print("%s  Personen in Röhren %d von %d %s" % [z, drin.size(), main.peds.peds.size(), drin.slice(0, 4)])
		if not vorn.is_empty():
			print("TUNNELTEST   steht: ", vorn.slice(0, 10))
	if _t > 140.0:
		_naechste()


## Laufen Fußgänger in der Wand oder auf den Rampen (Tunnel Bramschstraße)? Zuerst alle Wege und Übergänge des Netzes, dann anderthalb Minuten die Leute
func _wege(delta: float) -> void:
	var g := Tunnels.Bramsch.Grube.new(_tile)
	var ps: Peds = main.peds
	if not ps._loading.is_empty():
		return
	ps.target_count = 4000                                     # in ruhigen Gegenden sind sonst nur zwei Leute unterwegs
	if _t == 0.0:
		var mitte := Vector2.ZERO
		for q in g.pg:
			mitte += q / g.pg.size()
		var nah := 0
		var strecken := []                                    # [was, Anfang, Ende]
		for c: Vector2i in ps.cells:
			for path: Dictionary in ps.cells[c]:
				var q: Array = path["pts"]
				var weit := INF
				for i in q.size() - 1:
					weit = minf(weit, Geometry2D.get_closest_point_to_segment(mitte, q[i], q[i + 1]).distance_to(mitte))
				if weit > 110.0 or path["dead"]:
					continue
				nah += 1
				ps._ensure(path)
				var was := "%s %s Seite %d%s, %.0f m, schlecht %d" % ["Platz" if path.has("plaza") else str(path["rid"]), path["r"].get("name", ""), path["side"], "", path["len"], path["bad"]]
				for i in q.size() - 1:
					strecken.append(["Weg " + was, q[i], q[i + 1]])
				for e in 2:
					var von: Vector2 = q[0] if e == 0 else q[-1]
					for n: Array in (path["nx"][e] if path["nx"][e] != null else []):
						ps._sample(n[0], n[1])
						strecken.append(["Übergang " + was, von, Vector2(ps._sp)])
		var funde := {}
		for st: Array in strecken:
			var n := maxi(ceili((st[1] as Vector2).distance_to(st[2]) / 0.5), 1)
			for i in n + 1:
				var q := (st[1] as Vector2).lerp(st[2], float(i) / n)
				var w := g.wand(q).x
				if w > -0.9:
					if not funde.has(st[0]):
						funde[st[0]] = [0, q, q, w]
					var f: Array = funde[st[0]]
					f[0] += 1
					f[2] = q
					f[3] = maxf(f[3], w)
		print("TUNNELTEST Wege %s: %d Wege in der Nähe, %d davon oder ihre Übergänge in Wand oder Grube" % [_tile, nah, funde.size()])
		for was: String in funde:
			var f: Array = funde[was]
			print("TUNNELTEST   %s: %.0f m, von %s bis %s, höchstens %.1f m vor der Wand" % [was, f[0] * 0.5, (f[1] as Vector2).snappedf(0.1), (f[2] as Vector2).snappedf(0.1), f[3]])
	var vorher := _t
	_t += delta
	if int(_t) != int(vorher):
		for p in ps.peds:
			if not is_instance_valid(p.node):
				continue
			var w := g.wand(p.pos).x
			if g.pg[0].distance_to(p.pos) < 200.0:
				_ai_max += 1
			if w > -0.5:
				_resets += 1
				if _resets <= 40:
					print("TUNNELTEST   %3.0f s Person %s Höhe %.1f, %.1f m vor der Wand, Weg %s %s, Zustand %d" % [_t, p.pos.snappedf(0.1), p.node.global_position.y, w, "Platz" if p.path.has("plaza") else str(p.path.get("rid", 0)), p.path.get("r", {}).get("name", ""), p.state])
	if _t > 90.0:
		print("TUNNELTEST Personen %s: %d Beobachtungen in der Nähe, %d davon in Wand oder Grube" % [_tile, _ai_max, _resets])
		_ai_max = 0
		_naechste()


## Lichtraum aller Ketten mit waagerechten Strahlen abfahren, dazu 8 m vor und hinter jedem Portal: Was steht in der Fahrbahn?
func _frei(ketten: Array) -> void:
	var raum := (main as Node3D).get_world_3d().direct_space_state
	for nr in ketten.size():
		var q := []
		for a: Array in ketten[nr]["pts"]:
			q.append(Vector3(a[0], a[2], a[1]))
		if ketten[nr].get("p0", false):
			var d: Vector3 = (q[0] as Vector3) - q[1]
			for k in 4:
				q.push_front((q[0] as Vector3) + d)
		if ketten[nr].get("p1", false):
			var d: Vector3 = (q[-1] as Vector3) - q[-2]
			for k in 4:
				q.append((q[-1] as Vector3) + d)
		var treffer := {}
		var einzeln := []
		var strahlen := 0
		for i in q.size() - 1:
			var a: Vector3 = q[i]
			var b: Vector3 = q[i + 1]
			var r := (b - a).normalized().cross(Vector3.UP)
			for lat: float in [-3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0]:
				for h: float in [0.12, 0.3, 0.7, 1.4, 2.6, 3.9]:
					var o := r * lat + Vector3(0, h, 0)
					for hin in 2:                                       # beide Richtungen, Netze treffen nur von vorn
						strahlen += 1
						var t := raum.intersect_ray(PhysicsRayQueryParameters3D.create(a + o if hin == 0 else b + o, b + o if hin == 0 else a + o, 1))
						if not t.is_empty() and not t["collider"] is VehicleBody3D and not t["collider"] is RigidBody3D:
							var wer := String((t["collider"] as Node).get_path()).replace("/root/", "")
							if not treffer.has(wer):
								treffer[wer] = [0, (t["position"] as Vector3).snappedf(0.01), {}, {}]
							treffer[wer][0] += 1
							if einzeln.size() < 60:
								einzeln.append("%s quer %.0f hoch %.2f Ort %s Normale %s" % [wer.get_slice("@", 2), lat, h, (t["position"] as Vector3).snappedf(0.01), (t["normal"] as Vector3).snappedf(0.1)])
							treffer[wer][2][h] = true
							treffer[wer][3][lat] = true
		print("TUNNELTEST Frei %s #%d %s: %d Strahlen, %d Körper im Lichtraum" % [_tile, nr, ketten[nr].get("name", ""), strahlen, treffer.size()])
		for wer: String in treffer:
			print("TUNNELTEST   %s: %d Treffer, zuerst %s, Höhen %s, quer %s" % [wer, treffer[wer][0], treffer[wer][1], treffer[wer][2].keys(), treffer[wer][3].keys()])
		for z: String in einzeln:
			print("TUNNELTEST     ", z)


func _boden(ketten: Array) -> void:
	var raum := (main as Node3D).get_world_3d().direct_space_state
	for nr in ketten.size():
		var q: Array = ketten[nr]["pts"]
		var zahl := 0
		var leer := 0
		var hoch := 0
		var tief := 0
		var groesst := 0.0
		var ort := Vector3.ZERO
		var quer := {}
		var laengs := {}
		var absatz := {}
		for i in range(6, q.size() - 6):
			var a := Vector2(q[i][0], q[i][1])
			var v := (Vector2(q[i + 1][0], q[i + 1][1]) - a)
			var r := v.normalized().rotated(PI * 0.5)
			for h in 4:
				for s in range(-13, 14):
					var o := a + v * (h * 0.25) + r * (s * 0.5)
					var y: float = main.world.height_at(o.x, o.y)
					if y - float(q[i][2]) < 4.3 or Tile.key_at(o.x, o.y) != _tile:
						continue
					zahl += 1
					var strahl := PhysicsRayQueryParameters3D.create(Vector3(o.x, y + 0.6, o.y), Vector3(o.x, y - 1.5, o.y), 1)
					var t := raum.intersect_ray(strahl)
					if t.is_empty():
						# Unter dem Beet liegt die Geländehöhe tiefer als dessen Platte: Der Strahl begann dann darunter
						t = raum.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(o.x, y + 3.0, o.y), Vector3(o.x, y - 1.5, o.y), 1))
					if t.is_empty():
						leer += 1
						quer[s * 0.5] = int(quer.get(s * 0.5, 0)) + 1
						laengs[i / 5 * 5] = int(laengs.get(i / 5 * 5, 0)) + 1
						ort = Vector3(o.x, y, o.y)
						continue
					var d: float = (t["position"] as Vector3).y - y
					if absf(d) > 0.08:
						absatz[s * 0.5] = int(absatz.get(s * 0.5, 0)) + 1
					if d > 0.08:
						hoch += 1
					elif d < -0.08:
						tief += 1
					if absf(d) > absf(groesst):
						groesst = d
						if leer == 0:
							ort = Vector3(o.x, y, o.y)
		print("TUNNELTEST Boden %s #%d %s: %d Punkte, ohne Kollision %d, mehr als 8 cm zu hoch %d, zu tief %d, größte Abweichung %.2f m, Ort %.1f %.1f" % [
			_tile, nr, ketten[nr].get("name", ""), zahl, leer, hoch, tief, groesst, ort.x, ort.z])
		print("  Absätze quer (m: Zahl) ", absatz)
		if leer > 0:
			print("  Lücken quer (m: Zahl) %s, längs (Stützpunkt: Zahl) %s" % [quer, laengs])


# ---------------------------------------------------------------------------------------------------------------- Lücken und Begehung

## Trägt der Boden überall? Strahlen von oben im 0,25-m-Raster um die Grube und über den Röhren, dazu von der Decke auf die Fahrbahn.
## Jede Lücke erscheint mit Ort und Abstand zur Wandkante (in der Grube positiv)
func _luecken(ketten: Array) -> void:
	var g := Tunnels.Bramsch.Grube.new(_tile)
	var box := Rect2(g.pg[0], Vector2.ZERO)
	for q in g.pg:
		box = box.expand(q)
	box = box.grow(14.0)
	var funde := []
	var zahl := 0
	for iz in int(box.size.y * 4.0) + 1:
		for ix in int(box.size.x * 4.0) + 1:
			var q := (box.position + Vector2(ix, iz) * 0.25).snappedf(0.25) + Vector2(0.01, 0.013)
			if Tile.key_at(q.x, q.y) != _tile:
				continue
			zahl += 1
			var w := _wand(g, q)
			_lot(funde, q, _soll(g, q, w), w, "oben")
	_liste_luecken("Grube", zahl, funde)
	for nr in ketten.size():
		if not String(ketten[nr].get("name", "")).begins_with("Tunnel Bramsch"):
			continue
		var p: Array = ketten[nr]["pts"]
		funde = []
		zahl = 0
		for i in p.size() - 1:
			var a := Vector2(p[i][0], p[i][1])
			var v := Vector2(p[i + 1][0], p[i + 1][1]) - a
			var r := v.normalized().rotated(PI * 0.5)
			var n := maxi(ceili(v.length() / 0.25), 1)
			for h in n:
				var y := lerpf(p[i][2], p[i + 1][2], float(h) / n)
				for s in range(-32, 33):
					var q := a + v * (float(h) / n) + r * (s * 0.25)
					if Tile.key_at(q.x, q.y) != _tile:
						continue
					var w := _wand(g, q)
					var oben: float = main.world.height_at(q.x, q.y)
					if oben - y > 4.3 and w.x < -13.0:
						zahl += 1
						_lot(funde, q, oben, w, "oben")
					if absf(s) <= 15 and w.x < 0.0:                      # Fahrbahn und Kappen unter der Decke
						zahl += 1
						var t := _strahl(Vector3(q.x, y + 1.5, q.y), 40.0)
						if t.is_empty() or (t["position"] as Vector3).y < y - 0.35:
							funde.append(["unten", q, w, y, INF if t.is_empty() else (t["position"] as Vector3).y])
		_liste_luecken("Röhre #%d" % nr, zahl, funde)


## Abstand zur Wand. Vor den auslaufenden Enden ist die Grube offen, dort entscheidet die Seite der Wand statt des Umrisses
static func _wand(g: Tunnels.Bramsch.Grube, q: Vector2) -> Vector2:
	var w := g.wand(q)
	if w.x < 0.0 and (w.y < 14.0 or w.y > g.laenge() - 14.0) and (q - g.punkt(w.y)).dot(g.normale(w.y)) < 0.0:
		w.x = -w.x
	return w


func _strahl(von: Vector3, tief: float) -> Dictionary:
	return (main as Node3D).get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(von, von - Vector3(0, tief, 0), 1))


## Sichtbare Höhe. Dicht vor der Wand mittelt das Raster mit dem Boden dahinter, dort gilt die Fahrbahn 1,7 m weiter innen
func _soll(g: Tunnels.Bramsch.Grube, q: Vector2, w: Vector2) -> float:
	if w.x >= 0.0 and w.x < 1.7:
		q -= g.normale(w.y) * (1.7 - w.x)
	return main.world.height_at(q.x, q.y)


func _lot(funde: Array, q: Vector2, soll: float, w: Vector2, was: String) -> void:
	var t := _strahl(Vector3(q.x, maxf(soll, 12.0) + 9.0, q.y), 60.0)
	# hinter der Wand und auf der Krone muss etwas tragen, in der Grube die Fahrbahn
	if t.is_empty() or (t["position"] as Vector3).y < soll - 0.35:
		funde.append([was, q, w, soll, INF if t.is_empty() else (t["position"] as Vector3).y])


func _liste_luecken(was: String, zahl: int, funde: Array) -> void:
	var leer := 0
	var nach_w := {}
	for f: Array in funde:
		leer += 1 if f[4] == INF else 0
		var s := snappedf((f[2] as Vector2).x, 0.5)
		nach_w[s] = int(nach_w.get(s, 0)) + 1
	print("TUNNELTEST Lücken %s %s: %d Punkte, %d ohne Boden (davon %d ohne jeden Treffer), Abstand zur Wand (m: Zahl) %s" % [_tile, was, zahl, funde.size(), leer, nach_w])
	# benachbarte Funde zusammenfassen, sonst läuft die Liste voll
	var gruppen := []
	for f: Array in funde:
		var neu := true
		for gr: Array in gruppen:
			if (gr[0][1] as Vector2).distance_to(f[1]) < 2.0 and gr[0][0] == f[0]:
				gr.append(f)
				neu = false
				break
		if neu:
			gruppen.append([f])
	for gr: Array in gruppen.slice(0, 60):
		var f: Array = gr[0]
		print("TUNNELTEST   %s %s, %.2f m zur Wand bei Strecke %.1f, Soll %.2f, Treffer %s, %d Punkte" % [f[0], (f[1] as Vector2).snappedf(0.01), (f[2] as Vector2).x, (f[2] as Vector2).y, f[3], "keiner" if f[4] == INF else "%.2f" % f[4], gr.size()])


## Die Spielfigur mit ihrer echten Bewegung, aber ohne zu warten: 30 Schritte je Physikbild. Sie läuft hinter der Brüstung um die Grube,
## springt alle Meter gegen die Wand, läuft unten an ihr entlang und quer über den bepflanzten Block. true = fertig
var _figur: Walker
var _plan: Array = []                # [Art, Start, Ziel, Springen]
var _pn := -1
var _pt := 0.0
var _steht_z := 0.0
var _mängel := {}
var _gezählt := {}


func _begehung() -> bool:
	var g := Tunnels.Bramsch.Grube.new(_tile)
	if _plan.is_empty():
		_figur = main.walker
		_mängel = {}
		_gezählt = {}
		_pn = -1
		var n := g.aus.size()
		var kette := func(w: float) -> PackedVector2Array:
			var l := PackedVector2Array()
			for i in g.pg.size():
				l.append(g.pg[i] + (g.aus[maxi(i - 1, 0)] + g.aus[mini(i, n - 1)]).normalized() * w)
			return l
		for w: float in [0.95, 1.8]:                                   # oben entlang, hin und zurück
			var l: PackedVector2Array = kette.call(w)
			for i in l.size() - 1:
				_plan.append(["oben entlang", l[i], l[i + 1], false])
			for i in range(l.size() - 1, 0, -1):
				_plan.append(["oben zurück", l[i], l[i - 1], false])
		var s := 0.5
		while s < g.laenge():
			var q := g.punkt(s)
			var no := g.normale(s)
			_plan.append(["gegen die Brüstung", q + no * 1.3, q - no * 3.0, false])
			_plan.append(["Sprung gegen die Brüstung", q + no * 2.2, q - no * 3.0, true])
			_plan.append(["unten gegen die Wand", q - no * 1.6, q + no * 3.0, true])
			s += 1.0
		for w: float in [-0.45, -0.75, -1.2]:                          # unten an der Wand entlang
			var l: PackedVector2Array = kette.call(w)
			for i in l.size() - 1:
				_plan.append(["unten entlang", l[i], l[i + 1], false])
		if _tile == "408_5654":
			var b := PackedVector2Array(Tunnels.Bramsch.BLOCK)
			for k in 9:
				_plan.append(["über den Block", Vector2(-2818.0, 262.0 + k * 1.7), Vector2(-2833.5, 264.5 + k * 1.5), false])
				_plan.append(["über den Block springend", Vector2(-2820.0, 262.0 + k * 1.7), Vector2(-2840.0, 264.5 + k * 1.5), true])
			if b.is_empty():
				return true
		# Startpunkte, die schon in einer anderen Wand oder einem Baum liegen, sagen nichts
		_plan = _plan.filter(func(pl: Array) -> bool:
			if _tile == "408_5656" and String(pl[0]).begins_with("unten"):      # die Trennwand zwischen den Fahrbahnen darf aufhalten
				var m := Tunnels.Bramsch.MITTE
				for i in m.size() - 1:
					var c := Geometry2D.get_closest_points_between_segments(pl[1], pl[2], m[i], m[i + 1])
					if c[0].distance_to(c[1]) < 1.1:
						return false
			var wa := absf(_wand(g, pl[1]).x)
			return wa > 0.72 or String(pl[0]).contains("entlang"))
	for schritt in 40:
		if _pn < 0 or _fertig(g):
			_pn += 1
			if _pn >= _plan.size():
				_figur.stop()
				print("TUNNELTEST Begehung %s: %s" % [_tile, _gezählt])
				for m: String in _mängel:
					print("TUNNELTEST   Mangel %s: %d mal, %s" % [m, (_mängel[m] as Array).size(), (_mängel[m] as Array).slice(0, 14)])
				if _mängel.is_empty():
					print("TUNNELTEST   keine Mängel")
				_plan = []
				return true
			var a: Vector2 = _plan[_pn][1]
			var unten := String(_plan[_pn][0]).begins_with("unten")
			var y: float = main.world.height_at(a.x, a.y)
			var t := _strahl(Vector3(a.x, y + 1.6, a.y), 30.0)
			if not t.is_empty() and unten:
				y = (t["position"] as Vector3).y
			_figur.start(Vector3(a.x, y + 0.05, a.y), 0.0)
			_figur.set_physics_process(false)
			_figur.override_input = true
			_figur.test_run = true
			_pt = 0.0
			_steht_z = 0.0
		var z: Vector2 = _plan[_pn][2]
		_figur.test_dir = (z - Vector2(_figur.global_position.x, _figur.global_position.z)).normalized()
		if _plan[_pn][3] and _figur.is_on_floor() and _pt > 0.1:
			_figur.velocity.y = Walker.V_JUMP
		_figur._physics_process(get_physics_process_delta_time())
		_pt += get_physics_process_delta_time()
		if _figur.speed < 0.3:
			_steht_z += get_physics_process_delta_time()
	return false


func _fertig(g: Tunnels.Bramsch.Grube) -> bool:
	var art: String = _plan[_pn][0]
	var q := Vector2(_figur.global_position.x, _figur.global_position.z)
	var z: Vector2 = _plan[_pn][2]
	var weg := (_plan[_pn][1] as Vector2).distance_to(z)
	var lauf := art.contains("entlang") or art.contains("zurück") or art == "über den Block"
	var da := q.distance_to(z) < 0.4
	if not da and _pt < (weg / Walker.V_RUN + 2.0 if lauf else 2.2):
		return false
	_gezählt[art] = int(_gezählt.get(art, 0)) + 1
	var wo := _wand(g, q)
	var w := wo
	var y := _figur.global_position.y
	var soll := _soll(g, q, wo)
	if wo.y < 7.0 or wo.y > g.laenge() - 7.0:
		art += " (Wandende)"                                       # dort läuft die Brüstung auf 0,7 m aus, man darf hinauf
	var ort := "%s w %.2f y %.2f Soll %.2f" % [q.snappedf(0.1), w.x, y, soll]
	for i in _figur.get_slide_collision_count():
		var c := _figur.get_slide_collision(i)
		if c.get_normal().y < 0.7 and c.get_collider() != null:
			ort += " | %s bei %s Normale %s" % [String((c.get_collider() as Node).get_path()).get_slice("/World/", 1).right(46), c.get_position().snappedf(0.01), c.get_normal().snappedf(0.01)]
			break
	var melde := func(was: String) -> void:
		if not _mängel.has(art + ": " + was):
			_mängel[art + ": " + was] = []
		(_mängel[art + ": " + was] as Array).append(ort)
	var unten := art.begins_with("unten")
	var tor := (q - g.pg[0]).dot(g.tor)
	if unten:
		if y < soll - 1.5 and w.x > 0.0:
			melde.call("unter die Fahrbahn gefallen")
		elif w.x < 0.1 and w.x > -0.5 and _klemmt():
			melde.call("steckt in der Wand")
		elif lauf and not da and w.x > 0.0:
			melde.call("hängt")
	elif w.x > -0.1 and tor < -0.5:
		melde.call("in die Grube gefallen")
	elif w.x > -0.5 and tor < -0.5 and y < soll + 0.6 and _klemmt():
		melde.call("steckt in der Wand")
	elif y < soll - 1.0:
		melde.call("durchgefallen")
	elif y > soll + 0.9 and tor < -0.5:
		melde.call("steht auf der Krone")
	elif lauf and not da:
		melde.call("hängt")
	return true


## Kommt die Figur aus eigener Kraft wieder weg? Eine Sekunde in acht Richtungen
func _klemmt() -> bool:
	var a := _figur.global_position
	for k in 8:
		_figur.start(a, 0.0)
		_figur.set_physics_process(false)
		_figur.test_dir = Vector2.from_angle(TAU * k / 8.0)
		for i in 60:
			_figur._physics_process(get_physics_process_delta_time())
		if Vector2(_figur.global_position.x - a.x, _figur.global_position.z - a.z).length() > 1.2:
			return false
	return true
