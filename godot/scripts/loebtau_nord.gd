extends RefCounted
## Löbtau Nord: Grumbacher Straße, Burgkstraße, Altlöbtau, Wernerstraße, Conertplatz und Kesselsdorfer Straße. Aufgerufen von loebtau.gd.
##
## Die Karte kennt etliche Neubauten nicht einmal als Klotz (Grumbacher Straße 22 bis 25, Gohliser Straße 32 bis 36, Kesselsdorfer Straße 15)
## und führt dafür Schuppen, die längst abgerissen sind. tools/loebtau/nord/neubau.py legt beides je Kachel fest: Grundriss aus OpenStreetMap,
## Höhe und Staffelgeschoss aus dem Oberflächenmodell DOM1. Die neuen Teile haben das Kartenformat und durchlaufen danach denselben
## Fassadenbau wie alle anderen Häuser.
##
## Belegte Eckhäuser und Denkmale (Burgkstraße 15 bis 39 und Nachbarn) haben eigene Modelle: tools/loebtau/nord/haeuser.py, Verzeichnis
## modelle.json {Kachel: [{datei, ort, weg}]}; modelle_ecke.json gleicher Form führt Grumbacher Straße 20 und das Eckhaus gegenüber.
## Stufen und Kollision setzt StadtteilBauten. Der Straßenraum beider Straßen steht in loebtau_burgk.gd und wird von hier aus gerufen.

const DIR := "res://assets/models/loebtau/nord/"
static var enabled := not OS.has_environment("MAP44_OHNE_LOEBTAU_NORD")      # aus nur für Vergleichsbilder


# Werkstoffe, die StadtteilBauten nicht führt. Steinflächen wie dort: Farben linear [hell, mittel, dunkel] und abweichende Parameter
const STEIN := {
	# Klinkertöne an den Fotos gemessen, bezogen auf den Sandstein daneben: vorherrschend ist ein dunkles, leicht bläuliches Rot
	"KlinkerDunkel": [[0.300, 0.096, 0.080], [0.235, 0.072, 0.060], [0.120, 0.044, 0.038], {"ton": 0.16, "neu": 0.0}],
	"KlinkerHell": [[0.385, 0.130, 0.118], [0.310, 0.104, 0.094], [0.165, 0.062, 0.056], {"ton": 0.16, "neu": 0.0}],
	"KlinkerZiegel": [[0.380, 0.082, 0.052], [0.310, 0.064, 0.042], [0.160, 0.040, 0.030], {"ton": 0.16, "neu": 0.0}],
	"KlinkerOrange": [[0.430, 0.155, 0.085], [0.350, 0.124, 0.068], [0.180, 0.070, 0.046], {"ton": 0.16, "neu": 0.0}],
	"KlinkerHonig": [[0.480, 0.280, 0.105], [0.395, 0.225, 0.085], [0.205, 0.120, 0.054], {"ton": 0.16, "neu": 0.0}],
	"KlinkerApricot": [[0.520, 0.255, 0.120], [0.430, 0.205, 0.098], [0.225, 0.112, 0.060], {"ton": 0.16, "neu": 0.0}],
	"Werkstein": [[0.580, 0.470, 0.315], [0.470, 0.378, 0.250], [0.205, 0.170, 0.124], {"fuge": 0.005, "bosse": 0.0, "quader": Vector2(0.95, 0.36), "ton": 0.10, "neu": 0.0}],
	"Putz39": [[0.420, 0.370, 0.285], [0.335, 0.292, 0.222], [0.165, 0.145, 0.112], {"fuge": 0.0, "korn": 0.6, "ton": 0.0, "neu": 0.0}],
	"Dachbahn": [[0.460, 0.450, 0.420], [0.390, 0.380, 0.355], [0.220, 0.215, 0.200], {"fuge": 0.0, "korn": 0.5, "ton": 0.0, "neu": 0.0}],
	# Graubraune Dachsteine der Grumbacher Straße 35 nach den Orthophotos 2012 bis 2025
	"Dachstein": [[0.215, 0.180, 0.158], [0.170, 0.142, 0.125], [0.086, 0.073, 0.065], {"fuge": 0.006, "bosse": 0.012, "quader": Vector2(0.30, 0.33), "ton": 0.22, "rau": 0.90, "neu": 0.0}],
	# Neubauten nach 2018 (Grumbacher Straße 22 bis 25, Burgkstraße 10): Töne nach dem Orthophoto 2025/26
	"Putzweiss": [[0.740, 0.730, 0.700], [0.660, 0.650, 0.620], [0.400, 0.395, 0.380], {"fuge": 0.0, "korn": 0.3, "ton": 0.0, "neu": 1.0}],
	"Putzgrau": [[0.300, 0.315, 0.320], [0.255, 0.268, 0.274], [0.150, 0.158, 0.162], {"fuge": 0.0, "korn": 0.3, "ton": 0.0, "neu": 1.0}],
	"Putzbraun": [[0.135, 0.108, 0.104], [0.112, 0.089, 0.086], [0.062, 0.050, 0.048], {"fuge": 0.0, "korn": 0.35, "ton": 0.0, "neu": 1.0}],
	"Kiesbraun": [[0.255, 0.205, 0.172], [0.205, 0.163, 0.137], [0.115, 0.092, 0.078], {"fuge": 0.0, "korn": 1.0, "ton": 0.0, "neu": 0.0}],
	"Gruendach": [[0.310, 0.385, 0.235], [0.255, 0.320, 0.190], [0.140, 0.180, 0.105], {"fuge": 0.0, "korn": 1.0, "ton": 0.0, "neu": 0.0}],
	"Substrat": [[0.370, 0.215, 0.155], [0.300, 0.172, 0.122], [0.160, 0.094, 0.068], {"fuge": 0.0, "korn": 1.0, "ton": 0.0, "neu": 0.0}],
	# Töne nach den Fotos vom April und Juni 2022
	"PutzZiegel": [[0.480, 0.122, 0.052], [0.420, 0.105, 0.044], [0.235, 0.066, 0.032], {"fuge": 0.0, "korn": 0.3, "ton": 0.0, "neu": 1.0}],
	"Putzcreme": [[0.610, 0.530, 0.425], [0.530, 0.460, 0.370], [0.300, 0.262, 0.212], {"fuge": 0.0, "korn": 0.35, "ton": 0.0, "neu": 1.0}],
	"PutzLaub": [[0.285, 0.410, 0.185], [0.238, 0.345, 0.153], [0.130, 0.185, 0.088], {"fuge": 0.0, "korn": 0.35, "ton": 0.0, "neu": 1.0}],
	"PutzTanne": [[0.078, 0.160, 0.082], [0.064, 0.132, 0.068], [0.036, 0.072, 0.040], {"fuge": 0.0, "korn": 0.35, "ton": 0.0, "neu": 1.0}],
	"Putzorange": [[0.540, 0.225, 0.058], [0.460, 0.188, 0.048], [0.255, 0.108, 0.032], {"fuge": 0.0, "korn": 0.35, "ton": 0.0, "neu": 1.0}],
	"Putzlachs": [[0.640, 0.375, 0.260], [0.560, 0.325, 0.225], [0.320, 0.188, 0.132], {"fuge": 0.0, "korn": 0.35, "ton": 0.0, "neu": 1.0}],
	"Putzocker": [[0.640, 0.400, 0.145], [0.560, 0.345, 0.122], [0.320, 0.200, 0.080], {"fuge": 0.0, "korn": 0.35, "ton": 0.0, "neu": 0.0}],
	"PutzSonne": [[0.690, 0.575, 0.177], [0.600, 0.498, 0.150], [0.335, 0.276, 0.092], {"fuge": 0.0, "korn": 0.35, "ton": 0.0, "neu": 0.0}],      # Grumbacher Straße 20, am Foto von 2019 geeicht
	"Naturstein": [[0.590, 0.535, 0.440], [0.485, 0.438, 0.355], [0.225, 0.202, 0.166], {"fuge": 0.005, "bosse": 0.0, "quader": Vector2(1.10, 0.42), "ton": 0.12, "neu": 0.0}],
	"Schieferplatte": [[0.112, 0.120, 0.120], [0.086, 0.093, 0.093], [0.046, 0.050, 0.050], {"fuge": 0.004, "bosse": 0.0, "quader": Vector2(0.92, 0.46), "ton": 0.20, "neu": 1.0}],
	"PutzMint": [[0.670, 0.735, 0.690], [0.590, 0.650, 0.610], [0.360, 0.400, 0.375], {"fuge": 0.0, "korn": 0.5, "ton": 0.0, "neu": 1.0}],
	"PutzApricot": [[0.720, 0.560, 0.430], [0.630, 0.485, 0.370], [0.370, 0.285, 0.220], {"fuge": 0.0, "korn": 0.35, "ton": 0.0, "neu": 1.0}],
	"PutzGruen": [[0.365, 0.440, 0.275], [0.300, 0.368, 0.226], [0.160, 0.192, 0.124], {"fuge": 0.0, "korn": 0.4, "ton": 0.0, "neu": 0.0}],
}
# Glatte Werkstoffe: [Farbe linear, Rauheit, Metall]
const GLATT := {
	"Fenstergruen": [Color(0.045, 0.165, 0.120), 0.5, 0.0], "Fensterdunkel": [Color(0.050, 0.022, 0.016), 0.5, 0.0], "Tuergruen": [Color(0.018, 0.072, 0.046), 0.5, 0.0],
	"Tuerblau": [Color(0.028, 0.060, 0.140), 0.5, 0.0], "Gittergrau": [Color(0.330, 0.350, 0.345), 0.5, 0.2], "Gittergruen": [Color(0.045, 0.150, 0.110), 0.5, 0.2],
	"Ladengrau": [Color(0.075, 0.082, 0.088), 0.55, 0.0], "Fensterocker": [Color(0.420, 0.225, 0.045), 0.5, 0.0], "Ladengruen": [Color(0.060, 0.155, 0.065), 0.55, 0.0], "Holzbraun": [Color(0.068, 0.040, 0.032), 0.6, 0.0], "Fensterblau": [Color(0.055, 0.125, 0.300), 0.5, 0.0], "Gittercreme": [Color(0.560, 0.490, 0.300), 0.5, 0.1],
	"Fenstertuerkis": [Color(0.045, 0.235, 0.190), 0.5, 0.0], "Fensterazur": [Color(0.060, 0.290, 0.460), 0.5, 0.0], "Ladenblau": [Color(0.030, 0.150, 0.330), 0.55, 0.0], "Tuerkoralle": [Color(0.480, 0.125, 0.085), 0.5, 0.0],
	"Attika": [Color(0.600, 0.585, 0.545), 0.6, 0.0], "Attikagrau": [Color(0.330, 0.350, 0.355), 0.55, 0.0], "Blechgrau": [Color(0.330, 0.345, 0.340), 0.5, 0.0],
	"Blechgruen": [Color(0.440, 0.560, 0.345), 0.5, 0.0], "Dachhell": [Color(0.440, 0.450, 0.440), 0.6, 0.0], "Diele": [Color(0.285, 0.190, 0.140), 0.75, 0.0], "Bretterhell": [Color(0.500, 0.275, 0.105), 0.7, 0.0], "Bruestungsgrau": [Color(0.235, 0.255, 0.245), 0.5, 0.0],
}


static func daten(tile: Tile) -> void:
	anwenden(tile.city, tile.key)
	_strassenraum("daten", [tile])


static func nach(tile: Tile, noise: Texture2D) -> void:
	_strassenraum("nach", [tile, noise])


static func _strassenraum(schritt: String, werte: Array) -> void:
	var pfad := "res://scripts/loebtau_burgk.gd"
	if "burgk" in Loebtau.TEILE or not ResourceLoader.exists(pfad):      # führt der Verteiler das Skript selbst, nicht doppelt rufen
		return
	var s := load(pfad) as GDScript
	if s != null:
		s.callv(schritt, werte)


static func vor(tile: Tile, noise: Texture2D) -> void:
	# Ein Teil der überholten Häuser stammt aus den Nachträgen von FacadeParts und steht erst jetzt in der Liste
	_weg(tile.city, _lesen(tile.key))
	var liste := modelle(tile.key)
	var szenen := Ladetakt.szenen(liste.map(func(e: Dictionary) -> String: return DIR + e["datei"] + ".glb"))
	for e: Dictionary in liste:
		if World.quitting:
			return
		var pfad: String = DIR + e["datei"] + ".glb"
		var szene: PackedScene = szenen.get(pfad)
		if szene == null:
			push_warning("Löbtau Nord: %s fehlt, das Haus der Karte bleibt stehen" % e["datei"])
			continue
		var root := szene.instantiate()
		tile._mods.append(setzen(e, root, noise))
		root.free()
		ersetzen(tile.city, e)
	aussehen(tile.city)


static func aussehen(city: Dictionary) -> void:
	## Nach Fotos beschriebene Häuser: Vorgaben für den Fassadenbau (Schlüssel siehe FacadeVorgaben), je gid
	var pfad := DIR + "aussehen.json"
	if not enabled or not FileAccess.file_exists(pfad):
		return
	var looks = JSON.parse_string(FileAccess.get_file_as_string(pfad))
	if not looks is Dictionary:
		return
	for b: Dictionary in city["buildings"]:
		var lk: Dictionary = (looks as Dictionary).get(String(b.get("gid", "")), {})
		if lk.is_empty():
			continue
		b["look"] = lk
		for k: String in ["style", "era", "wall"]:
			if lk.has(k):
				b[k] = "#" + String(lk[k]) if k == "wall" else lk[k]


static func modelle(key: String) -> Array:
	var alle: Array = []
	for nm: String in ["modelle.json", "modelle_ecke.json"]:
		if not enabled or not FileAccess.file_exists(DIR + nm):
			continue
		var d = JSON.parse_string(FileAccess.get_file_as_string(DIR + nm))
		if d is Dictionary:
			alle.append_array((d as Dictionary).get(key, []))
	return alle


static func setzen(e: Dictionary, root: Node, noise: Texture2D) -> StadtteilBauten:
	werkstoffe(noise)
	var modul := StadtteilBauten.new()
	modul.name = String(e["datei"]).to_pascal_case()
	modul.setzen(root, Vector3(e["ort"][0], e["ort"][1], e["ort"][2]))
	return modul


static func ersetzen(city: Dictionary, e: Dictionary) -> void:
	var weg: Array = e["weg"]
	city["buildings"] = (city["buildings"] as Array).filter(func(b: Dictionary) -> bool: return not String(b.get("gid", "")) in weg)


static func werkstoffe(noise: Texture2D) -> void:
	StadtteilBauten.werkstoffe(noise)
	var mats := StadtteilBauten._mats
	StadtteilBauten._schloss.lock()
	if not mats.has("Gitterfern"):
		for nm: String in STEIN:
			var m := RenderUtil.kopie(mats["Klinkerrot" if nm.begins_with("Klinker") else "Putz"] as ShaderMaterial)
			for i in 3:
				m.set_shader_parameter(["c_hell", "c_mittel", "c_dunkel"][i], Vector3(STEIN[nm][i][0], STEIN[nm][i][1], STEIN[nm][i][2]))
			for k: String in STEIN[nm][3]:
				m.set_shader_parameter(k, STEIN[nm][3][k])
			mats[nm] = m
		for nm: String in GLATT:
			var s := StandardMaterial3D.new()
			s.albedo_color = (GLATT[nm][0] as Color).linear_to_srgb()
			s.roughness = GLATT[nm][1]
			s.metallic = GLATT[nm][2]
			mats[nm] = s
		var g := StandardMaterial3D.new()             # Balkongitter ab 380 m: durchscheinende Fläche statt Stäben
		g.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		g.albedo_color = Color(0.16, 0.17, 0.17, 0.38)
		g.roughness = 0.6
		mats["Gitterfern"] = g
	StadtteilBauten._schloss.unlock()


static func anwenden(city: Dictionary, key: String) -> int:
	## Rückgabe: Zahl der ergänzten Teile. Auch von den Prüfskripten benutzt, die nur einzelne Häuser bauen.
	var d := _lesen(key)
	if d.is_empty():
		return 0
	_weg(city, d)
	var neu: Array = d.get("teile", [])
	(city["buildings"] as Array).append_array(neu)
	var stamm := {}
	var b: Array = d.get("baeume", [])
	for i in range(0, b.size() - 1, 2):
		stamm[Vector2i(int(b[i]), int(b[i + 1]))] = true
	if not stamm.is_empty() and city.has("trees"):
		city["trees"] = (city["trees"] as Array).filter(func(t: Array) -> bool:
			return not stamm.has(Vector2i(floori(float(t[0]) * 10.0 + 0.5), floori(float(t[1]) * 10.0 + 0.5))))
	return neu.size()


static func _lesen(key: String) -> Dictionary:
	var pfad := DIR + "haeuser_%s.json" % key
	if not enabled or not FileAccess.file_exists(pfad):
		return {}
	var d = JSON.parse_string(FileAccess.get_file_as_string(pfad))
	return d if d is Dictionary else {}


static func _weg(city: Dictionary, d: Dictionary) -> void:
	var weg := {}
	for id: String in d.get("weg", []):
		weg[id] = true
	if not weg.is_empty():
		city["buildings"] = (city["buildings"] as Array).filter(func(b: Dictionary) -> bool: return not weg.has(str(b["id"])))
