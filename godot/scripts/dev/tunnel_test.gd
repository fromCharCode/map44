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
							treffer[wer][2][h] = true
							treffer[wer][3][lat] = true
		print("TUNNELTEST Frei %s #%d %s: %d Strahlen, %d Körper im Lichtraum" % [_tile, nr, ketten[nr].get("name", ""), strahlen, treffer.size()])
		for wer: String in treffer:
			print("TUNNELTEST   %s: %d Treffer, zuerst %s, Höhen %s, quer %s" % [wer, treffer[wer][0], treffer[wer][1], treffer[wer][2].keys(), treffer[wer][3].keys()])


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
