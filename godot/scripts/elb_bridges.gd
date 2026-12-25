class_name ElbBridges
extends Node3D
## Nachgebaute Brücken von Waldschlößchen bis Niederwartha (tools/blender/bruecken/, Maße in docs/bruecken.md).
## Das Modell ersetzt das sichtbare LoD2-Deck samt Pfeilern und Geländern aus der Kartendatei. Fahrbahnhöhe,
## Straßengraph und Markierungen bleiben, wie sie sind: die Fahrbahn des Modells liegt genau auf dem alten Deck.
## Aufruf: eine Zeile in tile.gd gleich nach dem Lesen der Kacheldaten, noch bevor Roads die Brücken baut.

const DIR := "res://assets/models/bruecken/"
const City := preload("res://scripts/elb_bridges_city.gd")       # weitere Brücken: eigene Liste und eigene Stoffe
const Ends := preload("res://scripts/elb_bridge_ends.gd")       # Boden vor den Deckenden, Aufruf in Terrain._level_steps
## tile: Kachel; lod2: Kennungen in bridge_meshes; half/from/to: Grundriss im Brückensystem (t quer, s längs), bei
## gekrümmten Brücken stattdessen zones: Rechtecke [s von, s bis, t von, t bis]; darin
## entfallen Geländer und Stahlteile der Kartendatei, solange sie höher als low liegen (und tiefer als high, falls eine zweite Brücke darüber führt); fences: Rechtecke, in denen Zäune aus OSM
## enden, weil das Modell sie selbst enthält; field: Länge eines Geländerfelds; keep_top: Fahrbahn, Borde und Gehwege der
## Kartendatei bleiben stehen, nur Stirnflächen und Untersicht werden ersetzt; steps: Rechtecke, in denen Treppen aus OSM entfallen;
## lamp_y: Kartenlaternen [s, t, Fußhöhe], die sonst neben der Gehweghöhe stehen; lamp_off: Kartenlaternen [s, t], die entfallen;
## mauern: Rechtecke, an deren Rand Mauern und Schutzwände der Karte enden, weil das Modell sie dort selbst enthält
const LIST: Array[Dictionary] = [
	{"tile": "414_5656", "file": "waldschloesschen", "name": "Waldschlößchenbrücke", "lod2": ["DESNATPU10001f1h"],
		"half": 15.5, "from": -355.0, "to": 313.0, "low": 2.3, "field": 2.5, "steel": "#bab6aa", "steel2": "#c0bdb5", "rail": "#a3a8ab", "glow": 0.55, "bounce": 0.22, "water_y": -7.65,
		# Flügelmauern am Südende: Ihre Krone stand 80 cm hoch quer über beiden Gehwegen
		"mauern": [[-353.5, -345.0, -12.4, 12.4]],
		# Uferterrassen: Wiese stand in Flecken durch das Pflaster
		"caps": [[[-86.2, -16.0], [-63.6, -17.6], [-63.6, 17.6], [-86.2, 16.0], -5.1], [[-63.8, -17.2], [-61.2, -17.2], [-61.2, 17.2], [-63.8, 17.2], -5.9],
			[[63.6, -17.6], [86.2, -16.0], [86.2, 16.0], [63.6, 17.6], -5.1], [[61.2, -17.2], [63.8, -17.2], [63.8, 17.2], [61.2, 17.2], -5.9]]},
	{"tile": "408_5656", "file": "fluegelweg", "name": "Flügelwegbrücke", "lod2": ["DESNATPU10000hyN"],
		"half": 17.5, "from": -146.0, "to": 180.0, "low": 2.6, "field": 2.1, "steel": "#24324a", "steel2": "#33445c", "rail": "#3b4349", "lamp_y": [[-132.4, 10.2, 4.72]], "bars": "senkrecht", "rod": [0.1235, 0.014, 0.014, 0.016, 0.07]},
	# Die Stahlkästen des alten Decks liegen in der Kartendatei 20 m neben der Brücke, daher der zweite Streifen
	{"tile": "406_5658", "file": "autobahn_a4", "name": "Autobahnbrücke A 4", "lod2": ["DESNATPU10000zuB"],
		"zones": [[-304.0, 256.0, -23.0, 23.0], [-290.0, 240.0, 23.0, 40.0]], "low": 4.0, "field": 2.222,
		# Laterne der Meißner Landstraße: stand auf dem Standstreifen, darunter ragte ihr Kopf in den Hauptträger
		"lamp_off": [[195.0, -15.0]],
		# Schutzwände: Die Karte führt sie als 3 m hohe Mauern auf dem Hang darunter, am Westende ragten sie durch das Deck
		"mauern": [[200.0, 238.0, -21.7, -17.0], [225.0, 250.0, 17.0, 21.7]],
		"steel": "#a9c6b2", "steel2": "#b8c9bd", "rail": "#6c7072"},
	{"tile": "402_5660", "file": "niederwartha_strasse", "name": "Niederwarthaer Brücke", "lod2": ["DESNATPU10002GYn"],
		"zones": [[-62.0, 352.0, -9.5, 9.5], [-140.0, -62.0, -24.0, 6.0], [-226.0, -140.0, -48.0, -8.0]],
		"low": -1.5, "field": 2.0, "steel": "#a4a6a3", "steel2": "#d3d6d5", "rail": "#8f979b", "bars": "senkrecht"},
	{"tile": "402_5660", "file": "niederwartha_bahn", "name": "Eisenbahnbrücke Niederwartha", "lod2": ["DESNATPU10004DCD"],
		"half": 13.0, "from": -210.0, "to": 162.0, "tracks": [-207.0, 159.0, 6.0], "low": -0.8, "field": 2.0, "steel": "#3d3330", "steel2": "#5b5856", "rail": "#5f6a62", "bars": "senkrecht", "rusty": 0.8},
	{"tile": "408_5656", "file": "hafenbruecke", "name": "Hafenbrücke", "lod2": ["DESNATPU10001AgH", "DESNATPU10004Cdx"],
		"half": 15.0, "from": -68.0, "to": 64.0, "low": -2.0, "field": 2.4, "steel": "#9dbcc8", "steel2": "#365682", "rail": "#33312f", "bars": "senkrecht"},
	{"tile": "410_5658", "file": "molenbruecke", "name": "Molenbrücke Pieschen", "lod2": ["DESNATP1gB0001Qv"],
		"zones": [[-40.0, 66.0, -6.5, 6.5], [60.0, 132.0, -26.0, 8.0]], "fences": [[-44.0, -26.5, 1.2, 12.0], [-27.0, 0.0, -12.0, -0.8]], "fence_to": [[7.3, -19.3, 7.13, -22.2]],
		"low": -3.6, "field": 1.87, "steel": "#3a3e41", "steel2": "#d6d4cc", "rail": "#36393b", "bars": "netz"},
	{"tile": "410_5654", "file": "budapester", "name": "Brücke Budapester Straße", "keep_top": true,
		"lod2": ["DESNATPU10001iUZ", "DESNATPU10001idN", "DESNATPU10001uns", "DESNATPU10001pO5", "fill:205947956"],
		"zones": [[-171.0, 168.0, -25.5, 22.0], [-58.0, -8.0, -112.0, -19.0], [-9.0, 40.0, 19.0, 112.0]],
		"steps": [[-60.0, -35.0, -26.0, -21.0], [-42.0, -18.0, 21.0, 25.0]],
		"low": 8.0, "field": 2.0, "steel": "#4a4d4f", "steel2": "#8c9193", "rail": "#33393d", "bars": "senkrecht", "rod": [0.125, 0.014, 0.028, 0.056, 0.056], "panel": Vector3(0.12, 1.03, 1.0)},
	{"tile": "408_5654", "file": "bismarckbruecke", "name": "Bismarckbrücke", "keep_top": true, "lod2": ["DESNATPU10001lbT", "DESNATPU100025K2"],
		"zones": [[-24.0, 30.0, -25.0, 11.5]], "tracks": [-20.9, 21.6, 7.0], "low": 9.0, "high": 12.0,
		# Datenreste auf der Fahrbahn: ein 30 cm schmaler Gehwegkeil zwischen zwei Straßenflächen und quer stehende Bordstücke
		"eben": [[-21.4, -11.5, -4.6, -0.3], [19.3, 20.0, -2.5, -1.0]],
		# Ufermauern unter den Brücken gehören jetzt zum Modell
		"fences": [[-18.0, -14.8, -22.0, 5.0], [18.0, 20.5, 0.0, 7.0]],
		# Das Höhenraster füllt die äußeren Bögen: bis zur Sohle senken, Ränder liegen hinter Widerlagern und an den Ufermauern
		"caps": [[[-18.3, -6.5], [19.9, -6.5], [19.9, 7.4], [-18.3, 7.4], 4.4],
			[[-16.0, 7.0], [18.7, 7.0], [18.7, 13.0], [-15.2, 13.0], 4.45],
			[[-16.0, -10.6], [18.4, -10.6], [18.4, -6.2], [-16.0, -6.2], 4.35],
			[[-16.6, -13.5], [19.6, -13.5], [19.6, -10.4], [-16.6, -10.4], 4.35],
			[[-16.6, -22.3], [19.6, -22.3], [19.6, -13.5], [-16.6, -13.5], 3.4],
			[[-14.6, -22.3], [0.0, -22.3], [0.0, -36.6], [-8.8, -36.6], [-14.0, -24.0], 3.4],
			# Seitenbögen: 20 cm unter dem Spiegel von 4,4. Die Nähte liegen unter den Pfeilern, der mittlere Bogen bleibt.
			[[-18.3, -13.5], [-6.27, -13.5], [-6.27, 7.0], [-18.3, 7.0], 4.2],
			[[8.02, -13.5], [19.9, -13.5], [19.9, 7.0], [8.02, 7.0], 4.2],
			[[-14.0, 7.0], [-3.6, 7.0], [-3.6, 12.2], [-7.5, 12.9], [-11.0, 12.1], [-13.2, 10.6], 4.2],
			[[4.3, 7.0], [16.0, 7.0], [15.6, 10.8], [13.0, 12.4], [8.5, 12.9], [4.3, 12.0], 4.2],
			# Übergang flussauf in zwei flachen Stufen mit schrägem Rand
			[[-14.8, 7.0], [-3.4, 7.0], [-3.4, 14.0], [-7.0, 14.8], [-11.5, 14.0], [-14.0, 12.0], 4.29],
			[[4.3, 7.0], [16.8, 7.0], [16.4, 11.8], [13.5, 14.0], [8.0, 14.7], [4.3, 13.8], 4.29],
			[[-14.8, 11.0], [-3.4, 11.0], [-3.2, 16.0], [-8.0, 16.8], [-12.0, 16.0], [-14.4, 13.5], 4.37],
			[[4.3, 11.0], [16.8, 11.0], [16.6, 13.4], [14.0, 15.8], [9.0, 16.7], [4.3, 15.8], 4.37]],
		"field": 1.1, "steel": "#33383c", "steel2": "#33383c", "rail": "#24282b", "bars": "netz", "rod": [0.1375, 0.030, 0.015, 0.072, 0.072], "panel": Vector3(0.18, 1.2, 1.0)},
]
const RAIL_NEAR := 48.0         # bis hier echte Stäbe, danach die gemittelte Fläche (Stab dann rund ein Drittel Bildpunkt)
const MID := 60.0                # ab hier Mittelteile (Endung _mittel) ohne Schrauben, Klemmen und Blechkanten, alle unter einem Bildpunkt
const FAR := 150.0               # ab hier die Fernfassung (FERN_-Netze, rund ein Fünftel der Dreiecke), Abstand zur Abschnittsmitte
const CHUNK := 12               # Geländerfelder je MultiMesh, kurz genug für den Wechsel zur Fernstufe

## Schalter für Teile ohne Messung und Bild (Gleisteilung an den Deckkanten, eingeebnete Datenreste, Belag der LoD2-Decks). Aus, solange die
## Umgebungsvariable MAP44_PROBE fehlt
static var probe := OS.has_environment("MAP44_PROBE")
const WALK_UP := 0.15                   # Gehwege der LoD2-Decks über der Fahrbahn (tools/bridge_decks.py)
static var _belag := {}                # Beläge mit den Bodentexturen des Geländes: [Schicht, Laufrichtung] -> ShaderMaterial
static var _decks := {}                # Raster zu 8 m -> Dreiecke der befahrbaren Flächen, bleibt über die Lebensdauer der Kacheln
static var _deck_done := {}            # Brücken, die schon darin stehen
static var _lock := Mutex.new()

var _tile: Tile
var _heads: Array[Vector3] = []       # Leuchtenköpfe für street_lights.gd
var _head_kinds := PackedByteArray()


static func attach(tile: Tile) -> void:
	City.prepare(tile)          # Stadtbrücken (bruecken): Laternen und Straßenhöhen der Kartendatei berichtigen
	for e: Dictionary in LIST + City.LIST:
		if e.has("caps"):
			_caps(tile, e)
		if String(e["tile"]) != tile.key or not ResourceLoader.exists(DIR + String(e["file"]) + ".glb"):
			continue
		var meta = JSON.parse_string(FileAccess.get_file_as_string(DIR + String(e["file"]) + ".json"))
		if not meta is Dictionary:
			continue
		var b := ElbBridges.new()
		b.name = String(e["file"]).capitalize().replace(" ", "")
		b._tile = tile
		tile._mods.append(b)
		b._strip(tile.city, e, meta)
		b._build(e, meta)


static func _caps(tile: Tile, e: Dictionary) -> void:
	## Senkungsflächen (s, t, zuletzt die Höhe) für Terrain._level_steps, in jeder Kachel, die sie berühren
	var path := DIR + String(e["file"])
	if not ResourceLoader.exists(path + ".glb"):
		return
	var meta = JSON.parse_string(FileAccess.get_file_as_string(path + ".json"))
	if not meta is Dictionary:
		return
	var fr := _frame(meta)
	var area := Rect2(Tile.center_of(tile.e_km, tile.n_km) - Vector2(1001, 1001), Vector2(2002, 2002))
	for c: Array in e["caps"]:
		var o: Array = []
		var bb := Rect2()
		for i in c.size() - 1:
			var q := fr * Vector3(float(c[i][1]), 0.0, -float(c[i][0]))
			o.append([q.x, q.z])
			bb = Rect2(q.x, q.z, 0.0, 0.0) if i == 0 else bb.expand(Vector2(q.x, q.z))
		if not bb.intersects(area):
			continue
		o.append(float(c[c.size() - 1]))
		if not tile.city.has("height_caps"):
			tile.city["height_caps"] = []
		(tile.city["height_caps"] as Array).append(o)


static func _road_material(stone := -1, size := 3.4, yaw := 0.0) -> ShaderMaterial:
	## Asphalt (stone < 0) oder eine Pflasterschicht aus terrain.gd; die Texturen setzt _ready
	var key := [stone, snappedf(yaw, 0.01)]
	_lock.lock()
	if not _belag.has(key):
		var n := ShaderMaterial.new()
		n.shader = load("res://shaders/eb_belag.gdshader")
		n.set_shader_parameter("stone", stone)
		n.set_shader_parameter("stone_m", size)
		n.set_shader_parameter("stone_dir", Vector2(cos(yaw), -sin(yaw)))
		_belag[key] = n
	var m: ShaderMaterial = _belag[key]
	_lock.unlock()
	return m


static func deck_mats(bm: Dictionary) -> Dictionary:
	## Beläge für die LoD2-Decks der Budapester Straße und der Bismarckbrücke, wie die Straße davor. Aufruf in Roads._lod2_bridge
	if not probe or not bm.has("eb_yaw"):
		return {}
	var road := _road_material()
	if String(bm.get("id", "")).begins_with("fill:"):
		return {"top": road, "top_conc": road}
	return {"top": road, "top_walk": _road_material(10, 2.0, float(bm["eb_yaw"]))}


static func _remember_deck(id: String, f: PackedVector3Array) -> void:
	## Waagerechte Flächen der Kollision in Raster zu 8 m ablegen, für deck_y. Kacheln werden nebenläufig gebaut: Felder werden
	## ersetzt statt ergänzt, ein Leser behält damit seinen Stand
	_lock.lock()
	var neu := not _deck_done.has(id)
	_deck_done[id] = true
	_lock.unlock()
	if not neu:
		return
	var teil := {}
	for i in f.size() / 3:
		var a := f[i * 3]
		var b := f[i * 3 + 1]
		var c := f[i * 3 + 2]
		var n := (b - a).cross(c - a)
		if absf(n.y) < 0.9 * n.length():
			continue
		var r := Rect2(a.x, a.z, 0.0, 0.0).expand(Vector2(b.x, b.z)).expand(Vector2(c.x, c.z))
		for x in range(floori(r.position.x / 8.0), floori(r.end.x / 8.0) + 1):
			for z in range(floori(r.position.y / 8.0), floori(r.end.y / 8.0) + 1):
				var k := Vector2i(x, z)
				if not teil.has(k):
					teil[k] = PackedVector3Array()
				teil[k].append(a)
				teil[k].append(b)
				teil[k].append(c)
	_lock.lock()
	for k: Vector2i in teil:
		var alt: PackedVector3Array = _decks.get(k, PackedVector3Array())
		var ganz: PackedVector3Array = alt + teil[k]
		_decks[k] = ganz
	_lock.unlock()


static func deck_y(p: Vector2, y: float) -> float:
	## Oberfläche einer Elbbrücke an der Stelle p, die der Höhe y am nächsten liegt (höchstens 0,6 m entfernt), sonst -INF.
	## Für alles, was auf dem Deck aufliegt: Markierungen, Rollspuren (roads.gd)
	var best := -INF
	_lock.lock()
	var f = _decks.get(Vector2i(floori(p.x / 8.0), floori(p.y / 8.0)))
	_lock.unlock()
	if f == null:
		return best
	var t: PackedVector3Array = f
	for i in range(0, t.size(), 3):
		var a := t[i]
		var b := t[i + 1]
		var c := t[i + 2]
		var det := (b.x - a.x) * (c.z - a.z) - (c.x - a.x) * (b.z - a.z)
		if absf(det) < 1e-9:
			continue
		var u := ((p.x - a.x) * (c.z - a.z) - (c.x - a.x) * (p.y - a.z)) / det
		var v := ((b.x - a.x) * (p.y - a.z) - (p.x - a.x) * (b.z - a.z)) / det
		if u < -1e-4 or v < -1e-4 or u + v > 1.0001:
			continue
		var h := a.y + (b.y - a.y) * u + (c.y - a.y) * v
		if absf(h - y) < 0.6 and absf(h - y) < absf(best - y):
			best = h
	return best


func _belag_fuellen() -> void:
	## Läuft im Hauptfaden: nie auf die Sperre warten, ein Kachelfaden hält sie beim Laden und braucht dafür den Hauptfaden
	if Terrain._arrays_cache.has("a") and _tile != null and _tile.terrain != null:
		var arrays: Dictionary = Terrain._arrays_cache["a"]
		if not _lock.try_lock():
			if is_inside_tree():
				get_tree().process_frame.connect(_belag_fuellen, CONNECT_ONE_SHOT)
			return
		for m: ShaderMaterial in _belag.values():
			if m.get_shader_parameter("albedo_arr") != null:
				continue
			m.set_shader_parameter("albedo_arr", arrays["albedo"])
			m.set_shader_parameter("normal_arr", arrays["normal"])
			m.set_shader_parameter("rh_arr", arrays["rh"])
			m.set_shader_parameter("noise_tex", _tile.terrain.material.get_shader_parameter("noise_tex"))
			m.set_shader_parameter("detail", Terrain._detail)
		_lock.unlock()


func _ready() -> void:
	_belag_fuellen()
	# Die Straßenbeleuchtung liest die Köpfe aus Dressing, das erst nach den Brücken gebaut wird
	if _tile != null and _tile.dressing != null and not _heads.is_empty():
		_tile.dressing.lamp_heads.append_array(_heads)
		_tile.dressing.lamp_kinds.append_array(_head_kinds)
	if not _heads.is_empty():
		# Lichtpunkte für die Ferne, wo die Maste schon ausgeblendet sind. Dressing hat seine eigenen zu diesem Zeitpunkt schon gebaut
		var cols := PackedColorArray()
		for kind: int in _head_kinds:
			cols.append(Dressing.LAMP_COLOR[kind])
		add_child(FarLights.build(PackedVector3Array(_heads), cols))
	_tile = null


static func _split_rails(rails: Array, inv: Transform3D, s0: float, s1: float, half: float) -> Array:
	## In der Karte endet das Brückengleis einige Meter vor dem Deckende. Der Rest folgte dem Boden unter dem Deck und bekam
	## Schwellen. Hier werden solche Gleise an den Deckkanten geteilt, das Stück auf dem Deck gilt als Brückengleis
	var out: Array = []
	for rl: Dictionary in rails:
		var pts: Array = rl["pts"]
		if bool(rl["bridge"]) or pts.size() < 2:
			out.append(rl)
			continue
		var parts: Array = []                       # [auf dem Deck, Punkte]
		for i in pts.size() - 1:
			var a := inv * Vector3(float(pts[i][0]), 0.0, float(pts[i][1]))
			var b := inv * Vector3(float(pts[i + 1][0]), 0.0, float(pts[i + 1][1]))
			var cut := [0.0]
			for s: float in [s0, s1]:
				var f := (-s - a.z) / (b.z - a.z) if absf(b.z - a.z) > 0.01 else -1.0
				if f > 0.0 and f < 1.0:
					cut.append(f)
			cut.append(1.0)
			cut.sort()
			for j in cut.size() - 1:
				var m := a.lerp(b, (float(cut[j]) + float(cut[j + 1])) * 0.5)
				var on := -m.z > s0 and -m.z < s1 and absf(m.x) < half
				var q: Array = []
				for f: float in [cut[j], cut[j + 1]]:
					q.append([lerpf(float(pts[i][0]), float(pts[i + 1][0]), f), lerpf(float(pts[i][1]), float(pts[i + 1][1]), f), lerpf(float(pts[i][2]), float(pts[i + 1][2]), f)])
				if parts.is_empty() or bool(parts[-1][0]) != on:
					parts.append([on, [q[0]]])
				(parts[-1][1] as Array).append(q[1])
		if parts.size() == 1:
			rl["bridge"] = bool(parts[0][0])
			out.append(rl)
			continue
		for p: Array in parts:
			var c := rl.duplicate()
			c["bridge"] = p[0]
			c["pts"] = p[1]
			out.append(c)
	return out


static func _frame(meta: Dictionary) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, deg_to_rad(float(meta["yaw_deg"]))), Vector3(float(meta["x"]), 0.0, float(meta["z"])))


static func _flatten(m: Dictionary, zones: Array, inv: Transform3D) -> void:
	## Gehwegflächen in den Rechtecken (s0, s1, t0, t1) werden Fahrbahn, Bordstücke entfallen. enden.py kennt dieselben Rechtecke (EBEN)
	for r: Array in zones:
		for key: String in ["top_walk", "curb"]:
			var old: Array = m.get(key, [])
			var keep: Array = []
			for i in range(0, old.size() - 8, 9):
				var tri := old.slice(i, i + 9)
				var drin := true
				for k in 3:
					var q := inv * Vector3(float(tri[k * 3]), 0.0, float(tri[k * 3 + 2]))
					drin = drin and -q.z > float(r[0]) and -q.z < float(r[1]) and q.x > float(r[2]) and q.x < float(r[3])
				if not drin:
					keep.append_array(tri)
				elif key == "top_walk":
					for k in 3:
						tri[k * 3 + 1] = float(tri[k * 3 + 1]) - WALK_UP
					(m["top"] as Array).append_array(tri)
			m[key] = keep


func _strip(city: Dictionary, e: Dictionary, meta: Dictionary) -> void:
	## alte Körper dieser Brücke aus den Kacheldaten nehmen (nur im Speicher)
	var fr := _frame(meta)
	var inv := fr.affine_inverse()
	var zones: Array = e["zones"] if e.has("zones") else [[e["from"], e["to"], -float(e["half"]), e["half"]]]
	var low := float(e["low"])
	var high := float(e.get("high", INF))          # darüber liegt eine andere Brücke
	var inside := func(x: float, z: float) -> bool:
		var q := inv * Vector3(x, 0.0, z)
		for r: Array in zones:
			if -q.z > float(r[0]) and -q.z < float(r[1]) and q.x > float(r[2]) and q.x < float(r[3]):
				return true
		return false
	var ids: Array = e["lod2"]
	if bool(e.get("keep_top", false)):
		for m: Dictionary in city.get("bridge_meshes", []):
			if ids.has(String(m.get("id", ""))):
				m["side"] = []
				m["bot"] = []
				m["eb_yaw"] = deg_to_rad(float(meta["yaw_deg"]))
				if probe:
					_flatten(m, e.get("eben", []), inv)
				var top: Array = m.get("top", [])
				var f := PackedVector3Array()
				for i in top.size() / 3:
					f.append(Vector3(float(top[i * 3]), float(top[i * 3 + 1]), float(top[i * 3 + 2])))
				_remember_deck(String(m["id"]), f)
	else:
		city["bridge_meshes"] = (city.get("bridge_meshes", []) as Array).filter(func(m): return not ids.has(String(m.get("id", ""))))
	city["bridge_rails"] = (city.get("bridge_rails", []) as Array).filter(func(r):
		return float(r[4]) < low or float(r[4]) > high or not inside.call((float(r[0]) + float(r[2])) * 0.5, (float(r[1]) + float(r[3])) * 0.5))
	for r: Array in e.get("fences", []):
		for b: Dictionary in city.get("barriers", []):
			b["pts"] = (b["pts"] as Array).filter(func(p):
				var q := inv * Vector3(float(p[0]), 0.0, float(p[1]))
				return not (-q.z > float(r[0]) and -q.z < float(r[1]) and q.x > float(r[2]) and q.x < float(r[3])))
	if e.has("fences") and city.has("barriers"):       # ganz im Rechteck gelegene Linien sind jetzt leer, andere Skripte lesen den ersten Punkt
		city["barriers"] = (city["barriers"] as Array).filter(func(b: Dictionary) -> bool: return (b["pts"] as Array).size() > 1)
	for r: Array in e.get("mauern", []):
		city["barriers"] = _clip(city.get("barriers", []), inv, r)
	for r: Array in e.get("fence_to", []):         # Zaunpunkt der Karte an das Ende des eigenen Geländers rücken: s, t alt, s, t neu
		for b: Dictionary in city.get("barriers", []):
			for p: Array in b["pts"]:
				var q := inv * Vector3(float(p[0]), 0.0, float(p[1]))
				if absf(-q.z - float(r[0])) < 0.5 and absf(q.x - float(r[1])) < 0.5:
					q = fr * Vector3(float(r[3]), 0.0, -float(r[2]))
					p[0] = q.x
					p[1] = q.z
	if probe and e.has("tracks"):
		city["rails"] = _split_rails(city.get("rails", []), inv, float(e["tracks"][0]), float(e["tracks"][1]), float(e["tracks"][2]))
	for r: Array in e.get("lamp_y", []):           # Laternen auf der Brücke: Fuß auf Gehweghöhe statt auf dem Gelände darunter
		for l: Array in city.get("lamps", []):
			var q := inv * Vector3(float(l[0]), 0.0, float(l[1]))
			if absf(-q.z - float(r[0])) < 1.0 and absf(q.x - float(r[1])) < 1.0:
				l[2] = float(r[2])
				if l.size() == 4:                  # fünfte Stelle: Höhe des Lichtflecks, wie BridgeParts.lift_lamps
					l.append(float(r[2]))
	for r: Array in e.get("lamp_off", []):
		city["lamps"] = (city.get("lamps", []) as Array).filter(func(l):
			var q := inv * Vector3(float(l[0]), 0.0, float(l[1]))
			return absf(-q.z - float(r[0])) > 1.0 or absf(q.x - float(r[1])) > 1.0)
	for r: Array in e.get("steps", []):
		city["steps"] = (city.get("steps", []) as Array).filter(func(st):
			return not (st["pts"] as Array).all(func(p):
				var q := inv * Vector3(float(p[0]), 0.0, float(p[1]))
				return -q.z > float(r[0]) and -q.z < float(r[1]) and q.x > float(r[2]) and q.x < float(r[3])))
	var arches: Dictionary = city.get("bridge_arches", {})
	if bool(e.get("keep_top", false)):
		# gemauerte Bögen der Kartendatei stehen als ein Netz im Wurzelknoten
		_cut(arches, "tris", "n", inside)
	# Stahlbögen und Pfeiler reichen bis zum Boden, hier zählt nur der Grundriss
	for key: String in ["piers", "gpiers"]:
		if arches.has(key) and not e.has("high"):          # sonst stehen dort die Pfeiler der oberen Brücke
			arches[key] = (arches[key] as Array).filter(func(p): return not inside.call(float(p[0]), float(p[1])))
	var parts: Array = (arches.get("groups", []) as Array).duplicate()
	parts.append(arches.get("steel", null))
	for st in parts:
		if not st is Dictionary:
			continue
		_cut(st, "tris", "n", inside)


static func _clip(list: Array, inv: Transform3D, r: Array) -> Array:
	## Linienzüge der Karte auf das kürzen, was außerhalb eines Rechtecks der Brücke liegt (s von, bis, t von, bis)
	var out: Array = []
	for b: Dictionary in list:
		var pts: Array = b["pts"]
		var teile: Array = []
		var zug: Array = []
		var weg := false
		for i in pts.size() - 1:
			var p: Array = pts[i]
			var q: Array = pts[i + 1]
			var a := inv * Vector3(float(p[0]), 0.0, float(p[1]))
			var c := inv * Vector3(float(q[0]), 0.0, float(q[1]))
			var von := 0.0                             # Anteil der Strecke, der im Rechteck liegt
			var bis := 1.0
			for k: Array in [[-a.z, -c.z, r[0], r[1]], [a.x, c.x, r[2], r[3]]]:
				var d := float(k[1]) - float(k[0])
				if absf(d) < 1e-6:
					if float(k[0]) < float(k[2]) or float(k[0]) > float(k[3]):
						bis = -1.0
				else:
					var u := (float(k[2]) - float(k[0])) / d
					var w := (float(k[3]) - float(k[0])) / d
					von = maxf(von, minf(u, w))
					bis = minf(bis, maxf(u, w))
			if bis <= von:
				if zug.is_empty():
					zug.append(p)
				zug.append(q)
				continue
			weg = true
			if von > 0.0:
				if zug.is_empty():
					zug.append(p)
				zug.append([lerpf(p[0], q[0], von), lerpf(p[1], q[1], von)])
			if zug.size() > 1:
				teile.append(zug)
			zug = [[lerpf(p[0], q[0], bis), lerpf(p[1], q[1], bis)], q] if bis < 1.0 else []
		if not weg:
			out.append(b)
			continue
		if zug.size() > 1:
			teile.append(zug)
		for z: Array in teile:
			var n := b.duplicate()
			n["pts"] = z
			out.append(n)
	return out


func _cut(st: Dictionary, kt: String, kn: String, inside: Callable) -> void:
	## Dreiecke entfernen, deren Schwerpunkt im Grundriss liegt (Ecken als flache Zahlenreihe, Normalen je Dreieck oder Ecke)
	var tris: Array = st.get(kt, [])
	var nn: Array = st.get(kn, [])
	var per := nn.size() / maxi(tris.size() / 9, 1)
	var t2: Array = []
	var n2: Array = []
	for i in tris.size() / 9:
		var o := i * 9
		if inside.call((float(tris[o]) + float(tris[o + 3]) + float(tris[o + 6])) / 3.0, (float(tris[o + 2]) + float(tris[o + 5]) + float(tris[o + 8])) / 3.0):
			continue
		t2.append_array(tris.slice(o, o + 9))
		n2.append_array(nn.slice(i * per, i * per + per))
	st[kt] = t2
	st[kn] = n2


func _build(e: Dictionary, meta: Dictionary) -> void:
	var ps := load(DIR + String(e["file"]) + ".glb") as PackedScene
	if ps == null:
		return
	var root := ps.instantiate()
	var fr := _frame(meta)
	var rows: Dictionary = meta.get("reihen", {})
	var singles: Dictionary = meta.get("einzeln", {})
	var sets := {"FELD": {}}
	var teile: Array[MeshInstance3D] = []          # Netze des Baukörpers
	var huelle := {}                               # Abschnitt -> gemeinsame Hülle von Nah- und Fernfassung
	var fern := {}                                 # Abschnitte mit Fernfassung
	for r: String in rows.keys() + singles.keys():
		sets[r] = {}
	for n in root.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		if mi.mesh == null:
			continue
		var nm := String(mi.name)
		if nm.begins_with("KOL_"):
			_collide(mi, fr, "lod2:" + String(e["lod2"][0]))
			_remember_deck(nm + String(e["file"]), (fr * mi.transform) * mi.mesh.get_faces())
			continue
		var mat := _mat_name(mi)
		var group := nm.get_slice("_", 0)
		if sets.has(group):
			sets[group][mat] = mi.mesh
			continue
		var o := MeshInstance3D.new()
		o.name = nm
		o.mesh = mi.mesh
		o.transform = fr * mi.transform
		_dress(o, mat, e)
		add_child(o)
		var ab := nm.get_slice("_", nm.get_slice_count("_") - 1).to_int()
		o.set_meta("ab", ab)
		o.set_meta("fern", group == "FERN")
		teile.append(o)
		var bb := o.get_aabb()
		huelle[ab] = (huelle[ab] as AABB).merge(bb) if huelle.has(ab) else bb
		fern[ab] = bool(fern.get(ab, false)) or group == "FERN"
	root.free()
	for o: MeshInstance3D in teile:
		var ab := int(o.get_meta("ab"))
		if not bool(fern[ab]):
			continue
		# Der Wechsel zählt ab der Mitte der Hülle: für beide Fassungen dieselbe nehmen, sonst entstehen Lücken oder Dopplungen.
		# Kein Rand (margin): Ohne Überblenden wirkt er als Schaltabstand, nach einem Kamerasprung fehlten sonst beide Fassungen
		o.custom_aabb = huelle[ab]
		o.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
		if bool(o.get_meta("fern")):
			o.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			o.visibility_range_begin = FAR
		else:
			o.visibility_range_end = minf(FAR, o.visibility_range_end) if o.visibility_range_end > 0.0 else FAR
			o.visibility_range_end_margin = 0.0
	_railing(sets["FELD"], meta.get("feld", []), float(e["field"]), fr, e)
	for r: String in rows:
		_railing(sets[r], rows[r]["platz"], float(rows[r]["len"]), fr, e)
	for r: String in singles:
		_singles(sets[r], singles[r], fr, e)
		if (meta.get("licht", {}) as Dictionary).has(r):
			_lights(singles[r], meta["licht"][r], fr)


static func _mat_name(mi: MeshInstance3D) -> String:
	var m := mi.mesh.surface_get_material(0)
	return String(m.resource_name) if m != null else ""


func _dress(o: GeometryInstance3D, mat: String, e: Dictionary) -> void:
	o.material_override = material(mat, e)
	match mat:
		"edelstahl", "riffel":
			o.visibility_range_end = 420.0
			o.visibility_range_end_margin = 40.0
			o.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
			o.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		"rost", "noppen", "gummi":
			o.visibility_range_end = 500.0
			o.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		"pfeil_gruen", "kreuz_rot", "tempo_50", "lichtband", "leuchte_licht", "graffiti", "graffiti_1", "graffiti_2", "graffiti_3", "graffiti_stein", "graffiti_stein_1", "graffiti_stein_2", "graffiti_stein_3":
			o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			o.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		"draht":
			o.visibility_range_end = 380.0
			o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			o.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		"presse", "traeger_rot", "traeger_rost", "lager", "leuchtenkasten":
			o.visibility_range_end = 900.0
			o.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		"ausleger", "isolator", "gelaenderrohr", "schildhalter":
			o.visibility_range_end = 700.0
			o.gi_mode = GeometryInstance3D.GI_MODE_DISABLED


static func _single_xf(p: Array, fr: Transform3D) -> Transform3D:
	## [s, t, Höhe, Drehung]: 0 Grad zeigt mit der Modellachse nach Osten (+t), 180 nach Westen
	return fr * Transform3D(Basis(Vector3.UP, deg_to_rad(float(p[3]))), Vector3(float(p[1]), float(p[2]), -float(p[0])))


func _singles(parts: Dictionary, places: Array, fr: Transform3D, e: Dictionary) -> void:
	if parts.is_empty() or places.is_empty():
		return
	var c := _single_xf(places[places.size() / 2], fr).origin
	var loc: Array = []
	for p: Array in places:
		var x := _single_xf(p, fr)
		loc.append(Transform3D(x.basis, x.origin - c))
	for part: String in parts:
		var mm := MultiMesh.new()
		mm.mesh = parts[part]
		RenderUtil.fill_multimesh(mm, loc)
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.position = c
		_dress(mi, part, e)
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		mi.visibility_range_end = 1500.0
		add_child(mi)


func _lights(places: Array, head: Array, fr: Transform3D) -> void:
	## Köpfe für die echten Lichtquellen merken, für die Ferne ein weicher Fleck auf dem Deck (wie Dressing._light_pools)
	## head = [Ausladung, Höhe, Lampenart, Fleckmitte, Fleckhöhe über dem Fußpunkt, Fleckgröße]
	var quad := PlaneMesh.new()
	quad.size = Vector2.ONE * (float(head[5]) if head.size() > 5 else 13.0)
	var pool := Vector3(float(head[3]), float(head[4]) + 0.04, 0.0) if head.size() > 5 else Vector3(4.0, 0.04, 0.0)
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/light_pool.gdshader")
	quad.material = m
	var loc: Array = []
	var c := _single_xf(places[places.size() / 2], fr).origin
	for p: Array in places:
		var x := _single_xf(p, fr)
		_heads.append(x * Vector3(float(head[0]), float(head[1]), 0.0))
		_head_kinds.append(int(head[2]))
		loc.append(Transform3D(x.basis, x * pool - c))
	var mm := MultiMesh.new()
	mm.mesh = quad
	RenderUtil.fill_multimesh(mm, loc)
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.position = c
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	mi.visibility_range_end = 900.0
	add_child(mi)


func _railing(field: Dictionary, places: Array, ln: float, fr: Transform3D, e: Dictionary) -> void:
	## Geländerfelder als MultiMesh: nah Pfosten und Stäbe, fern die gemittelte Fläche, der Handlauf überall
	if field.is_empty() or places.is_empty():
		return
	var teil := AABB()
	for part: String in field:
		var bb: AABB = (field[part] as Mesh).get_aabb()
		teil = bb if teil.size == Vector3.ZERO else teil.merge(bb)
	var i := 0
	while i < places.size():
		var side := float(places[i][0])
		var xfs: Array = []
		while i < places.size() and float(places[i][0]) == side and xfs.size() < CHUNK:
			var p: Array = places[i]
			var a := Vector3(side * float(p[2]), float(p[3]), -float(p[1]))
			var b := Vector3(side * float(p[5]), float(p[6]), -float(p[4]))
			if side > 0.0:                      # Ostseite: gedreht statt gespiegelt, sonst zeigen die Flächen nach innen
				var q := a
				a = b
				b = q
			var d := b - a
			var h := Vector3(-d.z, 0.0, d.x).normalized()        # quer zur Achse, auch im Bogen nach innen
			xfs.append(fr * Transform3D(Basis(h, Vector3.UP, -d / ln), a))
			i += 1
		# Bezug in die Mitte legen: Sichtweite und LOD rechnen ab dem Knotenursprung bzw. dessen Hülle
		var c: Vector3 = (xfs[xfs.size() / 2] as Transform3D).origin
		var loc: Array = []
		for x: Transform3D in xfs:
			loc.append(Transform3D(x.basis, x.origin - c))
		# Alle Teile teilen sich eine Hülle, damit Nah-, Mittel- und Fernteil am selben Punkt wechseln (ohne Rand, wie in _build)
		var huelle: AABB = (loc[0] as Transform3D) * teil
		for x: Transform3D in loc:
			huelle = huelle.merge(x * teil)
		for part: String in field:
			var mm := MultiMesh.new()
			mm.mesh = field[part]
			RenderUtil.fill_multimesh(mm, loc)
			var mi := MultiMeshInstance3D.new()
			mi.multimesh = mm
			mi.position = c
			mi.custom_aabb = huelle
			# Mittelteile und Fernteile (Endung _mittel, _fern) lösen ihr Nahteil bei MID und FAR ab und tragen denselben Stoff
			var stoff := part if part == "gelaender_fern" else part.trim_suffix("_fern").trim_suffix("_mittel")
			_dress(mi, stoff, e)
			match stoff:
				"gelaender":
					mi.visibility_range_end = RAIL_NEAR if field.has("gelaender_fern") else 900.0
					# Die Netzvereinfachung warf Stäbe weg und klebte andere zu Klumpen zusammen. Ohne Fernstufe bleibt etwas
					# davon, ebenso am Ziergeländer der Bismarckbrücke (2600 Dreiecke je Feld)
					mi.lod_bias = 3.0 if not field.has("gelaender_fern") else (5.0 if e["file"] == "bismarckbruecke" else 20.0)
					mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
				"gelaenderrahmen":
					mi.visibility_range_end = 900.0
					mi.lod_bias = 3.0
					mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
				"gelaender_fern":
					mi.visibility_range_begin = RAIL_NEAR
					mi.visibility_range_end = 1100.0
					mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
					mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
				"wandpfosten", "holm", "holmgelaender", "schutztafel", "handlauf_grau":
					mi.visibility_range_end = 900.0
					mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
				"wellengitter", "seilnetz":
					mi.visibility_range_end = 700.0
					mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
					mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
				"gitterstab":
					mi.visibility_range_end = 450.0
					mi.visibility_range_end_margin = 60.0
					mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
					mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
				"glas", "glas_draht":
					mi.visibility_range_end = 2200.0
					mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
					mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
				"planke":
					mi.visibility_range_end = 700.0
					mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
				"handlauf":
					mi.visibility_range_end = 1600.0
					mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			if stoff != part:
				mi.visibility_range_begin = MID if part.ends_with("_mittel") else FAR
			if not part.ends_with("_fern") and part != "gelaender" and field.has(stoff + "_fern"):
				mi.visibility_range_end = MID if stoff == part and field.has(part + "_mittel") else FAR
				mi.visibility_range_end_margin = 0.0
			add_child(mi)


func _collide(mi: MeshInstance3D, fr: Transform3D, kind: String) -> void:
	var f := mi.mesh.get_faces()
	var xf := fr * mi.transform
	for i in f.size():
		f[i] = xf * f[i]
	var body := StaticBody3D.new()
	body.collision_layer = 1
	body.set_meta("kind", kind)
	var cs := CollisionShape3D.new()
	var sh := ConcavePolygonShape3D.new()
	sh.backface_collision = true
	sh.set_faces(f)
	cs.shape = sh
	body.add_child(cs)
	add_child(body)


# --- Materialien --------------------------------------------------------------------------------------------

static func material(name: String, e: Dictionary) -> Material:
	var key := "eb|%s|%s" % [e["file"], name]
	var m := TexLib.get_shared(key)
	if m != null:
		return m
	return TexLib.shared_material(key, _make(name, e))


static func _make(name: String, e: Dictionary) -> Material:
	match name:
		"stahl":
			var st := _steel(Color(String(e["steel"])), 0.0, 0.48, 0.5)
			st.set_shader_parameter("rusty", float(e.get("rusty", 0.0)))
			st.set_shader_parameter("deck_glow", float(e.get("glow", 0.0)))
			st.set_shader_parameter("bounce", float(e.get("bounce", 0.17)))
			return st
		"stahl_hell":
			var sh := _steel(Color(String(e["steel2"])), 0.0, 0.46, 0.42)
			sh.set_shader_parameter("deck_glow", float(e.get("glow", 0.0)))
			return sh
		"beton_unten":
			# Untersicht der Budapester Straße: Tafeln 1,30 x 0,90 m, sechzig Jahre alt
			var bu := _concrete(0, Color("#9d9382"), 0.85)
			bu.set_shader_parameter("panel", Vector2(1.30, 0.90))
			return bu
		"beton_pfeiler":
			var bp := _concrete(0, Color("#a89d88"), 0.8)
			bp.set_shader_parameter("panel", Vector2(3.30, 1.25))
			return bp
		"kappe", "kappe_fluegel":
			return _concrete(1, Color("#958b7a"), 0.95)
		"kappe_rille":
			return _concrete(6, Color("#bcb6a6"), 0.85)
		"schutzdach":
			var sd := _concrete(1, Color("#aca596"), 0.8)
			sd.set_shader_parameter("joint_len", 9000.0)
			return sd
		"blechkante":
			return _steel(Color("#c9cac5"), 0.4, 0.45, 0.4)
		"schutztafel":
			return _steel(Color(String(e["steel2"])), 0.1, 0.55, 0.55)
		"leuchtenkasten":
			return _steel(Color("#8d918c"), 0.3, 0.55, 0.6)
		"traeger_rot":
			return _steel(Color("#4f1d19"), 0.0, 0.58, 0.55)
		"traeger_rost":
			return _steel(Color("#5a3a2c"), 0.0, 0.74, 1.0)
		"presse":
			return _steel(Color("#1f4f94"), 0.0, 0.38, 0.35)
		"holmgelaender":
			return _steel(Color("#858c90"), 0.35, 0.46, 0.4)
		"handlauf_grau":
			return _steel(Color("#6f777b"), 0.35, 0.42, 0.35)
		"stahl_gesims":
			return _steel(Color("#5d5b58"), 0.0, 0.55, 0.75)
		"niet_hell", "gitterstab":
			return _steel(Color(String(e["steel"])), 0.0, 0.42, 0.32)
		"niet_blau":
			return _steel(Color(String(e["steel2"])), 0.0, 0.42, 0.42)
		"lager":
			return _steel(Color("#3f4446"), 0.2, 0.55, 0.7)
		"dehnfuge":            # überfahrene Fuge: stumpfer als blanker Stahl, sonst steht sie als heller Balken im Bild
			return _steel(Color("#72716c"), 0.6, 0.5, 0.6, 1.0)
		"fugenstahl":
			return _steel(Color("#9d9c96"), 0.7, 0.42, 0.4, 1.0)
		"riffelblech":
			return _steel(Color("#71767a"), 0.55, 0.5, 0.55)
		"wellengitter":
			var wg := ShaderMaterial.new()
			wg.shader = load("res://shaders/eb_mesh.gdshader")
			wg.set_shader_parameter("paint", Color(String(e["rail"])))
			return wg
		"seilnetz":
			var sn := ShaderMaterial.new()
			sn.shader = load("res://shaders/eb_mesh.gdshader")
			sn.set_shader_parameter("paint", Color("#a9acad"))
			sn.set_shader_parameter("rhombic", true)
			sn.set_shader_parameter("pitch", Vector2(0.104, 0.060))
			sn.set_shader_parameter("wire", 0.0024)
			return sn
		"stahl_weiss":
			return _steel(Color(String(e["steel2"])), 0.0, 0.45, 0.6)
		"mast_dunkel":
			return _steel(Color("#6c7072"), 0.35, 0.48, 0.3)
		"seil_grau":
			var sg := ShaderMaterial.new()
			sg.shader = load("res://shaders/eb_cable.gdshader")
			sg.set_shader_parameter("paint", Color("#4d5153"))
			sg.set_shader_parameter("radius", 0.022)
			sg.set_shader_parameter("min_px", 0.45)
			sg.set_shader_parameter("rib_part", 0.0)
			return sg
		"belag_sand":
			# Dünnbelag aus Epoxidharz mit Sandabstreuung, nachts vom LED-Streifen im westlichen Handlauf beleuchtet
			var bs := _concrete(2, Color("#b59b78"), 0.4)
			bs.set_shader_parameter("joint_len", 9000.0)
			bs.set_shader_parameter("glow", 0.55)
			return bs
		"gelaender_db":
			return _steel(Color("#66726e"), 0.35, 0.5, 0.45)
		"kanal":
			return _concrete(1, Color("#a3a5a1"), 0.5)
		"abdeckung":
			return _concrete(1, Color("#8b8377"), 0.85)
		"kaimauer":
			# über hundert Jahre alte Hafenmauer, fast schwarz verkrustet
			var km := BridgeMasonry.material().duplicate() as ShaderMaterial
			km.set_shader_parameter("fresh_col", Vector3(0.165, 0.140, 0.112))
			km.set_shader_parameter("aged_col", Vector3(0.098, 0.083, 0.068))
			km.set_shader_parameter("crust_col", Vector3(0.044, 0.039, 0.035))
			km.set_shader_parameter("age", 0.72)
			return km
		"steg":
			return _concrete(1, Color("#b9b8b0"), 0.55)
		"wegbelag":
			return _concrete(2, Color("#b3afa4"), 0.6)
		"beton_alt":
			return _concrete(0, Color("#968f82"), 0.85)
		"beton_kopf":
			return _concrete(0, Color("#bbbbab"), 0.7)
		"waschbeton":
			return _concrete(1, Color("#7d766c"), 0.9)
		"elbstein", "elbstein_dunkel", "elbstein_gesims":
			# heller Elbsandstein der Bismarckbrücke; Deckplatten und Gesims unter schwarzer Kruste
			var ss := BridgeMasonry.material().duplicate() as ShaderMaterial
			ss.set_shader_parameter("fresh_col", Vector3(0.500, 0.390, 0.260))
			ss.set_shader_parameter("aged_col", Vector3(0.300, 0.222, 0.150))
			ss.set_shader_parameter("age", {"elbstein": 0.36, "elbstein_dunkel": 0.80, "elbstein_gesims": 0.62}[name])
			ss.set_shader_parameter("fresh_part", 0.0 if name == "elbstein_dunkel" else 0.10)
			return ss
		"bruchstein_grau":
			# neue Verkleidung der Nachbarbrücke
			var bg := BridgeMasonry.material().duplicate() as ShaderMaterial
			bg.set_shader_parameter("fresh_col", Vector3(0.330, 0.285, 0.225))
			bg.set_shader_parameter("aged_col", Vector3(0.205, 0.175, 0.140))
			bg.set_shader_parameter("age", 0.35)
			return bg
		"gelaender_weiss":
			return _steel(Color("#cfd2d3"), 0.2, 0.42, 0.12)
		"zyklopen":
			var zy := ShaderMaterial.new()
			zy.shader = load("res://shaders/eb_rubble.gdshader")
			zy.set_shader_parameter("face_albedo", TexLib.texture("stone_face", "albedo"))
			zy.set_shader_parameter("face_normal", TexLib.texture("stone_face", "normal"))
			zy.set_shader_parameter("face_rough", TexLib.texture("stone_face", "rough"))
			zy.set_shader_parameter("tile_m", TexLib.tile_size("stone_face"))
			return zy
		"bronze":
			return _steel(Color("#3a3d3f"), 0.75, 0.42, 0.25)
		"sandstein_rot":
			# rötlicher Naturstein der Autobahnbrücke, bossiertes Wechselmauerwerk
			var so := ShaderMaterial.new()
			so.shader = load("res://shaders/eb_bossage.gdshader")
			so.set_shader_parameter("face_albedo", TexLib.texture("stone_face", "albedo"))
			so.set_shader_parameter("face_normal", TexLib.texture("stone_face", "normal"))
			so.set_shader_parameter("face_rough", TexLib.texture("stone_face", "rough"))
			so.set_shader_parameter("tile_m", TexLib.tile_size("stone_face"))
			return so
		"sockel":
			return _concrete(1, Color("#8b7866"), 0.75)
		"markierung":
			return _concrete(1, Color("#e2e2dc"), 0.35)
		"sandstein":
			# Pfeiler der Eisenbahnbrücke Niederwartha: ockerfarbene Quader, dazwischen einzelne schwarz gebliebene
			var sq := BridgeMasonry.material().duplicate() as ShaderMaterial
			sq.set_shader_parameter("fresh_col", Vector3(0.470, 0.355, 0.225))
			sq.set_shader_parameter("aged_col", Vector3(0.270, 0.198, 0.130))
			sq.set_shader_parameter("fresh_part", 0.20)
			sq.set_shader_parameter("age", 0.42)
			return sq
		"gelaenderrohr":
			return _steel(Color("#7f8482"), 0.6, 0.5, 0.5)
		"mast_ol":
			return _steel(Color("#a3786a"), 0.0, 0.62, 0.7)
		"ausleger":
			return _steel(Color("#9a9fa1"), 0.7, 0.45, 0.4)
		"ausleger_hell":
			return _steel(Color("#c5c7c4"), 0.2, 0.45, 0.4)
		"isolator":
			return _steel(Color("#4a281e"), 0.0, 0.22, 0.1)
		"draht":
			var dr := ShaderMaterial.new()
			dr.shader = load("res://shaders/eb_cable.gdshader")
			dr.set_shader_parameter("paint", Color("#3a322c"))
			dr.set_shader_parameter("radius", 0.008)
			dr.set_shader_parameter("min_px", 0.45)
			dr.set_shader_parameter("rib_part", 0.0)
			return dr
		"schild_gelb":
			return _steel(Color("#eeb000"), 0.0, 0.4, 0.2)
		"schild_rot":
			return _steel(Color("#b51f28"), 0.0, 0.4, 0.2)
		"schild_weiss":
			return _steel(Color("#e4e4df"), 0.0, 0.4, 0.25)
		"schildhalter":
			return _steel(Color("#8c9193"), 0.7, 0.45, 0.3)
		"signalmast":
			return _steel(Color("#7d8285"), 0.25, 0.5, 0.35)
		"gelaender", "gelaenderrahmen":
			return _steel(Color(String(e["rail"])), 0.55, 0.44, 0.35)
		"handlauf":
			return _steel(Color("#a9acae"), 0.85, 0.36, 0.3, 1.0)
		"edelstahl", "riffel":
			return _steel(Color("#a5a7a8"), 0.85, 0.40, 0.3, 1.0)
		"beton":
			return _concrete(0, Color("#a8a49a"), 0.6)
		"beton_hell":
			return _concrete(0, Color("#bdb7a9"), 0.62)
		"beton_sockel":
			# Bogenfüße und Stützensockel am Ufer: geglätteter Beton, warm im Ton, mit Schmutzsaum am Boden
			var bs := _concrete(0, Color("#aca08c"), 0.6)
			bs.set_shader_parameter("stain", 1.0)
			return bs
		"beton_nut":
			return _concrete(4, Color("#bdb5a4"), 0.6)
		"beton_brett":
			return _concrete(5, Color("#a09687"), 0.55)
		"beton_rot":
			return _concrete(0, Color("#a58c78"), 0.9)
		"gesims":
			return _concrete(1, Color("#c6c1b5"), 0.7)
		"mittelkappe":
			return _concrete(1, Color("#a59b8c"), 0.6)
		"gehweg_alt":
			return _concrete(2, Color("#b5aa9b"), 0.6)
		"gehweg":
			if e.has("bars"):
				return _concrete(2, Color("#b8aa98"), 0.6)
			# Gegen die Fahrbahn 1,6- bis 2,0-mal so hell (Bogen_pano), mit dem alten Ton war es das Dreifache
			var g := _concrete(2, Color("#8f8a83"), 0.55)
			g.set_shader_parameter("glow", 1.0)
			g.set_shader_parameter("line_a", Vector2(2.72, 0.06))
			g.set_shader_parameter("line_b", Vector2(4.75, 0.125))
			g.set_shader_parameter("line_b_range", Vector2(67.0, 260.0))
			return g
		"bord":
			return _concrete(3, Color("#ab8f80"), 0.5)
		"noppen":
			return _concrete(1, Color("#a8604e"), 0.4)
		"asphalt", "belag":
			# dieselben Bodentexturen und dieselbe Nässe wie die anschließende Straße
			return _road_material()
		"vorplatz":
			# Öffnung der Ufermauer vor der Brücke: gleiches Kleinpflaster wie der Gehweg, in den sie übergeht
			return _road_material(12)
		"pflaster":
			# Sandsteinpflaster der Uferterrassen: größere, warme Steine
			var pf := ShaderMaterial.new()
			pf.shader = load("res://shaders/eb_pave.gdshader")
			pf.set_shader_parameter("tex_albedo", TexLib.texture("cobble", "albedo"))
			pf.set_shader_parameter("tex_normal", TexLib.texture("cobble", "normal"))
			pf.set_shader_parameter("tex_rough", TexLib.texture("cobble", "rough"))
			pf.set_shader_parameter("tile_m", TexLib.tile_size("cobble") / 0.7)
			pf.set_shader_parameter("water_y", float(e.get("water_y", -9999.0)))
			pf.set_shader_parameter("roof", 13.6 if e["file"] == "waldschloesschen" else 0.0)
			return pf
		"schotter":
			return TexLib.tri_material("gravel", 1.0)
		"beton_pylon":
			return _concrete(5, Color("#c3bbac"), 0.45)
		"fuge":
			return _concrete(1, Color("#77705f"), 0.6)
		"bord_beton":
			return _concrete(1, Color("#b1a797"), 0.6)
		"seil":
			var ca := ShaderMaterial.new()
			ca.shader = load("res://shaders/eb_cable.gdshader")
			ca.set_shader_parameter("paint", Color("#a33238"))
			return ca
		"seilklemme":
			return _steel(Color("#c9cbca"), 0.4, 0.4, 0.3)
		"wandpfosten":
			return _steel(Color("#8e979b"), 0.45, 0.45, 0.35)
		"holm":
			return _steel(Color("#b5383d"), 0.0, 0.42, 0.3)
		"glas", "glas_draht":
			var gl := ShaderMaterial.new()
			gl.shader = load("res://shaders/eb_glass.gdshader")
			gl.set_shader_parameter("wired", name == "glas_draht")
			return gl
		"mast":
			return _steel(Color("#4a5055"), 0.35, 0.48, 0.3)
		"leuchte":
			return _steel(Color("#6a7074"), 0.35, 0.45, 0.25)
		"leuchte_licht":
			var ll := ShaderMaterial.new()
			ll.shader = load("res://shaders/eb_lamp.gdshader")
			return ll
		"stange":
			return _steel(Color("#dcdcd6"), 0.0, 0.42, 0.45)
		"rohr":
			return _steel(Color("#b9bcbc"), 0.6, 0.45, 0.4)
		"planke":
			return _steel(Color("#a2a7a9"), 0.75, 0.46, 0.45)
		"altstahl":
			return _steel(Color("#2f4c69"), 0.0, 0.5, 0.8)
		"gitter":
			var gi := ShaderMaterial.new()
			gi.shader = load("res://shaders/eb_grate.gdshader")
			gi.set_shader_parameter("framed", false)
			gi.set_shader_parameter("pitch", Vector2(0.05, 0.05))
			gi.set_shader_parameter("wire", Vector2(0.004, 0.004))
			return gi
		"graffiti", "graffiti_1", "graffiti_2", "graffiti_3", "graffiti_stein", "graffiti_stein_1", "graffiti_stein_2", "graffiti_stein_3":
			var stein := name.begins_with("graffiti_stein")
			var gm := ShaderMaterial.new()
			gm.shader = load("res://shaders/eb_graffiti.gdshader")
			gm.set_shader_parameter("paint", load("res://assets/textures/bruecken/eb_motive.png"))
			gm.set_shader_parameter("stones", 1.0 if stein else 0.0)
			gm.set_shader_parameter("grooves", 1.0 if e["file"] == "fluegelweg" else 0.0)
			# Lagen von unten nach oben. Auf Pfeilern vor allem anderen Durchsichtigen, auf der Glaswand der A 4 nach dem Glas
			var lage := int(name.right(1)) if name.right(1).is_valid_int() else 0
			gm.render_priority = lage + (1 if e["file"] == "autobahn_a4" and not stein else -4)
			return gm
		"rost":
			var r := ShaderMaterial.new()
			r.shader = load("res://shaders/eb_grate.gdshader")
			return r
		"gelaender_fern":
			var f := ShaderMaterial.new()
			f.shader = load("res://shaders/eb_rods.gdshader" if e.has("bars") else "res://shaders/eb_bars.gdshader")
			f.set_shader_parameter("paint", Color(String(e["rail"])))
			f.set_shader_parameter("post_len", float(e["field"]))
			if not e.has("bars"):
				f.set_shader_parameter("deck_glow", float(e.get("glow", 0.0)))
			elif e.has("rod"):                 # Teilung, Breite und Tiefe der Stäbe, Breite und Tiefe der Pfosten
				var r: Array = e["rod"]
				f.set_shader_parameter("bar_step", float(r[0]))
				f.set_shader_parameter("bar", Vector2(r[1], r[2]))
				f.set_shader_parameter("post", Vector2(r[3], r[4]))
				f.set_shader_parameter("panel", e.get("panel", Vector3(0.0, 1.0, 0.91)))
			return f
		"pfeil_gruen", "kreuz_rot", "tempo_50":
			var s := ShaderMaterial.new()
			s.shader = load("res://shaders/eb_signal.gdshader")
			s.set_shader_parameter("sign_kind", ["pfeil_gruen", "kreuz_rot", "tempo_50"].find(name))
			s.set_shader_parameter("lamp", Color(1.0, 0.07, 0.04) if name == "kreuz_rot" else Color(0.10, 1.0, 0.42))
			return s
		"lichtband":
			var l := ShaderMaterial.new()
			l.shader = load("res://shaders/eb_led.gdshader")
			return l
	var own := City.make(name, e)
	if own != null:
		return own
	var d := StandardMaterial3D.new()
	d.albedo_color = Color("#17191b") if name in ["signal", "gummi", "dehnband"] else Color(0.4, 0.4, 0.4)
	d.roughness = 0.6 if name == "signal" else 0.9
	return d


static func _steel(c: Color, metal: float, rough: float, age: float, brushed := 0.0) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/eb_steel.gdshader")
	m.set_shader_parameter("paint", c)
	m.set_shader_parameter("metal", metal)
	m.set_shader_parameter("rough", rough)
	m.set_shader_parameter("age", age)
	m.set_shader_parameter("brushed", brushed)
	return m


static func _concrete(mode: int, c: Color, age: float) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/eb_concrete.gdshader")
	m.set_shader_parameter("tex_albedo", TexLib.texture("concrete", "albedo"))
	m.set_shader_parameter("tex_normal", TexLib.texture("concrete", "normal"))
	m.set_shader_parameter("tex_rough", TexLib.texture("concrete", "rough"))
	m.set_shader_parameter("mode", mode)
	m.set_shader_parameter("tint", c)
	m.set_shader_parameter("age", age)
	return m
