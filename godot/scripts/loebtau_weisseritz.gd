class_name LoebtauWeisseritz
extends RefCounted
## Weißeritz in Löbtau zwischen Altplauen und Emerich-Ambros-Ufer: Brücken, Rohrbrücken und die Trennwand am Knick.
## Modelle aus tools/loebtau/weisseritz/bauten.py, Belege und Annahmen in docs/loebtau_weisseritz.md. Aufgerufen aus loebtau.gd.
##
## Der Einbau läuft über ElbBridges (gleiche Einträge wie dort in LIST): Fahrbahn, Borde und Gehwege bleiben aus der Karte, das
## Modell ersetzt Stirnflächen, Untersicht und Geländer des LoD2-Decks.

# ElbBridges sucht seine Modelle unter assets/models/bruecken. Von dort führt der Pfad in den eigenen Ordner
const ORDNER := "../loebtau/weisseritz/"
const KACHEL := "408_5654"

## file: Modell; lod2: ersetzte Decks; zones: Rechtecke [s von, s bis, t von, t bis], in denen Geländer der Karte entfallen; low: ab dieser
## Höhe; caps: Flächen (s, t, zuletzt die Höhe), bis zu denen der Boden gesenkt wird. Das Höhenraster verschmiert die senkrechten
## Widerlager unter den Decks zu Schrägen, sie ragten sonst durch die Wände in den Fluss. Die Flächen enden erst 1 m hinter der Wandflucht,
## weil das Gelände von einer Zelle zur nächsten ansteigt. deck: Rechteck des Decks [s von, s bis, t von,
## t bis], an dem die Ufermauern der Karte enden.
const BAUTEN: Array[Dictionary] = [
	{"file": "wernerstrasse", "deck": [-25.6, 26.0, -8.7, 8.5], "name": "Weißeritzbrücke Wernerstraße", "lod2": ["DESNATPU100019jd"], "zones": [[-26.5, 27.0, -9.4, 9.2]], "low": 5.4,
		"caps": [[[14.4, -7.6], [19.6, -7.6], [21.4, 7.6], [16.2, 7.6], 2.2], [[-9.6, -7.6], [-3.6, -7.6], [-1.8, 7.6], [-7.8, 7.6], 1.9]],
		"field": 2.25, "rail": "#a3a8a8"},
	{"file": "oederaner", "deck": [-16.9, 18.0, -7.4, 9.1], "name": "Weißeritzbrücke Oederaner Straße", "lod2": ["DESNATPU10001Gkk"], "zones": [[-18.0, 19.0, -8.0, 9.8]], "low": 9.4,
		"caps": [[[-9.4, -7.2], [15.3, -7.2], [8.8, 9.0], [-15.9, 9.0], 5.45]],
		"field": 2.25, "rail": "#45494a"},
	{"file": "wuerzburger", "deck": [-20.5, 17.5, -10.7, 4.7], "name": "Weißeritzbrücke Würzburger Straße", "lod2": ["DESNATPU10002CAS"], "zones": [[-21.0, 18.5, -11.4, 5.4]], "low": 14.4,
		"caps": [[[-14.5, -10.6], [11.2, -10.6], [14.2, 4.6], [-11.5, 4.6], 10.05]],
		"field": 2.30, "rail": "#3e4142"},
	{"file": "altplauen", "deck": [-18.7, 18.7, -9.4, 9.4], "name": "Weißeritzbrücke Altplauen", "lod2": ["DESNATPU10001IN1"], "zones": [[-19.5, 19.5, -8.8, 8.8]], "low": 17.0,
		"caps": [[[-14.5, -8.2], [12.3, -8.2], [14.5, 8.2], [-12.3, 8.2], 13.0]],
		"field": 2.25, "rail": "#5d6361"},
	{"file": "bienertsteg", "name": "Steg Bienertstraße", "lod2": ["DESNATPU10000jYU"], "zones": [[-17.0, 15.0, -4.4, 3.4]], "low": 14.8,
		"caps": [[[-13.6, -4.0], [13.0, -4.0], [11.4, 3.2], [-15.2, 3.2], 11.9]],
		# Gehbahn der Karte liegt 28 cm unter der gemessenen Höhe (DOM1: 15,63), an beiden Enden läuft sie auf die alte Höhe aus
		"heben": [[-18.6, 0.0], [-14.4, 0.28], [12.2, 0.28], [16.8, 0.0]],
		"field": 1.96, "rail": "#505355"},
	{"file": "steg_rohre", "name": "Rohrleitungen am Steg Bienertstraße", "lod2": ["loebtau:steg_rohre"], "zones": [], "low": 0.0, "field": 1.0, "rail": "#a3a8a8"},
	{"file": "rohr_hoch", "name": "Rohrbrücke südlich der Würzburger Straße", "lod2": ["loebtau:rohr_hoch"], "zones": [], "low": 0.0, "field": 1.0, "rail": "#a3a8a8"},
	{"file": "rohr_tief", "name": "Rohrbrücke nördlich der Würzburger Straße", "lod2": ["loebtau:rohr_tief"], "zones": [], "low": 0.0, "field": 1.0, "rail": "#a3a8a8"},
	{"file": "trennwand", "name": "Trennwand am Weißeritzknick", "lod2": ["loebtau:trennwand"], "zones": [], "low": 0.0, "field": 1.0, "rail": "#a3a8a8"},
	{"file": "rohr_loebtauer", "name": "Rohrleitung an der Löbtauer Straße", "lod2": ["loebtau:rohr_loebtauer"], "zones": [], "low": 0.0, "field": 1.0, "rail": "#a3a8a8"},
	{"file": "rohr_ambros", "name": "Rohrbrücke Emerich-Ambros-Ufer", "lod2": ["loebtau:rohr_ambros"], "zones": [], "low": 0.0, "field": 1.0, "rail": "#a3a8a8"},
]


static func daten(tile: Tile) -> void:
	## Vor dem Gelände: Senkungsflächen, alte Brückenteile herausnehmen, Modelle anhängen
	_trennwand_raus(tile)
	_senken(tile)
	_mauern_ruecken(tile)
	_mauern_kuerzen(tile)
	_mauern_melden(tile)
	_ufer_melden(tile)
	_baeume_ans_ufer(tile)
	for b: Dictionary in BAUTEN:
		var e := b.duplicate(true)
		e["file"] = ORDNER + String(b["file"])
		e["keep_top"] = true
		if e.has("caps"):
			ElbBridges._caps(tile, e)
		if tile.key != KACHEL or World.quitting or not ResourceLoader.exists(ElbBridges.DIR + String(e["file"]) + ".glb"):
			continue
		var meta = JSON.parse_string(FileAccess.get_file_as_string(ElbBridges.DIR + String(e["file"]) + ".json"))
		if not meta is Dictionary:
			continue
		var bau := Bau.new()
		bau.name = "Weisseritz_" + String(b["file"])
		bau._tile = tile
		tile._mods.append(bau)
		if e.has("heben"):
			_heben(tile.city, e, meta)
		bau._strip(tile.city, e, meta)
		bau._build(e, meta)


static func _heben(city: Dictionary, e: Dictionary, meta: Dictionary) -> void:
	## Gehbahn des Decks anheben, Stützpunkte [s, Maß] längs der Brücke
	var inv := ElbBridges._frame(meta).affine_inverse()
	var kurve: Array = e["heben"]
	for m: Dictionary in city.get("bridge_meshes", []):
		if not (e["lod2"] as Array).has(String(m.get("id", ""))):
			continue
		for k: String in ["top", "top0", "top_walk", "top_conc", "curb"]:
			var v: Array = m.get(k, [])
			for i in v.size() / 3:
				var s := -(inv * Vector3(v[i * 3], 0.0, v[i * 3 + 2])).z
				var h := 0.0
				for j in kurve.size() - 1:
					if s >= kurve[j][0] and s <= kurve[j + 1][0]:
						h = remap(s, kurve[j][0], kurve[j + 1][0], kurve[j][1], kurve[j + 1][1])
				v[i * 3 + 1] = float(v[i * 3 + 1]) + h


static func _trennwand_raus(tile: Tile) -> void:
	## Die Karte führt die Trennwand als dünne Mauer ohne Höhe (OSM 813477984), an ihrer Stelle steht das Modell
	if tile.key != KACHEL or not tile.city.has("barriers") or not ResourceLoader.exists("res://assets/models/loebtau/weisseritz/trennwand.glb"):
		return
	tile.city["barriers"] = (tile.city["barriers"] as Array).filter(func(b: Dictionary) -> bool:
		if b["kind"] != "wall" or (b["pts"] as Array).is_empty():
			return true
		var p: Array = b["pts"][0]
		for q: Vector2 in [Vector2(-1747.7, 659.4), Vector2(-1702.8, 536.5)]:
			if Vector2(p[0], p[1]).distance_to(q) < 1.0:
				return false
		return true)


static func _senken(tile: Tile) -> void:
	## Das Höhenraster läuft vor den Ufermauern als Rampe aus, bis 5 m hoch und 7 m breit. In Wirklichkeit stehen die Mauern senkrecht
	## auf einer ebenen Berme (Oberflächenmodell, tools/loebtau/weisseritz/senken.py)
	const DATEI := "res://assets/models/loebtau/weisseritz/senken.json"
	if tile.key != KACHEL or not FileAccess.file_exists(DATEI):
		return
	var neu = JSON.parse_string(FileAccess.get_file_as_string(DATEI))
	if neu is Array:
		tile.city["height_caps"] = (tile.city.get("height_caps", []) as Array) + (neu as Array)


## Ostufer: Auf zwei Strecken liegt die Mauerlinie der Karte bis 3,3 m vor der Kante im Höhenraster (z, Meter zur Landseite), am
## Oberflächenmodell bei z 1563 bestätigt. Auf der alten Linie stünde nur eine kniehohe Mauer vor einer Geländeklippe
const VERSATZ: Array[Vector2] = [Vector2(1096, 0.0), Vector2(1107, 1.2), Vector2(1113, 1.9), Vector2(1120, 1.6), Vector2(1129, 1.2), Vector2(1141, 2.5), Vector2(1158, 2.8),
	Vector2(1170, 2.9), Vector2(1187, 2.5), Vector2(1192, 2.2), Vector2(1198, 1.5), Vector2(1206, 0.6), Vector2(1215, 0.0), Vector2(1511, 0.0), Vector2(1518, 0.5), Vector2(1528, 1.5),
	Vector2(1538, 2.5), Vector2(1548, 3.1), Vector2(1556, 2.5), Vector2(1573, 2.5), Vector2(1578, 1.8), Vector2(1583, 1.2), Vector2(1592, 0.0)]


static func _mauern_ruecken(tile: Tile) -> void:
	if tile.key != KACHEL or not tile.city.has("barriers"):
		return
	var mess: Array = JSON.parse_string(FileAccess.get_file_as_string(BETT))
	for b: Dictionary in tile.city["barriers"]:
		if b["kind"] != "retaining_wall":
			continue
		var linie := PackedVector3Array()
		var betrifft := false
		for q: Array in b["pts"]:
			linie.append(Vector3(q[0], 0, q[1]))
			betrifft = betrifft or (q[0] > -1790.0 and q[0] < -1660.0 and q[1] > VERSATZ[0].x and q[1] < VERSATZ[-1].x)
		if not betrifft or linie.size() < 2:
			continue
		var neu: Array = []
		for q in RiverBank._resample(linie, 3.0):
			var p := Vector2(q.x, q.z)
			var weit := 0.0
			for k in VERSATZ.size() - 1:
				if p.y >= VERSATZ[k].x and p.y < VERSATZ[k + 1].x:
					weit = lerpf(VERSATZ[k].y, VERSATZ[k + 1].y, inverse_lerp(VERSATZ[k].x, VERSATZ[k + 1].x, p.y))
			if weit > 0.0:
				var mitte := Vector2.INF
				for m: Array in mess:
					var c := Vector2(m[0], m[1])
					if c.distance_squared_to(p) < mitte.distance_squared_to(p):
						mitte = c
				if mitte.distance_to(p) < 20.0 and _ufer(p, mess) > 0.0:
					p += (p - mitte).normalized() * weit
			neu.append([p.x, p.y])
		b["pts"] = neu


static func _mauern_kuerzen(tile: Tile) -> void:
	## Die Karte führt die Ufermauern unter den Brücken durch. Ihre Abdeckplatten lägen quer auf Gehweg und Mittelinsel, unter dem Deck
	## stehen die Widerlager des Modells
	if tile.key != KACHEL or not tile.city.has("barriers"):
		return
	for b: Dictionary in BAUTEN:
		var datei := ElbBridges.DIR + ORDNER + String(b["file"]) + ".json"
		if not b.has("deck") or not FileAccess.file_exists(datei):
			continue
		var meta = JSON.parse_string(FileAccess.get_file_as_string(datei))
		if not meta is Dictionary:
			continue
		var fr := ElbBridges._frame(meta)
		var inv := fr.affine_inverse()
		var d: Array = b["deck"]
		var deck := PackedVector2Array([Vector2(d[0], d[2]), Vector2(d[1], d[2]), Vector2(d[1], d[3]), Vector2(d[0], d[3])])
		var out: Array = []
		for m: Dictionary in tile.city["barriers"]:
			var zug := PackedVector2Array()
			if m["kind"] == "retaining_wall":
				for q: Array in m["pts"]:
					var v := inv * Vector3(q[0], 0.0, q[1])
					zug.append(Vector2(-v.z, v.x))
			if zug.size() < 2 or Geometry2D.intersect_polyline_with_polygon(zug, deck).is_empty():
				out.append(m)
				continue
			for rest in Geometry2D.clip_polyline_with_polygon(zug, deck):
				var lang := 0.0
				var pts: Array = []
				for i in rest.size():
					var v := fr * Vector3(rest[i].y, 0.0, -rest[i].x)
					pts.append([v.x, v.z])
					lang += rest[i].distance_to(rest[i - 1]) if i > 0 else 0.0
				if lang > 1.0:
					var teil := m.duplicate()
					teil["pts"] = pts
					out.append(teil)
		tile.city["barriers"] = out


# --- Steinflächen im Bett ----------------------------------------------------------------------------------------------

const BETT := "res://assets/models/loebtau/weisseritz/bett.json"
const BETT_Z := [-110.0, 2196.0]         # Abschnitt mit Messwerten
const QUER := 9                          # Punkte je Querprofil
const FELD := 64.0                       # Netze je Feld, damit Sichtweite und Ausblendung greifen


static func boden(tile: Tile, _noise: Texture2D) -> void:
	## Helle Wasserbausteine zwischen Rinne und Ufermauer. Die Uferprofile hat StreamBank schon vermessen (gleiche Uferlinie, gleicher
	## Mauerabstand), hier kommt nur die Oberfläche der Berme dazu. Steinanteil je Seite: tools/loebtau/weisseritz/bett.py
	## Erst nach den Straßen: Die Senkungen vor den Mauern (height_caps) und die Bodenmaske gibt es vorher nicht. StreamBank.survey merkt
	## sich das erste Ergebnis, ein früherer Aufruf stellte alle Ufermauern auf die alte Geländerampe
	if tile.terrain == null or not FileAccess.file_exists(BETT):
		return
	var lines: Array = StreamBank.survey(tile.terrain, tile.city)["lines"]
	if lines.is_empty():
		return
	var mess: Array = JSON.parse_string(FileAccess.get_file_as_string(BETT))
	var felder := {}
	var gras := {}
	# reine Rechenarbeit, je Uferlinie ein Paket mit eigener Ausgabe
	var teile: Array = []
	for ln in lines:
		teile.append([{}, {}])
	Terrain.Parallel.run(lines.size(), func boden_1(k: int) -> void:
		if World.quitting:
			return
		_berme(tile.terrain, lines[k], mess, teile[k][0], teile[k][1])
		_boeschung(tile.terrain, lines[k], teile[k][0], teile[k][1]))
	for e: Array in teile:
		_dazu(felder, gras, e[0], e[1])
	if felder.is_empty() or World.quitting:
		return
	var node := Node3D.new()
	node.name = "Sohlpflaster"
	tile._mods.append(node)
	_kronen(tile)
	_unter_dem_deck(tile)
	_fuss(tile)
	_ufergras(node, gras)
	_quaderfuss(node, lines)
	_gleite(node, tile.terrain, lines)
	_mauern(node, tile)
	_ufergelaender(node, tile, lines)
	_einlaeufe(node, tile)
	_tafeln(node, tile)
	_rinne(node, tile)
	var mat := _pflaster()
	for c: Vector2i in felder:
		var f: Dictionary = felder[c]
		if (f["i"] as PackedInt32Array).is_empty():
			continue
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = f["p"]
		a[Mesh.ARRAY_NORMAL] = f["n"]
		a[Mesh.ARRAY_COLOR] = f["c"]
		a[Mesh.ARRAY_TEX_UV2] = f["u"]
		a[Mesh.ARRAY_INDEX] = f["i"]
		var netz := ArrayMesh.new()
		netz.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		Ladetakt.netz(a)
		var mi := MeshInstance3D.new()
		mi.mesh = netz
		mi.material_override = mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.visibility_range_end = 900.0
		mi.visibility_range_end_margin = 60.0
		node.add_child(mi)


static func _dazu(felder: Dictionary, gras: Dictionary, f: Dictionary, g: Dictionary) -> void:
	## Flächen und Halme einer Uferlinie an die gemeinsamen Felder anhängen, damit beide Ufer ein Netz je Feld bleiben
	for c: Vector2i in f:
		if not felder.has(c):
			felder[c] = f[c]
			continue
		var erster := (felder[c]["p"] as PackedVector3Array).size()
		for k: String in ["p", "n", "c", "u"]:
			felder[c][k].append_array(f[c][k])
		var ix: PackedInt32Array = f[c]["i"]
		for i in ix.size():
			ix[i] += erster
		felder[c]["i"].append_array(ix)
	for c: Vector2i in g:
		if gras.has(c):
			gras[c][0].append_array(g[c][0])
			gras[c][1].append_array(g[c][1])
		else:
			gras[c] = g[c]


## Überstand der Steine über die Uferlinie der Karte je Seite: z, Meter
const VORSTAND: Array[Vector2] = [Vector2(300, 0.0), Vector2(328, 0.0), Vector2(338, 0.6), Vector2(400, 0.6), Vector2(412, 0.25), Vector2(640, 0.25), Vector2(700, 0.65), Vector2(1100, 0.65), Vector2(1180, 1.1), Vector2(2200, 1.1)]
const GLEITE := Vector2(332, 404)        # z-Bereich mit 1,2 m Gefälle, helle Blöcke bis in die Rinne
const PFLASTER := Vector2(738, 799)      # z-Bereich an der Freiberger Straße mit kleinteiligem, bündigem Pflaster beiderseits der Rinne
## Achse der Trennwand am Knick, jeder dritte Punkt aus tools/loebtau/weisseritz/bauten.py
const TRENNWAND: Array[Vector2] = [Vector2(-1746.9, 658.6), Vector2(-1738.3, 649.9), Vector2(-1730.0, 642.1), Vector2(-1722.5, 634.7), Vector2(-1715.3, 626.8),
	Vector2(-1709.6, 617.9), Vector2(-1705.0, 607.6), Vector2(-1701.4, 596.9), Vector2(-1698.9, 586.2), Vector2(-1697.8, 575.5), Vector2(-1697.6, 564.5), Vector2(-1698.7, 555.4)]


static func _berme(t: Terrain, ln: StreamBank.Line, mess: Array, felder: Dictionary, gras: Dictionary) -> void:
	var n := ln.p.size()
	var weit := PackedFloat32Array()
	var teil := PackedFloat32Array()
	var ab := 0
	for i in n:
		# bis zum Fuß der Böschung oder der Mauer; ohne beides bleibt es bei der schmalen Berme
		var d := 3.4
		if not is_nan(ln.foot[i]):
			d = ln.foot[i] + 0.25
		elif ln.wall[i] != INF:
			d = ln.wall[i] - 0.35
		# Am Knick endet die Berme an der Trennwand, die StreamBank nicht kennt
		if ln.p[i].z > 552.0 and ln.p[i].z < 662.0 and ln.o[i].x < 0.0:
			for k in TRENNWAND.size() - 1:
				var hit = Geometry2D.segment_intersects_segment(ln.at(i, 0.0), ln.at(i, 13.0), TRENNWAND[k], TRENNWAND[k + 1])
				if hit != null:
					d = (hit as Vector2).distance_to(ln.at(i, 0.0)) - 0.4
		weit.append(clampf(d, 0.0, 12.5))
		var p := ln.at(i, 2.0)
		if p.y < BETT_Z[0] or p.y > BETT_Z[1]:
			teil.append(-1.0)
			continue
		# nächster Messpunkt: Die Uferlinie läuft stetig, deshalb reicht die Suche in der Nachbarschaft des letzten Treffers
		var best := INF
		var von := 0 if i == 0 or teil[i - 1] < 0.0 else maxi(ab - 4, 0)
		var bis := mess.size() if von == 0 else mini(ab + 5, mess.size())
		for k in range(von, bis):
			var e := Vector2(mess[k][0], mess[k][1]).distance_squared_to(p)
			if e < best:
				best = e
				ab = k
		var a: Array = mess[maxi(ab - 1, 0)]
		var b: Array = mess[mini(ab + 1, mess.size() - 1)]
		# Die Messreihe läuft flussab nach Norden, links liegt also im Westen
		var links := (Vector2(b[0], b[1]) - Vector2(a[0], a[1])).cross(p - Vector2(mess[ab][0], mess[ab][1])) < 0.0
		teil.append(float(mess[ab][2 if links else 3]))
		if absf(p.y - 591.0) > 16.0 and absf(p.y - 2162.0) > 16.0:
			continue
		for g: String in EINLAEUFE:          # vor den Mündungen bleibt ein Streifen Steine ohne Bewuchs
			var weg: Vector2 = ln.at(i, 0.0) - (EINLAEUFE[g] as Vector2)
			if weg.length_squared() < 196.0 and absf(weg.dot(ln.o[i].orthogonal())) < (1.1 if g == "MUEHLE" else 2.4) and weg.dot(ln.o[i]) < 0.0:
				teil[i] = 2.3
	weit = StreamBank._mean(weit, 2)
	var vor := PackedFloat32Array()
	var tauch := PackedFloat32Array()
	for i in n:
		var rin := _rinnenkante(Vector2(ln.p[i].x, ln.p[i].z), ln.o[i])
		vor.append(_vorstand(ln.p[i].z, weit[i]) if is_nan(rin) else rin)
		tauch.append(0.7 if is_nan(rin) else 0.02)
	var hoch: Array[PackedFloat32Array] = []
	for i in n:
		var r := PackedFloat32Array()
		if teil[i] >= 0.0 and weit[i] > 0.8:
			var tan := ln.o[i].orthogonal() * 0.6
			for k in QUER:
				# Im Bett liegt das Raster tiefer als die Steine, dort zählt die Höhe an der Uferlinie
				var q := ln.at(i, maxf(_abstand(weit[i], k, vor[i], tauch[i]), 0.3))
				var y := t.ground_at(q.x, q.y)
				if k > QUER / 2 and ln.wall[i] != INF:          # zur Mauer hin stehen Zacken im Raster, die Fläche muss über ihnen liegen
					y = maxf(y, maxf(t.ground_at(q.x + tan.x, q.y + tan.y), t.ground_at(q.x - tan.x, q.y - tan.y)))
				# An den Widerlagern steigt das Gelände auf Straßenhöhe, dort stäche die Berme durch den Gehweg. Sie bleibt unter dem Boden
				if k > 0 and y > r[0] + 1.2 and _belegt(t, Vector3(q.x, y, q.y)):
					y = r[0] + 1.2
				r.append(y)
		hoch.append(r)
	# Punkte und Normalen einmal je Profil, danach nur noch zusammensetzen: Die Kachel hat knapp 3000 Profile
	var pts: Array[PackedVector3Array] = []
	for i in n:
		var r := PackedVector3Array()
		if not hoch[i].is_empty():
			for k in QUER:
				r.append(_punkt(ln, weit, vor, tauch, hoch, i, k))
		pts.append(r)
	var nor: Array[PackedVector3Array] = []
	for i in n:
		var r := PackedVector3Array()
		if not pts[i].is_empty():
			var v := pts[i] if i == 0 or pts[i - 1].is_empty() else pts[i - 1]
			var w := pts[i] if i == n - 1 or pts[i + 1].is_empty() else pts[i + 1]
			for k in QUER:
				var x := (w[k] - v[k]).cross(pts[i][mini(k + 1, QUER - 1)] - pts[i][maxi(k - 1, 0)])
				r.append((x if x.y > 0.0 else -x).normalized() if x.length_squared() > 1e-9 else Vector3.UP)
		nor.append(r)
	var feld := {}
	var stelle := Vector2i.MAX
	var vorige := -1                     # erster Eckpunkt des vorigen Profils im selben Feld
	for i in n:
		if pts[i].is_empty():
			vorige = -1
			continue
		var c := Vector2i(floori(pts[i][0].x / FELD), floori(pts[i][0].z / FELD))
		if c != stelle and vorige >= 0:
			_verbinden(feld, pts, vorige, _profil(feld, weit, vor, tauch, teil, pts, nor, i), i)      # Streifen bis zur Feldgrenze schließen
			vorige = -1
		if c != stelle or feld.is_empty():
			stelle = c
			if not felder.has(c):
				felder[c] = {"p": PackedVector3Array(), "n": PackedVector3Array(), "c": PackedColorArray(), "u": PackedVector2Array(), "i": PackedInt32Array()}
			feld = felder[c]
		var jetzt := _profil(feld, weit, vor, tauch, teil, pts, nor, i)
		if vorige >= 0:
			_verbinden(feld, pts, vorige, jetzt, i)
		if i > 0 and not pts[i - 1].is_empty():
			_grasfelder(t, gras, pts[i - 1], pts[i], teil[i], weit[i])
		vorige = jetzt


const BOESCHUNG_BIS := 504.0             # südlich davon stehen Ufermauern


static func _boeschung(t: Terrain, ln: StreamBank.Line, felder: Dictionary, gras: Dictionary) -> void:
	## Grüne Decke auf den Böschungen am Kanal und beiderseits der Wernerstraße. Der Boden zeigt über etwa 37 Grad nackte Erde, auf den
	## Fotos sind die Hänge vom Quaderfuß bis zum Rohrgeländer dicht verwachsen
	var n := ln.p.size()
	if minf(ln.p[0].z, ln.p[n - 1].z) > BOESCHUNG_BIS:
		return
	var fuss := _gerade(ln.foot, ln.foot)
	var hoch := _gerade(ln.yf, ln.foot)
	var zuvor := PackedVector3Array()
	for i in range(0, n, 2):
		var z := ln.p[i].z
		var a := maxi(i - 1, 0)
		var b := mini(i + 1, n - 1)
		if z < BETT_Z[0] or z > BOESCHUNG_BIS or is_nan(ln.foot[i]) or is_nan(ln.foot[a]) or is_nan(ln.foot[b]) or ln.yh[i] - ln.yf[i] < 1.8:
			zuvor = PackedVector3Array()
			continue
		var kanal: bool = z < FUSS_Z[1]
		var von := fuss[i] + 0.5 if kanal else ln.foot[i] - 0.3
		var bis := minf(ln.head[i] + 0.5, ln.wall[i] - 0.5)
		var pts := PackedVector3Array()
		for k in QUER:
			var d := von if k == 0 else lerpf(von + 0.15, bis, float(k - 1) / (QUER - 2))
			var q := ln.at(i, d)
			var tan := ln.o[i].orthogonal() * 0.8
			# Zacken des Rasters liegen unter der Decke
			var y := maxf(t.ground_at(q.x, q.y), (t.ground_at(q.x + tan.x, q.y + tan.y) + t.ground_at(q.x - tan.x, q.y - tan.y)) * 0.5)
			y += 0.16 if k > 0 and k < QUER - 1 else -0.25
			if kanal and k > 0:                  # bündig hinter die oberste Quaderreihe
				y = maxf(y, hoch[i] + 1.0)
			pts.append(Vector3(q.x, y, q.y))
		if not zuvor.is_empty() and zuvor[0].distance_to(pts[0]) < 6.0:
			_decke(felder, zuvor, pts)
			_grasfelder(t, gras, zuvor, pts, 0.0, minf((bis - von) * 1.5, 11.0), 0.95, 2)
		zuvor = pts


static func _decke(felder: Dictionary, a: PackedVector3Array, b: PackedVector3Array) -> void:
	## Streifen zwischen zwei Querprofilen, COLOR.b = 1: nur Bewuchs, kein Stein
	var c := Vector2i(floori(a[0].x / FELD), floori(a[0].z / FELD))
	if not felder.has(c):
		felder[c] = {"p": PackedVector3Array(), "n": PackedVector3Array(), "c": PackedColorArray(), "u": PackedVector2Array(), "i": PackedInt32Array()}
	var feld: Dictionary = felder[c]
	var erster := (feld["p"] as PackedVector3Array).size()
	var vorn := (b[4] - a[4]).cross(a[5] - a[4]).y < 0.0
	var f := PackedColorArray()
	var u := PackedVector2Array()
	var nor := PackedVector3Array()
	var ix := PackedInt32Array()
	for k in QUER:
		var x := (b[4] - a[4]).cross(a[mini(k + 1, QUER - 1)] - a[maxi(k - 1, 0)])
		nor.append((x if x.y > 0.0 else -x).normalized())
		f.append(Color(0, 0, 1))
		u.append(Vector2(9, 0))
		if k < QUER - 1:
			var p := erster + k
			var q := p + QUER
			ix.append_array([p, q, q + 1, p, q + 1, p + 1] if vorn else [p, q + 1, q, p, p + 1, q + 1])
	feld["p"].append_array(a)
	feld["p"].append_array(b)
	for e in 2:
		feld["n"].append_array(nor)
		feld["c"].append_array(f)
		feld["u"].append_array(u)
	feld["i"].append_array(ix)


static func _profil(feld: Dictionary, weit: PackedFloat32Array, vor: PackedFloat32Array, tauch: PackedFloat32Array, teil: PackedFloat32Array, pts: Array[PackedVector3Array], nor: Array[PackedVector3Array], i: int) -> int:
	## Eckpunkte eines Querprofils anhängen, zurück kommt die Nummer des ersten
	var erster := (feld["p"] as PackedVector3Array).size()
	feld["p"].append_array(pts[i])
	feld["n"].append_array(nor[i])
	var f := PackedColorArray()
	var z := pts[i][1].z
	var eng := 1.0 if z > PFLASTER.x and z < PFLASTER.y else 0.0
	for k in QUER:
		f.append(Color(_steine(teil[i], z, _abstand(weit[i], k, vor[i], tauch[i]) + vor[i]), eng, 0.0))
	feld["c"].append_array(f)
	var u := PackedVector2Array()
	for k in QUER:
		u.append(Vector2(_abstand(weit[i], k, vor[i], tauch[i]) + vor[i], 0.0))
	feld["u"].append_array(u)
	return erster


static func _steine(teil: float, z: float, d: float) -> float:
	## Sichtbarer Steinanteil im Sommer, d = Abstand zum Wasser. Das Luftbild stammt aus dem Vorfrühling, dort zählt auch dürres Gras als
	## hell. Auf den Fotos vom Mai (2022, 2024) sind die Bermen oberhalb des Kanals grün, blank liegen fast nur die Steine am Wasser
	if z < FUSS_Z[1] or (z > PFLASTER.x and z < PFLASTER.y):
		return maxf(teil, 0.0)
	return maxf(teil, 0.0) * lerpf(1.0, 0.40, smoothstep(0.3, 1.5, d))


static func _verbinden(feld: Dictionary, pts: Array[PackedVector3Array], a: int, b: int, i: int) -> void:
	## Flächen zwischen den Profilen i - 1 (ab Eckpunkt a) und i (ab Eckpunkt b)
	var vorn := (pts[i][1] - pts[i - 1][1]).cross(pts[i - 1][QUER - 2] - pts[i - 1][1]).y < 0.0          # Godot: Vorderseite im Uhrzeigersinn
	var ix := PackedInt32Array()
	for k in QUER - 1:
		if vorn:
			ix.append_array([a + k, b + k, b + k + 1, a + k, b + k + 1, a + k + 1])
		else:
			ix.append_array([a + k, b + k + 1, b + k, a + k, a + k + 1, b + k + 1])
	feld["i"].append_array(ix)


static func _abstand(weite: float, k: int, vor: float, tauch: float) -> float:
	## Querpunkte: Der erste taucht unter den Wasserrand, der letzte in Mauerfuß oder Böschung. vor = Überstand über die Kartenlinie
	return -tauch - vor if k == 0 else lerpf(-vor, weite, float(k - 1) / float(QUER - 2))


static func _vorstand(z: float, weite: float) -> float:
	## Die Kartenfläche ist im Median 9,0 m breit, die Rinne im Luftbild vom Frühjahr 2024 nur 6,9 m (docs/loebtau_weisseritz.md).
	## Die Steine reichen deshalb je Seite ein Stück in die Kartenfläche hinein, sonst wirkt der Fluss zu breit
	var v := 0.0
	for k in VORSTAND.size() - 1:
		var a := VORSTAND[k]
		var b := VORSTAND[k + 1]
		if z >= a.x and z <= b.x:
			v = lerpf(a.y, b.y, (z - a.x) / (b.x - a.x))
	# Raue Gleite nördlich der Wernerstraße: Etwa alle 7 m ragt eine Blockreihe in die Rinne
	if z > GLEITE.x and z < GLEITE.y:
		v += 0.75 * pow(maxf(cos(z * TAU / 7.0 + sin(z * 0.31)), 0.0), 5.0)
	return v * smoothstep(0.8, 2.2, weite)


static func _punkt(ln: StreamBank.Line, weit: PackedFloat32Array, vor: PackedFloat32Array, tauch: PackedFloat32Array, hoch: Array[PackedFloat32Array], i: int, k: int) -> Vector3:
	var d := _abstand(weit[i], k, vor[i], tauch[i])
	var q := ln.at(i, d)
	var y := 0.0
	var c := 0
	for e in 3:
		var r: PackedFloat32Array = hoch[clampi(i + e - 1, 0, hoch.size() - 1)]
		if not r.is_empty():
			y += r[k]
			c += 1
	y = maxf(y / c, hoch[i][k]) + 0.07 - 0.08 * maxf(0.3 - d, 0.0)
	# Steine liegen nie ganz eben
	y += 0.05 * sin(q.x * 2.7 + sin(q.y * 1.9) * 2.0) * sin(q.y * 2.3 + q.x)
	if k == 0:
		y -= 0.60
	elif k == QUER - 1:
		y -= 0.12
	return Vector3(q.x, y, q.y)


static func _gleite(node: Node3D, t: Terrain, lines: Array) -> void:
	## Raue Gleite nördlich der Wernerstraße: Das Wasser fällt auf 70 m um 1,2 m zwischen hellen Blöcken (Luftbild 2024, DOM1). Lage der
	## einzelnen Blöcke frei gewählt, Riegel etwa alle 7 m wie die Zacken der Bermen
	var rnd := RandomNumberGenerator.new()
	rnd.seed = 2114
	var steine: Array = [[], [], []]
	for ln: StreamBank.Line in lines:
		for i in ln.p.size() - 1:
			var z := ln.p[i].z
			if z < GLEITE.x or z > GLEITE.y or ln.o[i].x > 0.0:          # vom Westufer aus quer durch die Rinne
				continue
			var riegel := cos(z * TAU / 7.0 + sin(z * 0.31)) > 0.55
			var d := 0.8
			while d < 6.8:
				d += rnd.randf_range(0.75, 1.35)
				if rnd.randf() > (0.72 if riegel else 0.10):
					continue
				var q := ln.at(i, -d) + ln.o[i].orthogonal() * rnd.randf_range(-0.6, 0.6)
				var lang := lerpf(0.45, 1.15, pow(rnd.randf(), 1.4))
				var b := Basis.from_euler(Vector3(rnd.randf_range(-0.2, 0.2), rnd.randf() * TAU, rnd.randf_range(-0.15, 0.15)))
				b = b * Basis.from_scale(Vector3(lang * 0.58, lang * rnd.randf_range(0.26, 0.40), lang * rnd.randf_range(0.36, 0.52)))
				steine[rnd.randi() % 3].append(Transform3D(b, Vector3(q.x, t.ground_at(q.x, q.y) + rnd.randf_range(0.0, 0.10), q.y)))
	for k in 3:
		if steine[k].is_empty():
			continue
		var mm := MultiMesh.new()
		mm.mesh = RiverBank.block(k)
		RenderUtil.fill_multimesh(mm, steine[k])
		var mi := MultiMeshInstance3D.new()
		mi.name = "Gleite"
		mi.multimesh = mm
		mi.material_override = RiverBank.stream_material()
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		mi.visibility_range_end = 320.0
		mi.visibility_range_end_margin = 30.0
		node.add_child(mi)


# --- Ufergras ----------------------------------------------------------------------------------------------------------

const GRAS_FELD := 32.0                  # Netze je Feld
const GRAS_WEIT := 150.0                 # ab hier zeigt nur noch die Fläche der Berme das Grün
const GRAS_KARTEN := 18                  # Halmkarten je Teilfläche von etwa 1,5 x 1,5 m


static func _grasfelder(t: Terrain, gras: Dictionary, a: PackedVector3Array, b: PackedVector3Array, teil: float, weit: float, fest := -1.0, laengs := 1) -> void:
	## Teilflächen der Berme zwischen zwei Profilen. Jede wird eine Instanz des Halmnetzes, das sich der Neigung der Fläche anpasst
	var z := a[1].z
	if z > PFLASTER.x - 3.0 and z < PFLASTER.y + 3.0:
		return
	# Dichte aus dem Steinanteil: 2024 trägt die Berme fast durchgehend Rohrglanzgras und Stauden, im Kanal nur einzelne Horste
	var dicht := clampf(1.25 - 0.55 * teil, 0.0, 1.0) if z > FUSS_Z[1] else 0.42 - 0.35 * teil
	if fest >= 0.0:
		dicht = fest
	if dicht < 0.08:
		return
	var n := maxi(roundi(weit / 1.6), 1)
	var c := Vector2i(floori(a[1].x / GRAS_FELD), floori(z / GRAS_FELD))
	if not gras.has(c):
		gras[c] = [[], []]
	for j in n:
		var k0 := 1 + roundi(float(QUER - 2) * j / n)
		var k1 := mini(maxi(1 + roundi(float(QUER - 2) * (j + 1) / n), k0 + 1), QUER - 1)
		for e in laengs:
			var o := a[k0].lerp(b[k0], float(e) / laengs)
			var x := Transform3D(Basis((b[k0] - a[k0]) / laengs, Vector3.UP, a[k1] - a[k0]), o)
			if _belegt(t, o) or _belegt(t, x * Vector3(0.5, 0.0, 0.5)) or _belegt(t, x * Vector3(1.0, 0.0, 1.0)):
				continue
			gras[c][0].append(x)
			gras[c][1].append(Color(dicht, fposmod(o.x * 7.31 + o.z * 3.17, 1.0), weit * j / n, 0.0))


static func _belegt(t: Terrain, p: Vector3) -> bool:
	## Auf Fahrbahn, Gehweg und Gleis wächst nichts, unter den Brücken auch nicht: Die Maske zeigt dort die Straße auf dem Deck
	var m := t.mask_at(p.x, p.z)
	return m.r + m.g + m.b + m.a > 0.3


static func _ufergras(node: Node3D, gras: Dictionary) -> void:
	if gras.is_empty():
		return
	var mat := TexLib.get_shared("loebtau_ufergras")
	if mat == null:
		var sm := ShaderMaterial.new()
		sm.shader = load("res://shaders/loebtau_ufergras.gdshader")
		sm.set_shader_parameter("grass_col", TreeModels.tex("veg_grass_col"))
		sm.set_shader_parameter("weit", GRAS_WEIT)
		mat = TexLib.shared_material("loebtau_ufergras", sm)
	var netz := _halmnetz()
	for c: Vector2i in gras:
		var mm := MultiMesh.new()
		mm.use_custom_data = true
		mm.mesh = netz
		RenderUtil.fill_multimesh(mm, gras[c][0], Transform3D.IDENTITY, [], gras[c][1])
		var mi := MultiMeshInstance3D.new()
		mi.name = "Ufergras"
		mi.multimesh = mm
		mi.material_override = mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		mi.visibility_range_end = GRAS_WEIT + GRAS_FELD
		node.add_child(mi)


static func _halmnetz() -> ArrayMesh:
	## Karten einer Teilfläche: UV Ecke der Karte, UV2 Fußpunkt (0 bis 1 längs und quer), COLOR Rang, Zufall, Drehung. Die Ecken setzt
	## der Shader, VERTEX dient nur der Hülle
	var rnd := RandomNumberGenerator.new()
	rnd.seed = 1937
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in GRAS_KARTEN:
		# gleichmäßig verteilte Fußpunkte (R2-Folge), damit keine Karte auf der anderen steht
		var ort := Vector2(fposmod(0.5 + 0.7548777 * i, 1.0), fposmod(0.5 + 0.5698403 * i, 1.0))
		st.set_color(Color((i + 0.5) / GRAS_KARTEN, rnd.randf(), rnd.randf()))
		st.set_uv2(ort)
		st.set_normal(Vector3.UP)
		for e: Vector2 in [Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 1), Vector2(1, 0), Vector2(0, 0)]:
			st.set_uv(e)
			st.add_vertex(Vector3(ort.x, 1.0 - e.y, ort.y))
	var netz := st.commit()
	Ladetakt.menge(Ladetakt.NETZ * 2)
	netz.custom_aabb = AABB(Vector3(-0.5, -0.2, -0.5), Vector3(2.0, 1.8, 2.0))
	return netz


# --- Ufermauern --------------------------------------------------------------------------------------------------------

## Mauerwerk je Strecke: Ufer (-1 = West, 1 = Ost), z von, z bis, Stoff. alt = rötlicher Bruchstein, neu = grauer Bruchstein mit
## hellen Fugen, quader = heller Sandstein, beton = glatter Beton, bild = bemalter Beton. Belege im Datenblatt
const MAUERN: Array[Array] = [
	[-1, 736.0, 1738.0, "alt"], [-1, 1746.0, 2173.0, "alt"], [1, 1056.0, 1741.0, "alt"], [1, 1754.0, 2188.0, "alt"],
	[1, 830.0, 1055.5, "neu"], [1, 754.0, 795.0, "quader"], [1, 795.0, 826.5, "bild"], [1, 526.0, 722.0, "beton"],
]
## Stützmauern, die zu weit vom Wasser stehen, um für StreamBank Ufermauern zu sein: Feld (x, z, Breite, Tiefe) und Stoff
const MAUERN_WEIT: Array[Array] = [[Rect2(-1727.0, 485.0, 12.0, 75.0), "quader"]]          # Westseite nördlich der Löbtauer Straße
## Die flussseitige Mauer der Rampe liegt zwischen denselben Höhen wie die bemalte Wand, aber dichter am Wasser
const RAMPE := [Vector2(-1808.8, 804.8), Vector2(-1816.3, 827.6), Vector2(-1817.6, 834.0)]


static func _ufer(p: Vector2, mess: Array) -> float:
	## -1 = Westufer, 1 = Ostufer. Die Messreihe läuft flussab nach Norden
	var best := INF
	var ab := 0
	for k in mess.size():
		var e := Vector2(mess[k][0], mess[k][1]).distance_squared_to(p)
		if e < best:
			best = e
			ab = k
	var a: Array = mess[maxi(ab - 1, 0)]
	var b: Array = mess[mini(ab + 1, mess.size() - 1)]
	return -1.0 if (Vector2(b[0], b[1]) - Vector2(a[0], a[1])).cross(p - Vector2(mess[ab][0], mess[ab][1])) < 0.0 else 1.0


static func _an_rampe(p: Vector2) -> bool:
	for i in RAMPE.size() - 1:
		if Geometry2D.get_closest_point_to_segment(p, RAMPE[i], RAMPE[i + 1]).distance_to(p) < 1.2:
			return true
	return false


static func _mauerstoff(p: Vector2, seite: float) -> String:
	if seite > 0.0 and _an_rampe(p):
		return "beton"
	for m: Array in MAUERN:
		if float(m[0]) == seite and p.y >= m[1] and p.y <= m[2]:
			return m[3]
	return ""


static func _ufer_melden(tile: Tile) -> void:
	## Bewuchs und Steinsatz, die StreamBank hier baut, an die Fotos anpassen: Kanal mit dicht verwachsener Böschung über den
	## Quaderreihen (Blick von der Fröbelstraße), oberhalb Bermen mit hohem Gras und Stauden zwischen den Steinplatten (2024)
	if tile.key != KACHEL and tile.key != "408_5656":
		return
	if not tile.city.has("ufer"):
		tile.city["ufer"] = {}
	var ufer: Dictionary = tile.city["ufer"]
	ufer["abschnitte"] = (ufer.get("abschnitte", []) as Array) + [
		{"feld": [-1900.0, FUSS_Z[0], -1700.0, FUSS_Z[1]], "steinsatz": 0.0, "bloecke": 1.6, "straeucher": 0.055, "kraeuter": 0.30},
		{"feld": [-1800.0, FUSS_Z[1], -1680.0, 412.0], "steinsatz": 0.0, "straeucher": 0.025, "kraeuter": 0.28},
		{"feld": [-2060.0, 412.0, -1640.0, 2200.0], "steinsatz": 0.0, "bloecke": 1.3, "straeucher": 0.020, "kraeuter": 0.40},
	]


static func _baeume_ans_ufer(tile: Tile) -> void:
	## Der Laserscan setzt Bäume an die Spitze ihrer Krone. Kronen, die über die Ufermauer ragen, stünden so mitten im Bett: Die
	## Stämme rücken hinter die Mauer zurück, die Krone hängt dann wie im Luftbild über. Am offenen Kanal entfallen sie in der Rinne
	if tile.key != KACHEL or not FileAccess.file_exists(BETT):
		return
	var mess: Array = JSON.parse_string(FileAccess.get_file_as_string(BETT))
	var segs: Array[PackedVector2Array] = []
	for b: Dictionary in tile.city.get("barriers", []):
		if b["kind"] != "retaining_wall" or b.get("bridge", false):
			continue
		for i in (b["pts"] as Array).size() - 1:
			var a := Vector2(b["pts"][i][0], b["pts"][i][1])
			if a.x > -2060.0 and a.x < -1640.0:
				segs.append(PackedVector2Array([a, Vector2(b["pts"][i + 1][0], b["pts"][i + 1][1])]))
	# Abschnitte der Mittellinie je 8 m-Feld, sonst liefen einige tausend Bäume gegen alle Messpunkte
	var netz := {}
	for k in mess.size() - 1:
		var m := (Vector2(mess[k][0], mess[k][1]) + Vector2(mess[k + 1][0], mess[k + 1][1])) * 0.5
		for e in 25:
			var c := Vector2i(floori(m.x / 8.0) + e % 5 - 2, floori(m.y / 8.0) + e / 5 - 2)
			if not netz.has(c):
				netz[c] = PackedInt32Array()
			netz[c].append(k)
	var weg := []
	for t: Array in tile.city.get("trees", []):
		var p := Vector2(t[0], t[1])
		var nah := INF
		var fuss := Vector2.ZERO
		for k: int in netz.get(Vector2i(floori(p.x / 8.0), floori(p.y / 8.0)), PackedInt32Array()):
			var a := Vector2(mess[k][0], mess[k][1])
			var q := Geometry2D.get_closest_point_to_segment(p, a, Vector2(mess[k + 1][0], mess[k + 1][1]))
			if q.distance_to(p) < nah:
				nah = q.distance_to(p)
				fuss = q
		if nah > 14.0 or nah < 0.05:
			continue
		var aus := (p - fuss) / nah
		var wand := INF
		for s in segs:
			if s[0].distance_squared_to(fuss) > 1600.0 and s[1].distance_squared_to(fuss) > 1600.0:
				continue
			var hit = Geometry2D.segment_intersects_segment(fuss, fuss + aus * 20.0, s[0], s[1])
			if hit != null:
				wand = minf(wand, (hit as Vector2).distance_to(fuss))
		if wand == INF:
			if nah < 7.0:
				weg.append(t)
		elif nah < wand + 0.8:
			p = fuss + aus * (wand + 1.4)
			t[0] = p.x
			t[1] = p.y
	for t: Array in weg:
		(tile.city["trees"] as Array).erase(t)


static func _mauern_melden(tile: Tile) -> void:
	## Ufermauern mit belegtem Mauerwerk baut dieses Skript selbst: StreamBank vermisst sie nur noch (Schlüssel "modell")
	if tile.key != KACHEL or not FileAccess.file_exists(BETT):
		return
	var mess: Array = JSON.parse_string(FileAccess.get_file_as_string(BETT))
	var nah := Rect2(-2060, 520, 420, 1690)
	for b: Dictionary in tile.city.get("barriers", []):
		if b["kind"] != "retaining_wall" or b.get("bridge", false):
			continue
		for m: Array in MAUERN_WEIT:
			if (b["pts"] as Array).all(func(q: Array) -> bool: return (m[0] as Rect2).has_point(Vector2(q[0], q[1]))):
				b["_ufer"] = true                            # walls.gd lässt sie aus
				b["_stoff"] = m[1]
		if b.has("_stoff"):
			continue
		var zahl := 0
		for q: Array in b["pts"]:
			var p := Vector2(q[0], q[1])
			if nah.has_point(p):
				zahl += 1 if _mauerstoff(p, _ufer(p, mess)) != "" else 0
		if zahl * 2 > (b["pts"] as Array).size():
			b["modell"] = true


## Kronen, die das Höhenraster eindellt: Ufer (-1 = West, 1 = Ost), z und Höhe am Anfang, z und Höhe am Ende. Dort ist die Böschung hinter
## der Mauer im Raster verschliffen, das Oberflächenmodell zeigt nur Baumkronen. Angenommen ist ein gerader Verlauf zwischen den
## ungestörten Nachbarwerten
const KRONEN: Array[Array] = [
	[-1, 858.0, 12.1, 926.0, 9.5], [-1, 1183.0, 9.1, 1210.0, 9.2], [-1, 1298.0, 10.1, 1320.0, 10.2], [-1, 1642.0, 13.5, 1674.0, 13.7],
	[1, 684.0, 7.0, 698.0, 7.2], [1, 1588.0, 12.6, 1612.0, 12.6],
	[1, 792.5, 7.95, 826.5, 7.0],            # bemalte Wand südlich der Freiberger Straße, Krone laut Oberflächenmodell
]


static func _kronen(tile: Tile) -> void:
	for w: StreamBank.Wall in StreamBank.survey(tile.terrain, tile.city)["walls"]:
		if w.get("own") != true:
			continue
		for i in w.p.size():
			for k: Array in KRONEN:
				# die Mauernormale zeigt zum Wasser, am Westufer also nach Osten
				if w.p[i].z > k[1] and w.p[i].z < k[3] and signf(w.n[i].x) != float(k[0]) and not _an_rampe(Vector2(w.p[i].x, w.p[i].z)):
					w.toe[i] = maxf(w.toe[i], 0.42)          # erst ab 0,4 m legt StreamBank einen Bodenstreifen hinter die Mauer
					w.high[i] = maxf(lerpf(k[2], k[4], (w.p[i].z - float(k[1])) / (float(k[3]) - float(k[1]))), w.low[i] + 0.45)


static func _unter_dem_deck(tile: Tile) -> void:
	## Die Brücke an der Löbtauer Straße ist ein Modell der Reihe bruecken, ihr Deck fehlt in der Bodenmaske. StreamBank hielte die
	## Mauerenden darunter für frei und führte Abdeckplatte und Rasenstreifen durch den Gehweg
	const DATEI := "res://assets/models/bruecken/loebtauer_strasse.json"
	const DECK := Rect2(-35.0, -8.9, 70.0, 17.8)          # längs und quer bis zur Außenkante der Brüstung
	if not FileAccess.file_exists(DATEI):
		return
	var meta = JSON.parse_string(FileAccess.get_file_as_string(DATEI))
	if not meta is Dictionary:
		return
	var inv := ElbBridges._frame(meta).affine_inverse()
	for w: StreamBank.Wall in StreamBank.survey(tile.terrain, tile.city)["walls"]:
		for i in w.p.size():
			var v := inv * Vector3(w.p[i].x, 0.0, w.p[i].z)
			if DECK.has_point(Vector2(-v.z, v.x)):
				w.under[i] = 1


static func _fuss(tile: Tile) -> void:
	## StreamBank glättet den Mauerfuß über einige Meter. An Mauerenden neben Widerlagern liegt er dadurch bis 1 m zu hoch. Die Mauerfläche
	## beginnt 0,7 m unter low und muss den tiefsten Boden der ersten 2 m davor erreichen
	for w: StreamBank.Wall in StreamBank.survey(tile.terrain, tile.city)["walls"]:
		for i in w.p.size():
			var tief := INF
			for k in 9:
				var d := w.toe[i] + 0.05 + 0.25 * k
				tief = minf(tief, tile.terrain.height_at(w.p[i].x + w.n[i].x * d, w.p[i].z + w.n[i].y * d))
			if w.low[i] - 0.7 > tief:
				w.low[i] = tief + 0.5


static func _mauern(node: Node3D, tile: Tile) -> void:
	## Form und Kollision wie bei StreamBank, nur das Mauerwerk wechselt je Strecke
	var mess: Array = JSON.parse_string(FileAccess.get_file_as_string(BETT))
	var pens := {}
	var cells := {}
	var body := StaticBody3D.new()
	body.name = "Ufermauern"
	body.set_meta("kind", "wall")
	for w: StreamBank.Wall in StreamBank.survey(tile.terrain, tile.city)["walls"]:
		if w.get("own") != true:
			continue
		var mitte := w.p[w.p.size() / 2]
		var seite := _ufer(Vector2(mitte.x, mitte.z), mess)
		var von := 0
		var stoff := ""
		for i in w.p.size():
			var s := _mauerstoff(Vector2(w.p[i].x, w.p[i].z), seite)
			if s == "":
				s = "alt" if stoff == "" else stoff
			if i > 0 and (s != stoff or i == w.p.size() - 1):
				var teil := _teil(w, von, i)
				if not pens.has(stoff):
					pens[stoff] = {}
				StreamBank._wall(pens[stoff], cells, tile.terrain, teil)
				StreamBank._solid(body, teil)
				von = i
			stoff = s
	for b: Dictionary in tile.city.get("barriers", []):
		if not b.has("_stoff"):
			continue
		var gitter := {}                                     # die Mauer gilt sich selbst als Ufer, so vermisst StreamBank sie trotzdem
		for q in RiverBank._resample(PackedVector3Array((b["pts"] as Array).map(func(q: Array) -> Vector3: return Vector3(q[0], 0, q[1]))), 2.0):
			var c := Vector2i(floori(q.x / 8.0), floori(q.z / 8.0))
			if not gitter.has(c):
				gitter[c] = []
			gitter[c].append(Vector2(q.x, q.z))
		var w := StreamBank._survey_wall(tile.terrain, tile.city, b["pts"], gitter)
		if w == null:
			continue
		if not pens.has(b["_stoff"]):
			pens[b["_stoff"]] = {}
		StreamBank._wall(pens[b["_stoff"]], cells, tile.terrain, w)
		StreamBank._solid(body, w)
	if pens.is_empty():
		body.free()
		return
	node.add_child(body)
	for s: String in pens:
		BridgePen.flush(pens[s], node, _mauerwerk(s), 1600.0)
	for c: Vector2i in cells:
		var netz := _ohne_fuss((cells[c] as SurfaceTool).commit_to_arrays())
		if netz == null:
			continue
		var mi := MeshInstance3D.new()
		mi.mesh = netz
		mi.material_override = StreamBank._material()
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.visibility_range_end = 700.0
		mi.visibility_range_end_margin = 60.0
		node.add_child(mi)


static func _ohne_fuss(a: Array) -> ArrayMesh:
	## StreamBank setzt vor jede Mauer einen Steinsatz (UV2.y = 9). Auf den Fotos aus Löbtau reicht das Gras bis an die Mauer, es bleibt nur
	## der Bodenstreifen hinter der Krone
	var p: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var u: PackedVector2Array = a[Mesh.ARRAY_TEX_UV2]
	var ix := PackedInt32Array()
	if a[Mesh.ARRAY_INDEX] != null:
		ix = a[Mesh.ARRAY_INDEX]
	else:
		ix.resize(p.size())
		for i in p.size():
			ix[i] = i
	var neu := PackedInt32Array()
	for i in range(0, ix.size(), 3):
		if u[ix[i]].y < 5.0:
			neu.append_array(ix.slice(i, i + 3))
	if neu.is_empty():
		return null
	a[Mesh.ARRAY_INDEX] = neu
	var netz := ArrayMesh.new()
	netz.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	Ladetakt.netz(a)
	return netz


static func _teil(w: StreamBank.Wall, a: int, b: int) -> StreamBank.Wall:
	## Abschnitt einer vermessenen Mauer, beide Enden eingeschlossen. Felder von 3 m statt 1,5 m halbieren die Bauzeit, die Werte sind
	## über mehr als 3 m geglättet
	var t := StreamBank.Wall.new()
	var i := a
	while true:
		t.p.append(w.p[i])
		t.n.append(w.n[i])
		t.low.append(w.low[i])
		t.high.append(w.high[i])
		t.toe.append(w.toe[i])
		t.under.append(w.under[i])
		if i == b:
			break
		# vor und hinter Brücken im alten Abstand, dort springt die Oberkante
		var k := mini(i + 2, b)
		i = k if w.under[i] + w.under[i + 1] + w.under[k] == 0 else i + 1
	return t


static func _mauerwerk(stoff: String) -> Material:
	match stoff:
		"quader":
			return Bau._eigen("quader_hell")
		"beton":
			return Bau._eigen("trennwand")
		"bild":
			var m := TexLib.get_shared("loebtau_wandbild")
			if m != null:
				return m
			var sm := ShaderMaterial.new()
			sm.shader = load("res://shaders/loebtau_wandbild.gdshader")
			return TexLib.shared_material("loebtau_wandbild", sm)
	return bruchstein(1.0 if stoff == "alt" else 0.0)


## Geländer auf den Mauerkronen: Ufer (-1 = West, 1 = Ost), z von, z bis, Farbe, auf Wunsch "rohr" statt der Stäbe. Nur Strecken, die ein Foto oder das Luftbild zeigt
const GELAENDER: Array[Array] = [
	[-1, 1757.0, 2172.0, "#6d7273"], [1, 1998.0, 2172.0, "#6d7273"], [-1, 1700.0, 1743.0, "#3e4142"], [1, 1206.0, 1300.0, "#35383a"],
	[1, 556.0, 700.0, "#a9aeae"], [1, 754.0, 834.0, "#9a9f9f", "rohr"],
]
const ROHR_Z := [-32.0, 406.0]           # Rohrgeländer oben an der Böschung, beide Seiten
const ROHR_FREI: Array[Vector2] = [Vector2(311, 341)]                                                     # Rohrbrücke mit Kammern


static func _ufergelaender(node: Node3D, tile: Tile, lines: Array) -> void:
	var ps := load("res://assets/models/loebtau/weisseritz/ufergelaender.glb") as PackedScene
	if ps == null:
		return
	var netze := {}
	var root := ps.instantiate()
	for n in root.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		if mi.mesh != null:
			netze["rohr" if String(mi.name).begins_with("ROHR") else ("fern" if String(mi.name).contains("fern") else "nah")] = mi.mesh
	root.free()
	for g: Array in GELAENDER:
		var xfs: Array[Transform3D] = []
		var rohrfeld: bool = g.size() > 4
		var lang := 2.5 if rohrfeld else 2.0
		for w: StreamBank.Wall in StreamBank.survey(tile.terrain, tile.city)["walls"]:
			# zusammenhängende Kronenstücke sammeln, danach lückenlos in gleiche Felder teilen
			var zug := PackedVector3Array()
			var land := Vector3.ZERO
			for i in w.p.size() + 1:
				var q := _krone(w, i) if i < w.p.size() else Vector3.ZERO
				if i < w.p.size() and q.z >= g[1] and q.z <= g[2] and signf(w.n[i].x) != float(g[0]) and w.under[i] == 0:
					zug.append(q)
					land -= Vector3(w.n[i].x, 0, w.n[i].y)
					continue
				_felder(zug, land, lang, 0.2 if rohrfeld else 0.0, xfs)
				zug.clear()
				land = Vector3.ZERO
		if rohrfeld:
			_reihe(node, xfs, netze["rohr"], Bau._eigen("rohrgelaender"), 0.0, 320.0)
			continue
		var e2 := {"file": "ws_ufer_%s" % g[3], "rail": g[3], "field": 2.0}
		_reihe(node, xfs, netze["nah"], ElbBridges.material("gelaender", e2), 0.0, ElbBridges.RAIL_NEAR)
		_reihe(node, xfs, netze["fern"], ElbBridges.material("gelaender_fern", e2), ElbBridges.RAIL_NEAR, 700.0)
	var rohr: Array[Transform3D] = []
	for ln: StreamBank.Line in lines:
		var vor := Vector3.INF
		for i in ln.p.size():
			var z := ln.p[i].z
			var frei := z < ROHR_Z[0] or z > ROHR_Z[1] or is_nan(ln.head[i])
			for f in ROHR_FREI:
				frei = frei or (z > f.x and z < f.y)
			if frei:
				vor = Vector3.INF
				continue
			var q := ln.at(i, ln.head[i] + 0.9)
			var p := Vector3(q.x, tile.terrain.ground_at(q.x, q.y), q.y)
			if vor == Vector3.INF:
				vor = p
				continue
			var d := p - vor
			if d.length() < 2.3:
				continue
			if absf(d.y) < 0.8 and d.length() < 4.5:
				rohr.append(Transform3D(Basis(Vector3(-d.z, 0, d.x).normalized(), Vector3.UP, -d / 2.5), vor))
			vor = p
	_reihe(node, rohr, netze["rohr"], Bau._eigen("rohrgelaender"), 0.0, 320.0)


static func _felder(zug: PackedVector3Array, land: Vector3, lang: float, zurueck: float, xfs: Array[Transform3D]) -> void:
	## Geländerfelder ohne Lücke entlang einer Mauerkrone, dafür je Strecke um wenige Prozent gestreckt oder gestaucht. land: Summe der
	## Richtungen zur Landseite, das Modell setzt die Stäbe 20 cm dorthin
	var s := PackedFloat32Array([0.0])
	for i in range(1, zug.size()):
		s.append(s[i - 1] + zug[i].distance_to(zug[i - 1]))
	var ganz := s[s.size() - 1]
	if ganz < 1.2:
		return
	var n := maxi(roundi(ganz / lang), 1)
	var k := 0
	var a := zug[0]
	for i in n:
		var soll := ganz * (i + 1) / n
		while k < zug.size() - 2 and s[k + 1] < soll:
			k += 1
		var e := zug[k].lerp(zug[k + 1], clampf((soll - s[k]) / maxf(s[k + 1] - s[k], 0.001), 0.0, 1.0))
		var von := a
		var d := e - a
		var quer := Vector3(-d.z, 0, d.x).normalized()
		if quer.dot(land) < 0.0:
			von = e
			d = -d
			quer = -quer
		xfs.append(Transform3D(Basis(quer, Vector3.UP, -d / lang), von + quer * zurueck))
		a = e


static func _krone(w: StreamBank.Wall, i: int) -> Vector3:
	## Punkt auf der Abdeckplatte (stream_bank.gd: von 45 cm hinter bis 5 cm vor der Mauerflucht), 20 cm davor, denn so weit setzt das
	## Feld seine Stäbe nach innen
	var d := w.toe[i] - 0.08
	return Vector3(w.p[i].x + w.n[i].x * d, w.high[i] + 0.25, w.p[i].z + w.n[i].y * d)


static func _reihe(node: Node3D, xfs: Array[Transform3D], mesh: Mesh, mat: Material, von: float, bis: float) -> void:
	var felder := {}
	for x in xfs:
		var c := Vector2i(floori(x.origin.x / FELD), floori(x.origin.z / FELD))
		if not felder.has(c):
			felder[c] = []
		felder[c].append(x)
	for c: Vector2i in felder:
		var mm := MultiMesh.new()
		mm.mesh = mesh
		RenderUtil.fill_multimesh(mm, felder[c])
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.material_override = mat
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		mi.lod_bias = 20.0
		mi.visibility_range_begin = von
		mi.visibility_range_end = bis
		if von > 0.0:
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.add_child(mi)


## Mündungen in den Ufermauern: Netzgruppe in einlaeufe.glb, Ort (Station der Flussachse, Ostufer) laut Luftbild
const EINLAEUFE := {"MUEHLE": Vector2(-1988.6, 2162.3), "KNICK": Vector2(-1684.0, 591.0)}


static func _einlaeufe(node: Node3D, tile: Tile) -> void:
	var ps := load("res://assets/models/loebtau/weisseritz/einlaeufe.glb") as PackedScene
	if ps == null:
		return
	var walls: Array = StreamBank.survey(tile.terrain, tile.city)["walls"]
	var root := ps.instantiate()
	for g: String in EINLAEUFE:
		var ort: Vector2 = EINLAEUFE[g]
		if not tile.terrain.contains(ort.x, ort.y):          # die Nachbarkachel im Norden hat auch Ufer, aber keine Mündung
			continue
		var best := 8.0
		var wand: StreamBank.Wall = null
		var k := 0
		for w: StreamBank.Wall in walls:
			for i in w.p.size():
				var d := Vector2(w.p[i].x, w.p[i].z).distance_to(ort)
				if d < best and w.n[i].x < 0.0:               # Ostufer: Das Wasser liegt im Westen
					best = d
					wand = w
					k = i
		if wand == null:
			print("Weißeritz: keine Mauer für den Einlauf ", g)
			continue
		var n := Vector3(wand.n[k].x, 0, wand.n[k].y).normalized()
		var q := Vector3(wand.p[k].x, wand.low[k], wand.p[k].z) + n * wand.toe[k]
		var xf := Transform3D(Basis(n, Vector3.UP, Vector3(-n.z, 0, n.x)), q)
		for m in root.find_children(g + "_*", "MeshInstance3D", true, false):
			var mi := m as MeshInstance3D
			var o := MeshInstance3D.new()
			o.mesh = mi.mesh
			o.transform = xf * mi.transform
			o.material_override = _netzstoff(mi)
			o.visibility_range_end = 500.0
			o.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			node.add_child(o)
	root.free()


static func _netzstoff(mi: MeshInstance3D) -> Material:
	var name := ElbBridges._mat_name(mi)
	var m := Bau._eigen(name)
	return m if m != null else ElbBridges.material(name, {"file": "", "rail": "#6d7273", "field": 2.0})


static func bruchstein(rot := 1.0) -> Material:
	## Rötliches Bruchsteinmauerwerk der Ufermauern, Bauteilkoordinaten wie BridgeMasonry
	var key := "loebtau_bruchstein%.2f" % rot
	var m := TexLib.get_shared(key)
	if m != null:
		return m
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/loebtau_bruchstein.gdshader")
	sm.set_shader_parameter("face_albedo", TexLib.texture("stone_face", "albedo"))
	sm.set_shader_parameter("face_normal", TexLib.texture("stone_face", "normal"))
	sm.set_shader_parameter("rot", rot)
	return TexLib.shared_material(key, sm)


const FUSS_Z := [-32.0, 254.0]           # Kanal am Emerich-Ambros-Ufer: Quaderreihen am Böschungsfuß, beide Seiten


static func _gerade(v: PackedFloat32Array, gilt: PackedFloat32Array) -> PackedFloat32Array:
	## Mittel über 9 m beiderseits, nur aus Profilen mit Böschung: Die Quaderreihen laufen schnurgerade, der Fuß im Raster nicht
	var out := v.duplicate()
	for i in v.size():
		if is_nan(gilt[i]):
			continue
		var sum := 0.0
		var c := 0
		for k in range(maxi(i - 6, 0), mini(i + 7, v.size())):
			if not is_nan(gilt[k]):
				sum += v[k]
				c += 1
		out[i] = sum / c
	return out


static func _quaderfuss(node: Node3D, lines: Array) -> void:
	## Vier abgetreppte Reihen behauener Quader am Fuß der Grasböschung (Fotos 2020, im Luftbild ein heller Streifen von knapp 1 m)
	var rnd := RandomNumberGenerator.new()
	rnd.seed = 408
	var felder := {}
	for ln: StreamBank.Line in lines:
		var fuss := _gerade(ln.foot, ln.foot)
		var hoch := _gerade(ln.yf, ln.foot)
		for reihe in 4:
			var i := 0
			var s := 0.5 * reihe
			while s < ln.s[ln.s.size() - 1] - 1.0:
				var lang := rnd.randf_range(0.75, 1.25)
				var m := s + lang * 0.5
				s += lang + 0.012
				while i < ln.s.size() - 2 and ln.s[i + 1] < m:
					i += 1
				var z := ln.p[i].z
				if z < FUSS_Z[0] or z > FUSS_Z[1] or is_nan(fuss[i]) or is_nan(fuss[i + 1]) or is_nan(hoch[i]) or is_nan(hoch[i + 1]):
					continue
				var f := clampf((m - ln.s[i]) / maxf(ln.s[i + 1] - ln.s[i], 0.01), 0.0, 1.0)
				var d := lerpf(fuss[i], fuss[i + 1], f) - 0.05 + reihe * 0.17 + rnd.randf_range(-0.035, 0.035)
				var q := ln.at(i, d).lerp(ln.at(i + 1, d), f)
				var y := lerpf(hoch[i], hoch[i + 1], f) + 0.02 + reihe * 0.30 + rnd.randf_range(-0.02, 0.02)
				var r := (ln.at(i + 1, d) - ln.at(i, d)).normalized()
				var b := Basis(Vector3(r.x, 0, r.y), Vector3.UP, Vector3(-r.y, 0, r.x)) * Basis.from_scale(Vector3(lang, 0.34, 0.46))
				var c := Vector2i(floori(q.x / FELD), floori(q.y / FELD))
				if not felder.has(c):
					felder[c] = [[], []]
				felder[c][0].append(Transform3D(b, Vector3(q.x, y, q.y)))
				var t := rnd.randf_range(0.50, 0.84)
				felder[c][1].append(Color(t, t * rnd.randf_range(0.93, 0.98), t * rnd.randf_range(0.80, 0.90)))
	if felder.is_empty():
		return
	var mat := TexLib.get_shared("loebtau_quaderfuss")
	if mat == null:
		var sm: StandardMaterial3D = TexLib.tri_material("sandstone", 0.85).duplicate()
		sm.vertex_color_use_as_albedo = true
		mat = TexLib.shared_material("loebtau_quaderfuss", sm)
	for c: Vector2i in felder:
		var mm := MultiMesh.new()
		mm.use_colors = true
		mm.mesh = BoxMesh.new()
		RenderUtil.fill_multimesh(mm, felder[c][0], Transform3D.IDENTITY, felder[c][1])
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.material_override = mat
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		mi.visibility_range_end = 700.0
		mi.visibility_range_end_margin = 60.0
		node.add_child(mi)


static func _pflaster() -> Material:
	var m := TexLib.get_shared("loebtau_sohlpflaster")
	if m != null:
		return m
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/loebtau_sohlpflaster.gdshader")
	sm.set_shader_parameter("face_albedo", TexLib.texture("stone_face", "albedo"))
	sm.set_shader_parameter("face_normal", TexLib.texture("stone_face", "normal"))
	return TexLib.shared_material("loebtau_sohlpflaster", sm)


class Bau extends ElbBridges:
	## Ein Bauwerk; ergänzt die Stoffe der Elbbrücken um die wenigen, die es nur hier gibt

	func _dress(o: GeometryInstance3D, mat: String, e: Dictionary) -> void:
		var eigen := _eigen(mat)
		if eigen == null:
			super._dress(o, mat, e)
		else:
			o.material_override = eigen

	static func _eigen(mat: String) -> Material:
		if not mat in ["kappe_dunkel", "lagerbank", "steinsatz", "spundwand", "trennwand", "gruen_hell", "gruen_dunkel", "rohr_dunkel", "rohr_blank", "stahl_dunkel", "stegstahl", "gelaenderstahl", "rohr_blech", "quader_hell", "rohrgelaender", "oeffnung", "bogenstein", "fuellung"]:
			return null
		var key := "loebtau_weisseritz|" + mat
		var m := TexLib.get_shared(key)
		return m if m != null else TexLib.shared_material(key, _stoff(mat))

	static func _stoff(mat: String) -> Material:
		match mat:
			"kappe_dunkel":
				# seit 2006 verwittert, Ansicht fast schwarzgrau gegen den hellen Handlauf (Foto 2014)
				return ElbBridges._concrete(1, Color("#8d8679"), 0.95)
			"lagerbank":
				return ElbBridges._concrete(0, Color("#b0a999"), 0.55)
			"steinsatz":
				return StreamBank._material()
			"spundwand":
				return ElbBridges._steel(Color("#5a3626"), 0.05, 0.86, 1.0)
			"trennwand":
				# glatter Beton von 2019, Dehnfugen kommen aus dem Modell
				var t := ElbBridges._concrete(0, Color("#c6c2b4"), 0.45)
				t.set_shader_parameter("panel", Vector2(4.0, 2.4))
				return t
			"gruen_hell":
				return ElbBridges._steel(Color("#b3c29e"), 0.0, 0.55, 0.55)
			"stahl_dunkel":
				return ElbBridges._steel(Color("#33302d"), 0.05, 0.72, 0.8)
			"stegstahl":
				# Eisenglimmeranstrich nach der Instandsetzung um 2007, dunkelgrau matt
				return ElbBridges._steel(Color("#4c4f51"), 0.15, 0.58, 0.35)
			"gelaenderstahl":
				return ElbBridges._steel(Color("#3e4142"), 0.55, 0.44, 0.35)
			"rohr_blech":
				return ElbBridges._steel(Color("#8f938b"), 0.45, 0.50, 0.7)
			"oeffnung":
				var o := StandardMaterial3D.new()
				o.albedo_color = Color(0.006, 0.006, 0.006)
				o.roughness = 1.0
				return o
			"bogenstein":
				return ElbBridges._concrete(1, Color("#5d564c"), 1.0)
			"fuellung":
				return LoebtauWeisseritz.bruchstein()
			"rohrgelaender":
				return ElbBridges._steel(Color("#9a9f9f"), 0.6, 0.45, 0.45)
			"quader_hell":
				# neuer Sandstein von 2017 bis 2020, kaum gedunkelt
				var q := RenderUtil.kopie(BridgeMasonry.material())
				q.set_shader_parameter("fresh_col", Vector3(0.46, 0.375, 0.245))
				q.set_shader_parameter("aged_col", Vector3(0.33, 0.265, 0.175))
				q.set_shader_parameter("fresh_part", 0.7)
				q.set_shader_parameter("age", 0.12)
				return q
			"rohr_blank":
				return ElbBridges._steel(Color("#c0c6c8"), 0.65, 0.36, 0.35)
			"gruen_dunkel":
				return ElbBridges._steel(Color("#4f564a"), 0.0, 0.7, 0.8)
		return ElbBridges._steel(Color("#3b3d3e"), 0.1, 0.6, 0.6)


## Infotafeln am Weißeritzgrünzug: Ort aus OpenStreetMap, Blickrichtung der Vorderseite geschätzt (vom Fluss weg bzw. zum Parkplatz)
## Die dritte Tafel, an der Oederaner Straße, steht schon in loebtau_sued.gd (Parkausstattung)
const TAFELN: Array[Array] = [[Vector2(-1681.4, 539.8), Vector2(0.9, -0.3)], [Vector2(-1711.8, 1614.2), Vector2(-0.95, 0.3)]]
const TAFELBILDER := 3                   # Spalten in tafeln.png
const TAFEL := Vector2(0.62, 1.02)       # Breite und Höhe, Seitenverhältnis nach Foto, Maß geschätzt


static func _tafeln(node: Node3D, tile: Tile) -> void:
	if tile.key != KACHEL:
		return
	var bild := load("res://assets/models/loebtau/weisseritz/tafeln.png") as Texture2D
	if bild == null:
		return
	var stahl := StandardMaterial3D.new()
	stahl.albedo_color = Color(0.34, 0.35, 0.35)
	stahl.metallic = 0.6
	stahl.roughness = 0.55
	var pfosten := BoxMesh.new()
	pfosten.size = Vector3(0.05, 2.1, 0.05)
	var platte := BoxMesh.new()
	platte.size = Vector3(TAFEL.x, TAFEL.y, 0.012)
	var blatt := QuadMesh.new()
	blatt.size = TAFEL
	for i in TAFELN.size():
		var ort: Vector2 = TAFELN[i][0]
		var vorn := (TAFELN[i][1] as Vector2).normalized()
		var hoch := tile.terrain.height_at(ort.x, ort.y)
		var basis := Basis(Vector3(vorn.y, 0, -vorn.x), Vector3.UP, Vector3(vorn.x, 0, vorn.y))
		var xf := Transform3D(basis, Vector3(ort.x, hoch, ort.y))
		var mat := StandardMaterial3D.new()
		mat.albedo_texture = bild
		mat.uv1_scale = Vector3(1.0 / TAFELBILDER, 1, 1)
		mat.uv1_offset = Vector3(float(i) / TAFELBILDER, 0, 0)
		mat.roughness = 0.45
		mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		var teile: Array[Array] = [[pfosten, stahl, Vector3(-0.24, 0.75, -0.032)], [pfosten, stahl, Vector3(0.24, 0.75, -0.032)],
			[platte, stahl, Vector3(0, 1.27, 0)], [blatt, mat, Vector3(0, 1.27, 0.0075)]]
		for e: Array in teile:
			var mi := MeshInstance3D.new()
			mi.mesh = e[0]
			mi.material_override = e[1]
			mi.transform = xf * Transform3D(Basis(), e[2])
			mi.visibility_range_end = 120.0
			mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			node.add_child(mi)


## Rinne an der Freiberger Straße, seit dem Umbau gerade und 7,4 m breit zwischen gepflasterten Bermen (Luftbild 2024, DOM1 vom
## 30.11.2024). Maße im System der Bismarckbrücke: s nach Osten, t stromauf
const RINNE_O := Vector2(-1801.5, 742.3)
const RINNE_S := Vector2(0.9124, 0.4094)
const RINNE_T := Vector2(-0.4094, 0.9124)
const RINNE := Vector2(-1.9, 5.5)        # westliche und östliche Kante
const RINNE_BIS := Vector2(-13.3, 34.0)  # stromab bis zur Brücke von 2015, stromauf bis zu den losen Blöcken
const RINNE_PEGEL: Array[Vector2] = [Vector2(-24, 3.40), Vector2(-12, 3.56), Vector2(-6, 3.72), Vector2(12, 3.83), Vector2(24, 4.08), Vector2(40, 4.33)]


static func _rinnenkante(p: Vector2, land: Vector2) -> float:
	## Abstand der Rinnenkante von der Uferlinie der Karte zum Wasser hin, NAN außerhalb der Rinne
	var s := (p - RINNE_O).dot(RINNE_S)
	var t := (p - RINNE_O).dot(RINNE_T)
	if t < RINNE_BIS.x or t > RINNE_BIS.y or absf(s) > 14.0:
		return NAN
	var quer := land.dot(RINNE_S)
	if absf(quer) < 0.4:
		return NAN
	return clampf(((RINNE.x if quer < 0.0 else RINNE.y) - s) / -quer, -2.5, 2.5)


static func _rinnenpegel(t: float) -> float:
	for k in RINNE_PEGEL.size() - 1:
		if t <= RINNE_PEGEL[k + 1].x:
			var a := RINNE_PEGEL[k]
			var b := RINNE_PEGEL[k + 1]
			return lerpf(a.y, b.y, clampf((t - a.x) / (b.x - a.x), 0.0, 1.0))
	return RINNE_PEGEL[-1].y


static func _rinnenort(s: float, t: float, y: float) -> Vector3:
	var q := RINNE_O + RINNE_S * s + RINNE_T * t
	return Vector3(q.x, y, q.y)


static func _rinne(node: Node3D, tile: Tile) -> void:
	## Steinkanten der Bermen und die überströmte Pflastersohle, die unter der Brücke von 2015 schräg abbricht (Foto 17.6.2.40-040453)
	if tile.key != KACHEL:
		return
	var kante := SurfaceTool.new()
	kante.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := int(RINNE_BIS.y - RINNE_BIS.x) + 1
	for seite in 2:
		var s: float = RINNE[seite]
		var aus := -1.0 if seite == 0 else 1.0
		var roh := PackedFloat32Array()
		for i in n + 1:
			var t := minf(RINNE_BIS.x + i, RINNE_BIS.y)
			var h := -INF
			for e: float in [0.9, 1.4, 1.9]:
				var q := RINNE_O + RINNE_S * (s + aus * e) + RINNE_T * t
				h = maxf(h, tile.terrain.ground_at(q.x, q.y))
			roh.append(h)
		roh = StreamBank._mean(roh, 2)
		for i in n:
			var t0 := minf(RINNE_BIS.x + i, RINNE_BIS.y)
			var t1 := minf(RINNE_BIS.x + i + 1, RINNE_BIS.y)
			if t1 - t0 < 0.05:
				continue
			var o0 := roh[i] + 0.10
			var o1 := roh[i + 1] + 0.10
			var u := minf(_rinnenpegel(t0), _rinnenpegel(t1)) - 0.55
			_vierer(kante, [_rinnenort(s - aus * 0.04, t0, o0), _rinnenort(s - aus * 0.04, t1, o1), _rinnenort(s - aus * 0.04, t1, u), _rinnenort(s - aus * 0.04, t0, u)],
				[Vector2(t0, 0), Vector2(t1, 0), Vector2(t1, o1 - u), Vector2(t0, o0 - u)], [Vector2(0, o0 - u), Vector2(0, o1 - u), Vector2(o1 - u, 0), Vector2(o0 - u, 0)],
				Vector3(-RINNE_S.x * aus, 0, -RINNE_S.y * aus))
			_vierer(kante, [_rinnenort(s - aus * 0.04, t0, o0), _rinnenort(s - aus * 0.04, t1, o1), _rinnenort(s + aus * 0.34, t1, o1), _rinnenort(s + aus * 0.34, t0, o0)],
				[Vector2(t0, 0), Vector2(t1, 0), Vector2(t1, 0.38), Vector2(t0, 0.38)], [Vector2(0.4, 1), Vector2(0.4, 1), Vector2(0.8, 1), Vector2(0.8, 1)], Vector3.UP)
		# Stirn der Berme unter der Brücke von 2015
		var o := roh[0] + 0.10
		var breit := 13.0 if seite == 0 else 9.0
		_vierer(kante, [_rinnenort(s, RINNE_BIS.x, o), _rinnenort(s + aus * breit, RINNE_BIS.x, o), _rinnenort(s + aus * breit, RINNE_BIS.x, 2.9), _rinnenort(s, RINNE_BIS.x, 2.9)],
			[Vector2(0, 0), Vector2(breit, 0), Vector2(breit, o - 2.9), Vector2(0, o - 2.9)], [Vector2(0, 1), Vector2(0, 1), Vector2(1, 0), Vector2(1, 0)], Vector3(-RINNE_T.x, 0, -RINNE_T.y))
	kante.generate_tangents()
	# Sohle: dicht unter dem Wasser, am Ende eine kurze Schussrinne in den Kolk
	var sohle := SurfaceTool.new()
	sohle.begin(Mesh.PRIMITIVE_TRIANGLES)
	var reihen: Array[Array] = []
	for k in 13:
		var reihe := []
		for i in 9:
			var s := lerpf(RINNE.x, RINNE.y, i / 8.0)
			var ende := lerpf(-13.3, -15.2, i / 8.0)
			var t := lerpf(ende, 6.0, k / 12.0)
			reihe.append(_rinnenort(s, t, _rinnenpegel(t) - lerpf(0.06, 0.16, clampf((t + 6.0) / 12.0, 0.0, 1.0)) + 0.015 * sin(s * 2.1 + t * 1.7)))
		reihen.append(reihe)
	var fall := []
	for i in 9:
		fall.append((reihen[0][i] as Vector3) - Vector3(RINNE_T.x, 0, RINNE_T.y) * 1.3 - Vector3(0, 0.62, 0))
	reihen.push_front(fall)
	for k in reihen.size() - 1:
		for i in 8:
			var e: Array = [reihen[k][i], reihen[k][i + 1], reihen[k + 1][i + 1], reihen[k + 1][i]]
			_vierer(sohle, e, [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO], [Vector2(0.35, 0), Vector2(0.35, 0), Vector2(0.35, 0), Vector2(0.35, 0)], Vector3.UP, Color(1, 1, 0))
	for e: Array in [[kante, bruchstein(0.35)], [sohle, _pflaster()]]:
		var mi := MeshInstance3D.new()
		mi.mesh = (e[0] as SurfaceTool).commit()
		mi.material_override = e[1]
		mi.visibility_range_end = 700.0
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		node.add_child(mi)


static func _vierer(st: SurfaceTool, p: Array, uv: Array, uv2: Array, soll: Vector3, farbe := Color(1, 0, 0)) -> void:
	## Viereck mit Vorderseite in Richtung soll (Godot: im Uhrzeigersinn)
	var a: Vector3 = p[0]
	var b: Vector3 = p[1]
	var c: Vector3 = p[2]
	var d: Vector3 = p[3]
	var n := (c - a).cross(b - a)
	if n.length_squared() < 1e-12:
		n = (d - a).cross(c - a)
	var folge := [0, 1, 2, 0, 2, 3]
	if n.dot(soll) < 0.0:
		n = -n
		folge = [0, 2, 1, 0, 3, 2]
	n = n.normalized()
	for k: int in folge:
		st.set_normal(n)
		st.set_color(farbe)
		st.set_uv(uv[k])
		st.set_uv2(uv2[k])
		st.add_vertex(p[k])
