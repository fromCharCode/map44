extends RefCounted
## Straßenraum der Burgkstraße und der Grumbacher Straße in Löbtau. Aufgerufen von loebtau.gd.
##
## Alle Lagen stehen in assets/models/loebtau/nord/burgk_<kachel>.json und stammen aus tools/loebtau/nord/burgk.py, dort steht auch, was
## belegt und was angenommen ist. Hier werden sie nur gesetzt:
##   daten  geparkte Autos an ihren wirklichen Stellen (Ostseite der Burgkstraße schräg), Laternen, fehlende Bäume, Schilder, Geländehöhen
##   nach   lädt die Fertigteile und stellt den Conertplatz auf (Daten: burgk_park_<kachel>.json aus tools/loebtau/nord/conertplatz/conert.py)
##   boden  nach den Straßen: Einfriedungen, Stabzäune, Mauern, Tiefgaragenzufahrten, unbefestigter Baumstreifen, weiße Markierungen, Mülltonnen
##
## Breite und Lage der Fahrbahnen ändert road_fix.gd (assets/strasse/korrektur). Jeder Abschnitt nennt Breite und Mitte, für die seine Lagen gelten.
## Passt der Weg nicht dazu, bleibt dieser Abschnitt wie in der Karte und meldet sich mit einer Warnung: Die Autos stünden sonst auf dem Gehweg
## oder mitten in der Fahrgasse.

const DIR := "res://assets/models/loebtau/nord/burgk_"
const Baumscheiben := preload("res://scripts/baumscheiben.gd")
const REIHE := 1.0                # Abstand der Querschnitte im Erdstreifen
const QUER := [0.0, 0.10, 0.35, 0.65, 1.0]            # Stützstellen quer über den Erdstreifen, Anteil seiner Breite
const HUB := [0.02, 0.02, 0.02, 0.02, 0.010]          # so weit liegt die Erde dort über dem Netz des Gehwegs, zum Gehweg hin flacher
const WULST := [-1.5, -0.8, -0.3, 0.3, 0.8, 1.5]      # zusätzliche Querschnitte neben einem alten Baum, m
const ALT := 12.0                 # ab dieser Baumhöhe heben Wurzeln den Boden
const STAMM_AB := [0.37, 0.62, 0.90]                  # Abstände der Stammmitte vom Bord, für die es Wurzeln als Fertigteil gibt
const SICHT_WURZEL := 90.0
const AM_BORD := 0.35             # so weit darf der Bordstein neben der Streifenkante liegen, sonst zählt das Gelände
const SICHT_KRAUT := 45.0
const LINIE := 0.12               # Strichbreite der weißen Markierungen
const FELD := Vorgarten.LANG      # Länge eines Zaunfelds, der Baukasten der Vorgärten rechnet damit
const ZAUN_HOCH := 1.25           # Bauhöhe des Zaunfelds, andere Höhen streckt die Instanz
const ZAUN_NAH := 34.0            # bis hier echte Stäbe, danach die Karte
const SICHT_ZAUN := 400.0         # Zaunkarten und Mauern
const SICHT_NAH := 60.0           # feine Stufe der Vorgärten
const TEILFELD := 128.0           # Mauern in Feldern dieser Größe, damit jedes seine eigene Sichtweite hat
const ZAUNFARBE := {"grau": Color(0.17, 0.18, 0.19), "hell": Color(0.42, 0.43, 0.43), "dunkel": Color(0.055, 0.065, 0.062), "gruen": Color(0.030, 0.085, 0.050)}
const WAND := {"beton": ["concrete", Color(0.72, 0.76, 0.80)], "hell": ["concrete", Color(1.0, 0.97, 0.90)], "blech": ["", Color(0.44, 0.47, 0.50)], "orange": ["", Color(0.62, 0.17, 0.055)], "holz": ["", Color(0.23, 0.155, 0.095)], "rot": ["", Color(0.27, 0.060, 0.045)]}
const PARK := "res://assets/models/loebtau/nord/burgk_park_"
const SUED := "res://scripts/loebtau_sued.gd"          # leiht die Spielgeräte, damit es sie nur einmal gibt
const BEETE := "res://scripts/park_beds.gd"            # Beeterde und Sommerblumen
const SICHT_PARK := 170.0         # Spielgeräte und Steine, wie in Löbtau Süd
const SICHT_HECKE := 260.0
const HINTERFUELLT := 2.2         # so breit überdeckt eigener Boden die abgesenkten Rasterpunkte hinter einer Stützmauer, m
const KRONE := 0.25               # um so viel ragt eine Stützmauer über den Boden dahinter
const TOR := Color(0.33, 0.35, 0.37)                   # Garagentor, unbunt nach der Bauart der Häuser
const UM_HAUS := 0.9              # so weit bleibt das Unterholz von ergänzten Häusern weg, m
const DREIBEIN := [3.5, 2.2]      # Höhe und Fußkreis des roten Klettergeräts, nach dem Foto geschätzt
const TONNEN := {"rest": Color(0.045, 0.047, 0.050), "papier": Color(0.030, 0.085, 0.230), "gelb": Color(0.700, 0.480, 0.020)}      # Deckel

static var enabled := not OS.has_environment("MAP44_OHNE_BURGK")      # aus nur für Vergleichsbilder
static var _zaunnetz: Array = []                                       # [Feld mit Stäben, Feld als Karte, Endpfosten]
static var _wurzelnetz: Array = []
static var _halten: Array = []                                         # geladene Shader, sonst lädt sie jeder Zugriff neu
static var _schloss := Mutex.new()


static func daten(tile: Tile) -> void:
	anwenden(tile.city, tile.key)
	_parkdaten(tile.city, _lesen(tile.key, PARK))
	tile.city["_burgk_haus"] = _umrisse(tile.city)          # bevor loebtau_nord.gd die Häuser mit eigenem Modell herausnimmt


static func anwenden(city: Dictionary, key: String) -> int:
	## Rückgabe: Zahl der gesetzten Abschnitte
	var d := _lesen(key)
	if d.is_empty():
		return 0
	for b: Array in d["baeume_neu"]:
		(city["trees"] as Array).append([b[0], b[1], b[2], b[3], 0, b[4], ""])
	city["barriers"] = _ohne_zaun(city["barriers"], d["zaun_weg"])
	city["height_caps"] = (city.get("height_caps", []) as Array) + (d["kappen"] as Array)
	var n := 0
	city["_burgk"] = []          # Nummern der Abschnitte, deren Fahrbahn passt, für den Schritt boden
	for a: Dictionary in d["abschnitte"]:
		var mangel := _mangel(city, a)
		if mangel != "":
			push_warning("Straßenraum %s, Kachel %s: %s. Autos, Laternen und Erdstreifen entfallen dort" % [a["name"], key, mangel])
			continue
		n += 1
		(city["_burgk"] as Array).append((d["abschnitte"] as Array).find(a))
		var life: Dictionary = city.get("life", {})
		city["parked"] = (city["parked"] as Array).filter(func(p: Array) -> bool: return not _innen(a["raum"], p[0], p[1]))
		(city["parked"] as Array).append_array(a["autos"])
		city["lamps"] = (city["lamps"] as Array).filter(func(l: Array) -> bool: return not _innen(a["laternen_weg"], l[0], l[1]))
		for l: Array in a["laternen"]:
			(city["lamps"] as Array).append([l[0], l[1], -100.0, l[2]])      # dressing.gd nimmt die größere Höhe, also das Gelände
		# Junge Hopfenbuchen im Parkstreifen, laut Kataster 5 m hoch mit 1 m Kronenradius. Ohne festes Modell wächst hier ein breiter Obstbaum,
		# dessen Äste auf den Autos liegen
		for b: Array in _versetzen(city["trees"], 0, a["baeume"]):
			_fest(b)
			b[5] = 1.1
			b[6] = "obst_b"
		for r: Array in a["allee"]:
			_allee(city["trees"], r)
		_versetzen(life.get("names", []), 0, a["versetzt"])
		_versetzen(life.get("signs", []), 2, a["versetzt"])
		for g: Array in a["gehweg"]:
			for r: Dictionary in city["roads"]:
				if int(r["id"]) == int(g[0]):
					r["walk_l"] = g[1]                    # peds.gd: Abstand der Gehwegmitte vom Bord
					r["walk_r"] = g[2]
	return n


## Baum mit geprüftem Standort (achtes Feld): Er behält seinen Platz neben der verbreiterten Fahrbahn und bekommt keine Baumscheibe
static func _fest(b: Array) -> void:
	while b.size() < 7:
		b.append("")
	if b.size() == 7:
		b.append(true)


## Alleebäume im Streifen r stehen im Erdstreifen: Stammmitte mindestens r[8] neben der Achse
static func _allee(baeume: Array, r: Array) -> void:
	var grenze: float = r[8]
	for b: Array in baeume:
		if not _innen(r, b[0], b[1]):
			continue
		var fehlt := grenze - ((float(b[1]) - float(r[1])) * float(r[2]) - (float(b[0]) - float(r[0])) * float(r[3]))
		if fehlt * signf(grenze) > 0.0:
			b[0] = float(b[0]) - float(r[3]) * fehlt
			b[1] = float(b[1]) + float(r[2]) * fehlt
		_fest(b)


## Zäune der Karte ohne die Stücke, die ganz in einem der Streifen liegen. Der Rest der Linie bleibt stehen
static func _ohne_zaun(liste: Array, streifen: Array) -> Array:
	var bleibt: Array = []
	for b: Dictionary in liste:
		var p: Array = b["pts"]
		var im := func(i: int) -> bool:
			return streifen.any(func(r: Array) -> bool: return _innen(r, p[i][0], p[i][1]) and _innen(r, p[i + 1][0], p[i + 1][1]))
		if b["kind"] != "fence" or not range(p.size() - 1).any(im):
			bleibt.append(b)
			continue
		var stueck: Array = [p[0]]
		for i in p.size() - 1:
			if im.call(i):
				if stueck.size() > 1:
					bleibt.append(b.merged({"pts": stueck}, true))
				stueck = []
			stueck.append(p[i + 1])
		if stueck.size() > 1:
			bleibt.append(b.merged({"pts": stueck}, true))
	return bleibt


static func nach(tile: Tile, _noise: Texture2D) -> void:
	# Die Karte kennt die ergänzten Häuser nicht und führt ihre Grundfläche oft als Wald: Sträucher wüchsen durch die Wände
	var d := _lesen(tile.key)
	var kahl: Array = (tile.city.get("_burgk_haus", []) as Array) + _umrisse(tile.city)
	for r: Dictionary in d.get("rampen", []):
		if not (r["flaeche"] as Array).is_empty():
			kahl.append([r["flaeche"]])
	GroundCover.haeuser_sperren(tile.terrain, kahl)
	_vorladen(d)
	_park(tile, _lesen(tile.key, PARK))


## Netze der Fertigteile laden: Der erste Zugriff dauert länger als das Aufstellen selbst
static func _vorladen(d: Dictionary) -> void:
	if d.is_empty():
		return
	if not (d["zuege"] as Array).is_empty():
		Vorgarten._netz("1_nah")
	if not (d["stab"] as Array).is_empty():
		_zaunnetze()
	if not (d["tonnen"] as Array).is_empty():
		StreetLife.parts("bin_wheelie")
	_wurzelnetze()
	_schloss.lock()
	if _halten.is_empty():
		_halten = ["loebtau_erdstreifen", "road_marks", "veg_card"].map(func(n: String) -> Shader: return load("res://shaders/%s.gdshader" % n))
		_halten.append(TreeModels.tex("veg_grass_col"))
	_schloss.unlock()
	for modell: String in ["strauch_a", "strauch_b"]:
		TreeModels.raw_lods(modell)


## Erst der Straßenbau legt Bordsteine und angehobene Gehwege an. Früher gebaut verschwände der Erdstreifen stellenweise unter dem Pflaster,
## Zäune und Mauern stünden bis zu 16 cm zu hoch oder zu tief
static func boden(tile: Tile, noise: Texture2D) -> void:
	var d := _lesen(tile.key)
	if d.is_empty() or World.quitting:
		return
	if not (d["zuege"] as Array).is_empty():
		var g := Vorgarten.new()
		g.name = "BurgkVorgarten"
		tile._mods.append(g)
		for p: Array in d["pflanzen"]:
			var masse := _groesse(p[0])
			if masse.y > 0.1:
				var dreh := Basis(Vector3.UP, TreeModels.hash01(p[1], p[2]) * TAU) * Basis.from_scale(Vector3(float(p[3]) / masse.x, float(p[4]) / masse.y, float(p[3]) / masse.x))
				g._pflanze(p[0], Transform3D(dreh, Vector3(p[1], tile.terrain.height_at(p[1], p[2]) - 0.05, p[2])))
		g.build(d["zuege"], tile.buildings.haustueren, tile.city["buildings"], tile.terrain.height_at)
		_sichtweiten(g)
	var knoten := Node3D.new()
	knoten.name = "BurgkAusstattung"
	tile._mods.append(knoten)
	_tonnen(knoten, tile.terrain, d["tonnen"])
	_stabzaun(knoten, tile.terrain.height_at, d["stab"])
	_rampen(knoten, tile.terrain, d["rampen"])
	_kaesten(knoten, tile.terrain, d["kaesten"])
	_kuebel(knoten, tile.terrain, d["kuebel"])
	var erde: Array = []
	var striche: Array = []
	for i: int in tile.city.get("_burgk", []):
		erde.append_array(d["abschnitte"][i]["erde"])
		striche.append_array(d["abschnitte"][i]["striche"])
	# alte Alleebäume, deren Wurzeln den Erdstreifen anheben
	var alt: Array = []
	for b: Array in tile.city["trees"]:
		if b.size() > 7 and b[7] and float(b[3]) > ALT and erde.any(func(r: Array) -> bool: return _innen(r, b[0], b[1])):
			alt.append(b)
	_erde(knoten, tile.terrain, erde, alt, noise)
	_striche(knoten, tile.terrain, striche)


## Der Vorrat um die Kamera behält beim Verlassen Plätze und Hülle, ohne Sichtweite zählte er überall mit. Die Zaunkarten reichen hier weiter
## als in den Stadtteilen, weil die Straße gerade ist und man sie auf ganzer Länge sieht
static func _sichtweiten(g: Vorgarten) -> void:
	var fein := {}
	for v: Array in g._vorrat:
		(v[0] as MultiMeshInstance3D).visibility_range_end = SICHT_NAH
		fein[v[0]] = true
	for k: Node in g.get_children():
		var mi := k as MultiMeshInstance3D
		if mi != null and not fein.has(mi) and mi.multimesh.use_colors:      # Farben tragen nur Zaunteile und Platten, keine Sträucher
			mi.visibility_range_end += SICHT_ZAUN - Vorgarten.SICHT


static func _lesen(key: String, ordner := DIR) -> Dictionary:
	var pfad := ordner + key + ".json"
	if not enabled or not FileAccess.file_exists(pfad):
		return {}
	var d = JSON.parse_string(FileAccess.get_file_as_string(pfad))
	return d if d is Dictionary else {}


## Warum die Straße nicht zu den Lagen des Abschnitts passt, leer wenn sie passt. Geprüft an beiden Enden und in der Mitte, weil ein Abschnitt
## über mehrere Wege der Karte gehen kann
static func _mangel(city: Dictionary, a: Dictionary) -> String:
	for p: Array in a["proben"]:
		var m := _abweichung(city, Vector2(p[0], p[1]), a["breite"])
		if m != "":
			return m
	return ""


static func _abweichung(city: Dictionary, m: Vector2, soll: float) -> String:
	var ab := INF
	var breite := 0.0
	for r: Dictionary in city["roads"]:
		if String(r["cls"]) in ["footway", "path", "cycleway", "steps", "service"]:
			continue
		var p: Array = r["pts"]
		for i in p.size() - 1:
			var q := Geometry2D.get_closest_point_to_segment(m, Vector2(p[i][0], p[i][1]), Vector2(p[i + 1][0], p[i + 1][1])).distance_to(m)
			if q < ab:
				ab = q
				breite = float(r["width"])
	if absf(breite - soll) > 0.6:
		return "Fahrbahn %.1f m breit statt %.1f m" % [breite, soll]
	return "" if ab < 0.6 else "Fahrbahnmitte liegt %.1f m daneben" % ab


## Streifen r = [Ursprung x, z, Richtung x, z, s von, bis, t von, bis]; t zeigt nach rechts, wenn man in Richtung s schaut
static func _innen(r: Array, x: float, z: float) -> bool:
	var dx := x - float(r[0])
	var dz := z - float(r[1])
	var s := dx * float(r[2]) + dz * float(r[3])
	var t := dz * float(r[2]) - dx * float(r[3])
	return s > r[4] and s < r[5] and t > r[6] and t < r[7]


static func _punkt(r: Array, s: float, t: float) -> Vector2:
	return Vector2(float(r[0]) + s * float(r[2]) - t * float(r[3]), float(r[1]) + s * float(r[3]) + t * float(r[2]))


## Einträge der Liste, deren Ort (ab Stelle i) auf 0,5 m passt, an den neuen Ort setzen. paare: [x, z, neu x, neu z]. Rückgabe: die versetzten
static func _versetzen(liste: Array, i: int, paare: Array) -> Array:
	var treffer: Array = []
	for p: Array in paare:
		for e: Array in liste:
			if absf(float(e[i]) - float(p[0])) < 0.5 and absf(float(e[i + 1]) - float(p[1])) < 0.5:
				e[i] = p[2]
				e[i + 1] = p[3]
				treffer.append(e)
	return treffer


# ---- Erdstreifen ----------------------------------------------------------------------------------------------------------------

## Hebung des Bodens durch Wurzeln: bis 6 cm am Stamm, nach gut einem Meter ausgelaufen, an Bord und Gehweg 0
static func _hebung(p: Vector2, rand: float, staemme: Array) -> float:
	var h := 0.0
	for e: Vector2 in staemme:
		var d := p.distance_squared_to(e)
		if d < 6.0:
			h = maxf(h, 0.06 * exp(-d / 0.9))
	return h * smoothstep(0.02, 0.30, rand)


static func _erde(knoten: Node3D, t: Terrain, streifen: Array, baeume: Array, noise: Texture2D) -> void:
	if streifen.is_empty():
		return
	var borde := _borde(t, streifen)
	var ecken := PackedVector3Array()
	var uv := PackedVector2Array()
	var uv2 := PackedVector2Array()
	var folge := PackedInt32Array()
	var kraut := [[], []]
	for r: Array in streifen:
		var s0: float = r[4]
		var s1: float = r[5]
		# quer vom Bord weg zählen: a = Kante am Bord, b = Kante am Gehweg
		var a: float = r[6] if absf(r[6]) < absf(r[7]) else r[7]
		var b: float = r[7] if absf(r[6]) < absf(r[7]) else r[6]
		var breit := absf(b - a)
		var weg_quer := signf(b - a) * breit
		var reihen: Array = []
		var n := maxi(1, ceili((s1 - s0) / REIHE))
		for i in n + 1:
			reihen.append(lerpf(s0, s1, float(i) / n))
		var hier: Array = baeume.filter(func(e: Array) -> bool: return _innen(r, e[0], e[1]))
		var staemme: Array = hier.map(func(e: Array) -> Vector2: return Vector2(e[0], e[1]))
		for e: Array in hier:
			var mitte := (float(e[0]) - float(r[0])) * float(r[2]) + (float(e[1]) - float(r[1])) * float(r[3])
			for w: float in WULST:
				if mitte + w > s0 + 0.1 and mitte + w < s1 - 0.1:
					reihen.append(mitte + w)
			# Fertigteil an Bord und Gefälle ausrichten: x läuft auf der Westseite nach Süden, auf der Ostseite nach Norden, z immer vom Bord weg
			var quer := absf((float(e[1]) - float(r[1])) * float(r[2]) - (float(e[0]) - float(r[0])) * float(r[3]))
			var profil := _profil(t, _bord(borde, _punkt(r, mitte, a)))
			var seite := signf(b - a)
			var h: Array = [[-0.8, quer], [0.8, quer], [0.0, absf(a) + 0.15], [0.0, absf(b) - 0.15]].map(func(o: Array) -> float: return _hoehe(t, profil, _punkt(r, mitte + o[0] * seite, o[1] * seite)))
			var u := Vector2(r[2], r[3]) * seite
			var sorte := 0
			for k in STAMM_AB.size():
				if absf(quer - absf(a) - STAMM_AB[k]) < absf(quer - absf(a) - STAMM_AB[sorte]):
					sorte = k
			var mi := MeshInstance3D.new()
			mi.mesh = _wurzelnetze()[sorte][0 if TreeModels.hash01(e[0], e[1]) < 0.5 else 1]
			mi.transform = Transform3D(Basis(Vector3(u.x, (h[1] - h[0]) / 1.6, u.y), Vector3.UP, Vector3(-u.y, (h[3] - h[2]) / (breit - 0.3), u.x)), Vector3(e[0], (h[0] + h[1]) * 0.5, e[1]))
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			mi.visibility_range_end = SICHT_WURZEL
			knoten.add_child(mi)
		# an der Kachelgrenze enden Bordstein und Gehwegnetz ein bis zwei Meter früher, das Gelände springt dort um mehrere Zentimeter
		for i in 20:
			if not r[8]:
				reihen.append(s0 + 0.07 + i * 0.15)
			if not r[9]:
				reihen.append(s1 - 0.07 - i * 0.15)
		reihen.sort()
		for i in reihen.size():
			var s: float = reihen[i]
			var profil := _profil(t, _bord(borde, _punkt(r, s, a)))
			var nahe: Array = []
			for e: Vector2 in staemme:
				if absf((e.x - float(r[0])) * float(r[2]) + (e.y - float(r[1])) * float(r[3]) - s) < 2.4:
					nahe.append(e)
			# an den Enden läuft der Streifen aus, an der Kachelgrenze geht er weiter
			var ende := minf(s - s0 if r[8] else INF, s1 - s if r[9] else INF)
			for k in QUER.size():
				var f: float = QUER[k]
				var p := _punkt(r, s, a + weg_quer * f)
				ecken.append(Vector3(p.x, _hoehe(t, profil, p) + float(HUB[k]) + (_hebung(p, breit * minf(f, 1.0 - f), nahe) if not nahe.is_empty() else 0.0), p.y))
				uv.append(Vector2(s, breit * f))
				uv2.append(Vector2(minf(breit * f, ende), breit * (1.0 - f)))
			if i > 0:
				var z := QUER.size()
				var m := ecken.size() - 2 * z
				for k in z - 1:
					folge.append_array([m + k, m + k + 1, m + k + z, m + k + z, m + k + 1, m + k + z + 1])
		for i in int((s1 - s0) * breit * 0.8):
			var h := TreeModels.hash01(s0 + i * 1.37, a + i * 0.71)
			var h2 := fposmod(h * 17.3 + i * 0.377, 1.0)
			var seite := pow(absf(h2 * 2.0 - 1.0), 0.6) * signf(h2 - 0.5) * 0.5 + 0.5      # an die Kanten gedrängt, die Mitte ist festgetreten
			var p := _punkt(r, lerpf(s0 + 0.2, s1 - 0.2, fposmod(h + i * 0.618, 1.0)), lerpf(a, b, 0.06 + 0.86 * seite))
			var sorte: Array = Baumscheiben.KRAUT[0 if h < 0.55 else (1 if h < 0.75 else (2 if h < 0.90 else 3))]
			var gross: Vector2 = sorte[1] * lerpf(0.5, 1.05, fposmod(h * 7.9, 1.0))
			var y := t.height_at(p.x, p.y)
			(kraut[0] as Array).append(Transform3D(Basis(Vector3.UP, h * TAU).scaled(Vector3(gross.x, gross.y, gross.x)), Vector3(p.x, y, p.y)))
			(kraut[1] as Array).append(Color(sorte[0], h, 0.0, SICHT_KRAUT))
	var normalen := PackedVector3Array()
	normalen.resize(ecken.size())
	normalen.fill(Vector3.UP)
	var felder := []
	felder.resize(Mesh.ARRAY_MAX)
	felder[Mesh.ARRAY_VERTEX] = ecken
	felder[Mesh.ARRAY_NORMAL] = normalen
	felder[Mesh.ARRAY_TEX_UV] = uv
	felder[Mesh.ARRAY_TEX_UV2] = uv2
	felder[Mesh.ARRAY_INDEX] = folge
	var stoff := ShaderMaterial.new()
	stoff.shader = load("res://shaders/loebtau_erdstreifen.gdshader")
	for p: String in ["albedo_arr", "normal_arr", "rh_arr", "tile_m"]:
		stoff.set_shader_parameter(p, t.material.get_shader_parameter(p))
	stoff.set_shader_parameter("noise_tex", noise)
	knoten.add_child(_flaeche("Erdstreifen", felder, stoff, 700.0))
	var karte := ShaderMaterial.new()
	karte.shader = load("res://shaders/veg_card.gdshader")
	karte.set_shader_parameter("grass_col", TreeModels.tex("veg_grass_col"))
	preload("res://scripts/park_gardens.gd")._lod(knoten).karten("burgkkraut", kraut[0], kraut[1], Allotments._cross(), karte, SICHT_KRAUT)


## Freiliegende Wurzeln eines alten Baums als Fertigteile: flache Halbröhren, die vom Stammfuß weglaufen und in die Erde tauchen. x läuft längs
## der Straße, z vom Bord weg, der Stamm steht im Ursprung. Sie bleiben zwischen Bord und Gehweg, deshalb laufen sie meist längs.
## Rückgabe: je Abstand des Stamms vom Bord (STAMM_AB) zwei Fassungen
static func _wurzelnetze() -> Array:
	_schloss.lock()
	if _wurzelnetz.is_empty():
		var rinde := ShaderMaterial.new()
		rinde.shader = load("res://shaders/loebtau_wurzel.gdshader")
		rinde.set_shader_parameter("bark_col", TreeModels.tex("veg_bark_col"))
		rinde.set_shader_parameter("bark_nrm", TreeModels.tex("veg_bark_nrm"))
		for ab: float in STAMM_AB:
			_wurzelnetz.append([_wurzeln(ab, 0.21, rinde), _wurzeln(ab, 0.67, rinde)])
	var m := _wurzelnetz
	_schloss.unlock()
	return m


static func _wurzeln(ab: float, los: float, rinde: Material) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var zahl := 5 + int(los * 3.0)
	for i in zahl:
		var z := fposmod(los * 13.7 + i * 0.618, 1.0)
		var w := TAU * (i + 0.7 * (z - 0.5)) / zahl
		var richtung := Vector2(cos(w), sin(w) * 0.55).normalized()
		var lang := lerpf(0.7, 1.7, z) * lerpf(0.5, 1.0, absf(richtung.x))
		var dick := lerpf(0.045, 0.085, fposmod(z * 7.3, 1.0))
		var reihe: Array = []
		for k in 9:
			var f := k / 8.0
			var weit := 0.22 + lang * f
			var bogen := sin(f * 4.2 + z * 9.0) * 0.10 * f
			var p := Vector2(richtung.x * weit - richtung.y * bogen, clampf(ab + richtung.y * weit + richtung.x * bogen, 0.10, 1.30) - ab)
			var y := HUB[1] + _hebung(p, minf(p.y + ab, 1.52 - p.y - ab), [Vector2.ZERO])
			reihe.append([p, y, dick * lerpf(1.0, 0.30, f), dick * lerpf(1.05, -0.25, f * f)])
		var ringe: Array = []
		for k in 9:
			var vor: Vector2 = reihe[mini(k + 1, 8)][0] - reihe[maxi(k - 1, 0)][0]
			var seite := vor.normalized().orthogonal() if vor.length() > 0.001 else Vector2.RIGHT
			var ring: Array = []
			for m in 5:
				var g := PI * m / 4.0
				var q: Vector2 = reihe[k][0] + seite * cos(g) * float(reihe[k][2])
				ring.append(Vector3(q.x, float(reihe[k][1]) + sin(g) * float(reihe[k][3]) - 0.012, q.y))
			ringe.append(ring)
		for k in 8:
			for m in 4:
				for e: Array in [[k, m], [k + 1, m], [k, m + 1], [k, m + 1], [k + 1, m], [k + 1, m + 1]]:
					st.set_color(Color(sin(PI * e[1] / 4.0) * clampf(1.15 - e[0] / 8.0, 0.0, 1.0), 0, 0))
					st.set_uv(Vector2(e[1] * 0.09 + z, e[0] * lang / 8.0 * 0.8))
					st.set_smooth_group(0)
					st.add_vertex(ringe[e[0]][e[1]])
	st.generate_normals()
	st.generate_tangents()
	st.index()
	st.set_material(rinde)
	return st.commit()


static func _flaeche(nm: String, felder: Array, stoff: Material, sicht: float) -> MeshInstance3D:
	var netz := ArrayMesh.new()
	netz.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, felder)
	Ladetakt.netz(felder)
	netz.surface_set_material(0, stoff)
	var mi := MeshInstance3D.new()
	mi.name = nm
	mi.mesh = netz
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	mi.visibility_range_end = sicht
	return mi


## Raster der Bordsteinstücke, nur aus Linien, die einem der Streifen nahe kommen: Die ganze Kachel zu rastern kostet das Zehnfache
static func _borde(t: Terrain, streifen: Array) -> Dictionary:
	var kasten := Rect2(_punkt(streifen[0], streifen[0][4], 0.0), Vector2.ZERO)
	for r: Array in streifen:
		for s: float in [r[4], r[5]]:
			for q: float in [r[6], r[7]]:
				kasten = kasten.expand(_punkt(r, s, q))
	kasten = kasten.grow(4.0)
	var nah: Array = []
	for c: Dictionary in t.curbs:
		for p: Vector2 in c["p"]:
			if kasten.has_point(p):
				nah.append(c)
				break
	return {"linien": nah, "raster": Baumscheiben._raster(nah)}


## Nächster Bordstein neben p: [Linie, Stück, Anteil, Fußpunkt], leer ohne Bordstein in AM_BORD. An der Kachelgrenze endet die Linie bis zu
## 2,4 m vor dem Streifen, ihr Querschnitt gilt dort nicht mehr
static func _bord(borde: Dictionary, p: Vector2) -> Array:
	var nah := AM_BORD
	var best: Array = []
	var z := Vector2i((p / Baumscheiben.FACH).floor())
	for x in range(z.x - 1, z.x + 2):
		for y in range(z.y - 1, z.y + 2):
			for ci: Vector2i in (borde["raster"] as Dictionary).get(Vector2i(x, y), []):
				var c: Dictionary = borde["linien"][ci.x]
				var a: Vector2 = c["p"][ci.y]
				var e: Vector2 = c["p"][ci.y + 1]
				var q := Geometry2D.get_closest_point_to_segment(p, a, e)
				# hinter dem Ende der Linie gibt es weder Bordstein noch Gehwegnetz
				if ((ci.y == 0 and q == a) or (ci.y == c["p"].size() - 2 and q == e)) and absf((p - q).dot((e - a).normalized())) > 0.05:
					continue
				if p.distance_to(q) < nah and a.distance_squared_to(e) > 0.01:
					nah = p.distance_to(q)
					best = [c, ci.y, a.distance_to(q) / a.distance_to(e), q]
	return best


## Querschnitt des Gehwegstreifens am Bordstein bord: [Fußpunkt, Normale, vier Abstände, vier Höhen], leer ohne Bordstein. Derselbe
## Querschnitt, aus dem roads.gd in _curb_section sein Netz baut
static func _profil(t: Terrain, bord: Array) -> Array:
	if bord.is_empty():
		return []
	var c: Dictionary = bord[0]
	var i: int = bord[1]
	var f: float = bord[2]
	var fuss: Vector2 = bord[3]
	var n: Vector2 = (c["n"][i] as Vector2).lerp(c["n"][i + 1], f).normalized()
	var oben := lerpf(c["y"][i], c["y"][i + 1], f) + lerpf(c["h"][i], c["h"][i + 1], f)
	var q := t.apron_profile(fuss, n, oben, lerpf(c["d"][i], c["d"][i + 1], f), lerpf(c["e"][i], c["e"][i + 1], f), bool(c["isl"][i]))
	return [fuss, n, q.slice(0, 4), q.slice(4, 8)]


## Sichtbare Höhe an p: im Gehwegstreifen nach seinem Querschnitt, dahinter wie begehbar, ohne Bordstein das gezeichnete Gelände
static func _hoehe(t: Terrain, profil: Array, p: Vector2) -> float:
	if profil.is_empty():
		return t.ground_at(p.x, p.y)
	var o := (p - (profil[0] as Vector2)).dot(profil[1])
	var x: PackedFloat32Array = profil[2]
	if o >= 0.0 and o <= x[3]:
		var y: PackedFloat32Array = profil[3]
		var k := 0 if o < x[1] else (1 if o < x[2] else 2)
		return lerpf(y[k], y[k + 1], clampf((o - x[k]) / maxf(x[k + 1] - x[k], 0.01), 0.0, 1.0))
	return t.height_at(p.x, p.y)


# ---- Kleinteile -----------------------------------------------------------------------------------------------------------------

## Weiße Markierung: jeder Linienzug [x, z, x, z, ...] als Strich, in Stücken um 1 m, damit er der Fahrbahnwölbung folgt
static func _striche(knoten: Node3D, t: Terrain, zuege: Array) -> void:
	if zuege.is_empty():
		return
	var ecken := PackedVector3Array()
	var uv := PackedVector2Array()
	var uv2 := PackedVector2Array()
	var folge := PackedInt32Array()
	for z: Array in zuege:
		var laenge := 0.0
		for i in range(0, z.size() - 2, 2):
			var a := Vector2(z[i], z[i + 1])
			var b := Vector2(z[i + 2], z[i + 3])
			var quer := (b - a).normalized().orthogonal() * LINIE * 0.5
			var n := maxi(1, roundi(a.distance_to(b)))
			for k in n + 1:
				var m := a.lerp(b, float(k) / n)
				for seite: float in [-1.0, 1.0]:
					var p := m + quer * seite
					ecken.append(Vector3(p.x, t.height_at(p.x, p.y) + 0.008, p.y))
					uv.append(Vector2(LINIE * (seite * 0.5 + 0.5), laenge + a.distance_to(m)))
					uv2.append(Vector2(LINIE, 0.0))
				if k > 0:
					var e := ecken.size() - 4
					folge.append_array([e, e + 1, e + 2, e + 2, e + 1, e + 3])
			laenge += a.distance_to(b)
	var normalen := PackedVector3Array()
	normalen.resize(ecken.size())
	normalen.fill(Vector3.UP)
	var felder := []
	felder.resize(Mesh.ARRAY_MAX)
	felder[Mesh.ARRAY_VERTEX] = ecken
	felder[Mesh.ARRAY_NORMAL] = normalen
	felder[Mesh.ARRAY_TEX_UV] = uv
	felder[Mesh.ARRAY_TEX_UV2] = uv2
	felder[Mesh.ARRAY_INDEX] = folge
	var stoff := ShaderMaterial.new()
	stoff.shader = load("res://shaders/road_marks.gdshader")
	for p: String in ["albedo_arr", "normal_arr", "rh_arr", "noise_tex"]:
		stoff.set_shader_parameter(p, t.material.get_shader_parameter(p))
	stoff.render_priority = 1
	knoten.add_child(_flaeche("Markierung", felder, stoff, 160.0))


## Breite und Höhe eines Strauchmodells, damit die Liste Meter nennen kann
static func _groesse(modell: String) -> Vector2:
	var stufen := TreeModels.raw_lods(modell)
	if stufen.is_empty():
		return Vector2.ZERO
	var k: AABB = (stufen[0] as Mesh).get_aabb()
	return Vector2(maxf(k.size.x, k.size.z), k.end.y)


## Zaunfeld aus Rundstäben zwischen zwei Holmen, Pfosten am Feldanfang. Nah als Netz, fern als Karte wie bei den Vorgärten
static func _zaunnetze() -> Array:
	_schloss.lock()
	if _zaunnetz.is_empty():
		var f := 1.0 / FELD
		var eisen := Vorgarten._stoff("", 0.55, 0.35)
		var g := Vorgarten.Netz.new()
		for i in 20:
			g.stab((i + 0.5) / 20.0 - 0.5, 0.07, ZAUN_HOCH, 0.018 * f, 0.018, 0.0)
		for y: float in [0.16, ZAUN_HOCH - 0.14]:
			g.kasten(Vector3(0, y, 0), Vector3(1.0, 0.040, 0.012))
		g.kasten(Vector3(-0.5, ZAUN_HOCH * 0.5, 0), Vector3(0.055 * f, ZAUN_HOCH + 0.04, 0.055))
		var karte := Vorgarten.Netz.new()
		karte.karte(0.07, ZAUN_HOCH)
		var muster := func(x: float, h: float) -> bool:
			return absf(fposmod(x / FELD * 20.0, 1.0) - 0.5) * FELD / 20.0 < 0.012 or absf(h - 0.16) < 0.022 or absf(h - ZAUN_HOCH + 0.14) < 0.022 or x < 0.03 or x > FELD - 0.03
		var ende := Vorgarten.Netz.new()
		ende.kasten(Vector3(0, ZAUN_HOCH * 0.5, 0), Vector3(0.055, ZAUN_HOCH + 0.04, 0.055))
		_zaunnetz = [g.fertig(eisen), karte.fertig(Vorgarten._karte(0.07, ZAUN_HOCH, muster)), ende.fertig(eisen)]
	var m := _zaunnetz
	_schloss.unlock()
	return m


## Stabzäune: [Farbe, Höhe, [x, z, ...]]. Je Zug drei Instanzen, die Felder folgen dem Gelände
static func _stabzaun(knoten: Node3D, hoehe: Callable, zuege: Array) -> void:
	if zuege.is_empty():
		return
	var netze := _zaunnetze()
	var fest := StaticBody3D.new()
	for z: Array in zuege:
		var hoch: float = z[1]
		var c: Array = z[2]
		var farbe: Color = ZAUNFARBE[z[0]]
		var felder: Array = []
		var pfosten: Array = []
		var toene: Array = []
		var mitte := Vector3.ZERO
		for i in range(0, c.size() - 2, 2):
			var a := Vector2(c[i], c[i + 1])
			var b := Vector2(c[i + 2], c[i + 3])
			var n := maxi(1, roundi(a.distance_to(b) / FELD))
			for k in n:
				var p := a.lerp(b, float(k) / n)
				var q := a.lerp(b, float(k + 1) / n)
				var yp: float = hoehe.call(p.x, p.y)
				var yq: float = hoehe.call(q.x, q.y)
				var d := (q - p).normalized()
				var m := Vector3((p.x + q.x) * 0.5, (yp + yq) * 0.5, (p.y + q.y) * 0.5)
				felder.append(Transform3D(Basis(Vector3(q.x - p.x, yq - yp, q.y - p.y), Vector3(0, hoch / ZAUN_HOCH, 0), Vector3(-d.y, 0, d.x)), m))
				toene.append(Vorgarten._ton(farbe, lerpf(0.86, 1.08, TreeModels.hash01(m.x, m.z))))
				mitte += m
			pfosten.append(Transform3D(Basis.from_scale(Vector3(1, hoch / ZAUN_HOCH, 1)), Vector3(b.x, hoehe.call(b.x, b.y), b.y)))
			var laenge := a.distance_to(b)
			var cs := CollisionShape3D.new()
			var form := BoxShape3D.new()
			form.size = Vector3(laenge, hoch + 0.6, 0.08)
			var o := (a + b) * 0.5
			cs.shape = form
			cs.transform = Transform3D(Basis(Vector3.UP, atan2(a.y - b.y, b.x - a.x)), Vector3(o.x, hoehe.call(o.x, o.y) + hoch * 0.5 - 0.3, o.y))
			fest.add_child(cs)
		for k in 3:
			var xfs: Array = pfosten if k == 2 else felder
			var mi := Vorgarten._instanz(netze[k], true)
			var farben: Array = []
			farben.resize(xfs.size())
			farben.fill(farbe)
			RenderUtil.fill_multimesh(mi.multimesh, xfs, Transform3D.IDENTITY, farben if k == 2 else toene)
			mi.visibility_range_end = (SICHT_ZAUN if k == 1 else ZAUN_NAH + 6.0) + RenderUtil.half_extent(xfs)
			if k == 0:
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			knoten.add_child(mi)
	knoten.add_child(fest)


## Mauern und Tafeln: [Farbe, y unten, y oben, Dicke, x, z, x, z], in Stücken um 3 m am Gelände entlang. Je Farbe und Feld ein Netz
static func _kaesten(knoten: Node3D, t: Terrain, liste: Array) -> void:
	var je := {}
	var fest := StaticBody3D.new()
	for e: Array in liste:
		var a := Vector2(e[4], e[5])
		var b := Vector2(e[6], e[7])
		var d := (b - a).normalized()
		var quer := Vector3(-d.y, 0, d.x) * float(e[3]) * 0.5
		var tafel: bool = float(e[1]) > 0.0      # Tafeln sitzen auf einer Mauer und bleiben waagerecht
		var feld := [e[0], floori(a.x / TEILFELD), floori(a.y / TEILFELD)]
		if not je.has(feld):
			je[feld] = Vorgarten.Netz.new()
		var netz: Vorgarten.Netz = je[feld]
		var n := 1 if tafel else maxi(1, roundi(a.distance_to(b) / 3.0))
		for k in n:
			var p := a.lerp(b, float(k) / n)
			var q := a.lerp(b, float(k + 1) / n)
			var yp := t.height_at(p.x, p.y)
			var yq := t.height_at(q.x, q.y)
			var u0 := Vector3(p.x, yp + float(e[1]), p.y)
			var u1 := Vector3(q.x, yq + float(e[1]), q.y)
			var o0 := Vector3(p.x, yp + float(e[2]), p.y)
			var o1 := Vector3(q.x, yq + float(e[2]), q.y)
			var vorn := quer.normalized()
			netz.viereck(u0 + quer, o0 + quer, o1 + quer, u1 + quer, vorn)
			netz.viereck(u1 - quer, o1 - quer, o0 - quer, u0 - quer, -vorn)
			netz.viereck(o0 + quer, o0 - quer, o1 - quer, o1 + quer, Vector3.UP)
			if k == 0:
				netz.viereck(u0 - quer, o0 - quer, o0 + quer, u0 + quer, Vector3(-d.x, 0, -d.y))
			if k == n - 1:
				netz.viereck(u1 + quer, o1 + quer, o1 - quer, u1 - quer, Vector3(d.x, 0, d.y))
			if not tafel:
				var cs := CollisionShape3D.new()
				var form := BoxShape3D.new()
				form.size = Vector3(p.distance_to(q), float(e[2]) + 0.3, e[3])
				cs.shape = form
				cs.transform = Transform3D(Basis(Vector3.UP, atan2(p.y - q.y, q.x - p.x)), (u0 + o1) * 0.5 + Vector3(0, -0.05, 0))
				fest.add_child(cs)
	for feld: Array in je:
		var farbe: String = feld[0]
		var stoff := Vorgarten._stoff(WAND[farbe][0], 0.55, 0.1)
		stoff.albedo_color = (WAND[farbe][1] as Color).linear_to_srgb()
		var mi := MeshInstance3D.new()
		mi.name = "Mauer_%s_%d_%d" % feld
		mi.mesh = (je[feld] as Vorgarten.Netz).fertig(stoff)
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		mi.visibility_range_end = SICHT_ZAUN + RenderUtil.mesh_half(mi.mesh)
		knoten.add_child(mi)
	knoten.add_child(fest)


## Tiefgaragenzufahrten: Mauern [Dicke, hinterfüllt, Geländer, [x, z, Fuß, Krone, ...]] mit der Luftseite links der Laufrichtung, dazu das Tor
## [x, z, Richtung nach außen, Breite, Fuß, Höhe]. Das Gelände hat 1 m Raster und kann nicht senkrecht springen. Deshalb senkt city["height_caps"]
## die Punkte bis hinter die Mauer mit ab, und ein Streifen aus dem Bodenmaterial deckt den Graben dahinter zu
static func _rampen(knoten: Node3D, t: Terrain, liste: Array) -> void:
	if liste.is_empty():
		return
	var fest := StaticBody3D.new()
	for r: Dictionary in liste:
		var netz := Vorgarten.Netz.new()
		var erde := PackedVector3Array()
		for m: Array in r["mauern"]:
			_stuetzmauer(knoten, fest, t, m, netz, erde)
		if not (r["tor"] as Array).is_empty():
			var tor := Vorgarten.Netz.new()
			_tor(r["tor"], tor)
			_mauernetz(knoten, "Tor", tor, "", TOR)
		_mauernetz(knoten, "Stuetzmauer", netz, WAND["beton"][0], WAND["beton"][1])
		if erde.is_empty():
			continue
		var n := PackedVector3Array()
		var c := PackedColorArray()
		for i in range(0, erde.size(), 3):
			var auf := (erde[i + 2] - erde[i]).cross(erde[i + 1] - erde[i]).normalized()
			n.append_array([auf, auf, auf])
		c.resize(erde.size())
		c.fill(Color(1, 1, 0, 0))              # terrain.gdshader: eigene Höhe, gewöhnlicher Bodenbelag
		var arr: Array = []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = erde
		arr[Mesh.ARRAY_NORMAL] = n
		arr[Mesh.ARRAY_COLOR] = c
		var mi := _flaeche("Hinterfuellung", arr, t.material, SICHT_ZAUN)
		mi.visibility_range_end += RenderUtil.mesh_half(mi.mesh)
		knoten.add_child(mi)
		var form := ConcavePolygonShape3D.new()
		form.set_faces(erde)
		var cs := CollisionShape3D.new()
		cs.shape = form
		fest.add_child(cs)
	knoten.add_child(fest)


static func _mauernetz(knoten: Node3D, nm: String, netz: Vorgarten.Netz, art: String, farbe: Color) -> void:
	var stoff := Vorgarten._stoff(art, 0.55, 0.1)
	stoff.albedo_color = farbe.linear_to_srgb()
	var mi := MeshInstance3D.new()
	mi.name = nm
	mi.mesh = netz.fertig(stoff)
	mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	mi.visibility_range_end = SICHT_ZAUN + RenderUtil.mesh_half(mi.mesh)
	knoten.add_child(mi)


static func _stuetzmauer(knoten: Node3D, fest: StaticBody3D, t: Terrain, m: Array, netz: Vorgarten.Netz, erde: PackedVector3Array) -> void:
	var dick: float = m[0]
	var p: Array = m[3]
	var n := p.size() / 4
	var ort := func(k: int) -> Vector2: return Vector2(p[k * 4], p[k * 4 + 1])
	var quer: Array[Vector2] = []              # Gehrung an jedem Knick, zur Luftseite
	for k in n:
		var vor: Vector2 = (ort.call(mini(k + 1, n - 1)) - ort.call(mini(k, n - 2))).normalized()
		var her: Vector2 = (ort.call(maxi(k, 1)) - ort.call(maxi(k - 1, 0))).normalized()
		var d := (vor + her).normalized()
		quer.append(Vector2(-d.y, d.x) / maxf(d.dot(vor), 0.5))
	var punkt := func(k: int, ab: float, y: float) -> Vector3:
		var q: Vector2 = ort.call(k) - quer[k] * ab
		return Vector3(q.x, y, q.y)
	var grund: Array[float] = []               # Boden hinter der Mauer am äußeren Rand des Streifens
	for k in n:
		var q: Vector3 = punkt.call(k, dick + HINTERFUELLT, 0.0)
		grund.append(clampf(t.height_at(q.x, q.z), float(p[k * 4 + 3]) - 0.7, float(p[k * 4 + 3]) - 0.05) + 0.01)
	for k in n - 1:
		var u0: float = p[k * 4 + 2]
		var u1: float = p[k * 4 + 6]
		var o0: float = p[k * 4 + 3]
		var o1: float = p[k * 4 + 7]
		var a: Vector2 = ort.call(k)
		var b: Vector2 = ort.call(k + 1)
		var d := (b - a).normalized()
		var vorn := Vector3(-d.y, 0, d.x)
		netz.viereck(punkt.call(k, 0.0, u0), punkt.call(k, 0.0, o0), punkt.call(k + 1, 0.0, o1), punkt.call(k + 1, 0.0, u1), vorn)
		netz.viereck(punkt.call(k + 1, dick, o1 - 0.8), punkt.call(k + 1, dick, o1), punkt.call(k, dick, o0), punkt.call(k, dick, o0 - 0.8), -vorn)
		netz.viereck(punkt.call(k, 0.0, o0), punkt.call(k, dick, o0), punkt.call(k + 1, dick, o1), punkt.call(k + 1, 0.0, o1), Vector3.UP)
		if k == 0:
			netz.viereck(punkt.call(0, dick, u0), punkt.call(0, dick, o0), punkt.call(0, 0.0, o0), punkt.call(0, 0.0, u0), Vector3(-d.x, 0, -d.y))
		if k == n - 2:
			netz.viereck(punkt.call(n - 1, 0.0, u1), punkt.call(n - 1, 0.0, o1), punkt.call(n - 1, dick, o1), punkt.call(n - 1, dick, u1), Vector3(d.x, 0, d.y))
		var form := BoxShape3D.new()
		var unten := minf(u0, u1)
		form.size = Vector3(a.distance_to(b), minf(o0, o1) - unten, dick)
		var cs := CollisionShape3D.new()
		cs.shape = form
		var mitte := (a + b) * 0.5 - Vector2(-d.y, d.x) * dick * 0.5
		cs.transform = Transform3D(Basis(Vector3.UP, atan2(a.y - b.y, b.x - a.x)), Vector3(mitte.x, unten + form.size.y * 0.5, mitte.y))
		fest.add_child(cs)
		if int(m[1]) == 1:
			var i0: Vector3 = punkt.call(k, dick, o0 - KRONE)
			var i1: Vector3 = punkt.call(k + 1, dick, o1 - KRONE)
			var a0: Vector3 = punkt.call(k, dick + HINTERFUELLT, grund[k])
			var a1: Vector3 = punkt.call(k + 1, dick + HINTERFUELLT, grund[k + 1])
			erde.append_array([i0, a0, a1, i0, a1, i1])
	if int(m[2]) == 1:
		var linie: Array = []
		for k in n:
			var q: Vector3 = punkt.call(k, dick * 0.5, 0.0)
			linie.append_array([q.x, q.z])
		_stabzaun(knoten, func(x: float, z: float) -> float: return _krone(p, Vector2(x, z)), [["grau", 1.0, linie]])


## Höhe der Mauerkrone an der Stelle q, gemessen am nächsten Punkt der Mauerlinie
static func _krone(p: Array, q: Vector2) -> float:
	var nah := INF
	var y := 0.0
	for k in range(0, p.size() - 4, 4):
		var a := Vector2(p[k], p[k + 1])
		var b := Vector2(p[k + 4], p[k + 5])
		var c := Geometry2D.get_closest_point_to_segment(q, a, b)
		if c.distance_squared_to(q) < nah:
			nah = c.distance_squared_to(q)
			y = lerpf(p[k + 3], p[k + 7], a.distance_to(c) / maxf(a.distance_to(b), 0.01))
	return y


## Garagentor als flache Tafel mit Rahmen, 3 cm vor der Wand. Von der Straße aus verdeckt es das Haus
static func _tor(o: Array, netz: Vorgarten.Netz) -> void:
	var aussen := Vector3(o[2], 0, o[3])
	var laengs := Vector3(-aussen.z, 0, aussen.x)
	var fuss := Vector3(o[0], o[5], o[1])
	var halb := float(o[4]) * 0.5
	var hoch: float = o[6]
	var tafel := func(x0: float, x1: float, y0: float, y1: float, vor: float) -> void:
		var e := func(x: float, y: float) -> Vector3: return fuss + laengs * x + Vector3(0, y, 0) + aussen * vor
		netz.viereck(e.call(x1, y0), e.call(x1, y1), e.call(x0, y1), e.call(x0, y0), aussen)
	tafel.call(-halb, halb, 0.0, hoch, 0.03)
	for s: float in [-1.0, 1.0]:
		tafel.call(minf(s * halb, s * (halb + 0.08)), maxf(s * halb, s * (halb + 0.08)), 0.0, hoch + 0.08, 0.05)
	tafel.call(-halb, halb, hoch, hoch + 0.08, 0.05)


## Runde Pflanzkübel aus dunklem Beton, 42 cm im Durchmesser
static func _kuebel(knoten: Node3D, t: Terrain, liste: Array) -> void:
	if liste.is_empty():
		return
	var rund := CylinderMesh.new()
	rund.top_radius = 0.22
	rund.bottom_radius = 0.17
	rund.height = 0.46
	rund.radial_segments = 20
	rund.rings = 1
	var stoff := Vorgarten._stoff("concrete", 0.9)
	stoff.vertex_color_use_as_albedo = false
	stoff.albedo_color = Color(0.20, 0.20, 0.20)
	rund.material = stoff
	for p: Array in liste:
		var mi := MeshInstance3D.new()
		mi.mesh = rund
		mi.position = Vector3(p[0], t.height_at(p[0], p[1]) + 0.22, p[1])
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		mi.visibility_range_end = 90.0
		knoten.add_child(mi)


## Mülltonnen: Korpus dunkelgrau, Deckel in der Farbe der Abfallart. street_life.gd kennt nur eine Farbe je Modell, deshalb eigene Instanzen
static func _tonnen(knoten: Node3D, t: Terrain, tonnen: Array) -> void:
	if tonnen.is_empty():
		return
	var korpus := StandardMaterial3D.new()
	korpus.albedo_color = Color(0.050, 0.052, 0.055).linear_to_srgb()
	korpus.roughness = 0.62
	var deckel := {}
	for k: String in TONNEN:
		var m := korpus.duplicate() as StandardMaterial3D
		m.albedo_color = (TONNEN[k] as Color).linear_to_srgb()
		deckel[k] = m
	var fest := StaticBody3D.new()
	var form := BoxShape3D.new()
	form.size = Vector3(0.58, 1.04, 0.76)
	for e: Array in tonnen:
		var schief := (TreeModels.hash01(e[0], e[1]) - 0.5) * 0.16
		var xf := Transform3D(Basis(Vector3.UP, float(e[2]) + schief), Vector3(e[0], t.height_at(e[0], e[1]), e[1]))
		for teil: Dictionary in StreetLife.parts("bin_wheelie"):
			var mi := MeshInstance3D.new()
			mi.mesh = teil["mesh"]
			mi.transform = xf * (teil["xf"] as Transform3D)
			mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			mi.visibility_range_end = 120.0
			for i in mi.mesh.get_surface_count():
				var nm := String(mi.mesh.surface_get_material(i).resource_name)
				if nm == "Lid":
					mi.set_surface_override_material(i, deckel[e[3]])
				elif nm.begins_with("Paint") or nm == "":
					mi.set_surface_override_material(i, korpus)
			knoten.add_child(mi)
		var cs := CollisionShape3D.new()
		cs.shape = form
		cs.transform = xf.translated_local(Vector3(0.0, 0.52, 0.0))
		fest.add_child(cs)
	knoten.add_child(fest)


# ---- Conertplatz ----------------------------------------------------------------------------------------------------------------

## Bäume, Bänke und Tischtennisplatte des Parks in die Kartendaten eintragen
static func _parkdaten(city: Dictionary, d: Dictionary) -> void:
	if d.is_empty():
		return
	var weg: Array = d["baeume_weg"]
	city["trees"] = (city["trees"] as Array).filter(func(b: Array) -> bool:
		return not weg.any(func(q: Array) -> bool: return absf(float(b[0]) - float(q[0])) < 0.3 and absf(float(b[1]) - float(q[1])) < 0.3))
	for b: Array in d["baeume_neu"]:
		(city["trees"] as Array).append([b[0], b[1], b[2], b[3], 0, b[4], ""])
	for m: Array in city.get("life", {}).get("furniture", []):
		if m[0] == "bench":
			for q: Array in d["baenke"]:
				if absf(float(m[1]) - float(q[0])) < 0.5 and absf(float(m[2]) - float(q[1])) < 0.5:
					m[3] = q[2]
	var sport: Dictionary = city.get("sports", {})
	if sport.has("pitches"):
		for p: Array in d["platten"]:
			(sport["pitches"] as Array).append([5, p[0], p[1], p[2], 2.74, 1.52])


## Umrisse der ergänzten Häuser mit Abstand, im Format von GroundCover.haeuser_sperren
static func _umrisse(city: Dictionary) -> Array:
	var aus: Array = []
	for b: Dictionary in city.get("buildings", []):
		if not String(b.get("gid", "")).begins_with("DESNATosm") or b.get("stacked", false) or (b.get("rings", []) as Array).is_empty():
			continue
		var ring := PackedVector2Array()
		for p: Array in b["rings"][0]:
			ring.append(Vector2(p[0], p[1]))
		for r: PackedVector2Array in Geometry2D.offset_polygon(ring, UM_HAUS):
			aus.append([Array(r).map(func(p: Vector2) -> Array: return [p.x, p.y])])
	return aus


static func _park(tile: Tile, d: Dictionary) -> void:
	if d.is_empty() or World.quitting:
		return
	var t := tile.terrain
	# Unter den Kronen gälte der Rasen sonst als Waldboden mit Farn und Totholz, auf Wegen und im Sand wächst nichts
	var bewuchs: GDScript = load("res://scripts/ground_cover.gd")      # über load, weil das dritte Argument nicht in jeder Arbeitskopie bekannt ist
	bewuchs.call("haeuser_sperren", t, (d["rasen"] as Array).map(func(r: Array) -> Array: return [r]), Color(1, 0, 1))
	GroundCover.haeuser_sperren(t, (d["wege"] as Array) + (d["kahl"] as Array).map(func(r: Array) -> Array: return [r]) + [[d["beet"]]])
	var knoten := Node3D.new()
	knoten.name = "Conertplatz"
	tile._mods.append(knoten)
	var fest := StaticBody3D.new()
	knoten.add_child(fest)
	_geraete(knoten, fest, t, d["geraete"])
	_dreibein(knoten, fest, t, d["dreibein"])
	_kaesten(knoten, t, d["kanten"])
	preload("res://scripts/park_gardens.gd").hecken(knoten, t, d["hecken"], SICHT_HECKE)
	var gruen := {}
	for p: Array in d["straeucher"]:
		var masse := _groesse(p[0])
		if masse.y < 0.1:
			continue
		var feld := [p[0], floori(float(p[1]) / 32.0), floori(float(p[2]) / 32.0)]
		if not gruen.has(feld):
			gruen[feld] = []
		var dreh := Basis(Vector3.UP, TreeModels.hash01(p[1], p[2]) * TAU) * Basis.from_scale(Vector3(float(p[3]) / masse.x, float(p[4]) / masse.y, float(p[3]) / masse.x))
		(gruen[feld] as Array).append(Transform3D(dreh, Vector3(p[1], t.height_at(p[1], p[2]) - 0.05, p[2])))
	for feld: Array in gruen:
		GroundCover.add_shrubs(knoten, feld[0], gruen[feld], RenderUtil.half_extent(gruen[feld]) + 4.0, SICHT_HECKE)
	# Rundes Blumenbeet im Rondell. Ohne die geschnittene Kante, die park_beds.gd sonst darum zieht: Das Foto zeigt nur Erde und Blumen
	var beete := load(BEETE) as GDScript if ResourceLoader.exists(BEETE) else null
	if beete != null:
		var ring := PackedVector2Array()
		for p: Array in d["beet"]:
			ring.append(Vector2(p[0], p[1]))
		beete.call("_erde", knoten, t, ring)
		beete.call("_blumen", knoten, t, ring, PackedVector2Array(), true)


## Spielgeräte und Findlinge: [Modell, x, z, Gier, Maßstab], Netze und Stoßkörper aus loebtau_sued.gd
static func _geraete(knoten: Node3D, fest: StaticBody3D, t: Terrain, liste: Array) -> void:
	var sued := load(SUED) as GDScript if ResourceLoader.exists(SUED) else null
	if sued == null:
		return
	var koerper: Dictionary = sued.get_script_constant_map().get("FEST", {})
	for g: Array in liste:
		var netz: Mesh = sued.call("_netz", g[0])
		if netz == null:
			continue
		var mi := MeshInstance3D.new()
		mi.mesh = netz
		mi.transform = Dressing.ground_xf(t, g[1], g[2], g[3]).scaled_local(Vector3.ONE * float(g[4]))
		mi.visibility_range_end = SICHT_PARK
		mi.visibility_range_end_margin = SICHT_PARK * 0.12
		mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
		knoten.add_child(mi)
		if koerper.has(g[0]):
			var halb: Vector3 = koerper[g[0]]
			var form := BoxShape3D.new()
			form.size = Vector3(halb.x * 2.0, halb.y, halb.z * 2.0)
			var cs := CollisionShape3D.new()
			cs.shape = form
			cs.transform = mi.transform * Transform3D(Basis(), Vector3(0.0, halb.y * 0.5, 0.0))
			fest.add_child(cs)


## Klettergerät auf dem Spielplatz Süd: rotes Dreibein aus Stahlrohr mit Mast in der Mitte. Mehr zeigt das Foto nicht, Netze oder Seile bleiben weg
static func _dreibein(knoten: Node3D, fest: StaticBody3D, t: Terrain, o: Array) -> void:
	var stoffe: Array = [Color(0.42, 0.030, 0.028), Color(0.40, 0.41, 0.42)].map(func(c: Color) -> StandardMaterial3D:
		var m := StandardMaterial3D.new()
		m.albedo_color = c.linear_to_srgb()
		m.roughness = 0.38
		m.metallic = 0.1
		return m)
	var hoch: float = DREIBEIN[0]
	var fuss := Vector3(o[0], t.height_at(o[0], o[1]), o[1])
	var kopf := fuss + Vector3(0.0, hoch, 0.0)
	var rohre: Array = [[fuss - Vector3(0.0, 0.2, 0.0), kopf - Vector3(0.0, 0.1, 0.0), 0.045, 1]]
	for i in 3:
		var w := float(o[2]) + TAU * i / 3.0
		var unten := fuss + Vector3(sin(w), 0.0, cos(w)) * float(DREIBEIN[1])
		unten.y = t.height_at(unten.x, unten.z) - 0.2
		rohre.append([unten, kopf, 0.055, 0])
	for r: Array in rohre:
		var a: Vector3 = r[0]
		var b: Vector3 = r[1]
		var rohr := CylinderMesh.new()
		rohr.top_radius = r[2]
		rohr.bottom_radius = r[2]
		rohr.height = a.distance_to(b)
		rohr.radial_segments = 12
		rohr.rings = 1
		rohr.material = stoffe[r[3]]
		var y := (b - a).normalized()
		var x := y.cross(Vector3.RIGHT if absf(y.x) < 0.9 else Vector3.BACK).normalized()
		var mi := MeshInstance3D.new()
		mi.mesh = rohr
		mi.transform = Transform3D(Basis(x, y, x.cross(y)), (a + b) * 0.5)
		mi.visibility_range_end = SICHT_PARK
		knoten.add_child(mi)
		var form := CylinderShape3D.new()
		form.radius = 0.08
		form.height = rohr.height
		var cs := CollisionShape3D.new()
		cs.shape = form
		cs.transform = mi.transform
		fest.add_child(cs)
	var kugel := SphereMesh.new()
	kugel.radius = 0.16
	kugel.height = 0.26
	kugel.radial_segments = 16
	kugel.rings = 8
	kugel.material = stoffe[0]
	var oben := MeshInstance3D.new()
	oben.mesh = kugel
	oben.position = kopf
	oben.visibility_range_end = SICHT_PARK
	knoten.add_child(oben)
