extends RefCounted
## Löbtau Süd: Tharandter Straße, Reisewitzer Straße, Plätze und Schulen. Aufgerufen von loebtau.gd im Faden der Kachel.
##
## daten() bringt die Kartendaten auf den Stand des Oberflächenmodells von Ende 2024: Neubauten kommen dazu, abgerissene Häuser entfallen.
## Die Angaben erzeugt tools/loebtau/sued/neubau.py. Mauern, die in Wahrheit Sitzstufen sind oder zu einer Baugrube gehörten, entfallen ebenso.
## vor() ersetzt Häuser mit falschem Baukörper, etwa den Winkelbau Kesselsdorfer Ecke Reisewitzer Straße, den die Karte nur als Sockel führt.
## Dazu setzt vor() das Aussehen einzelner Häuser nach Fotos (Feld "look", Werte wie in BuildingFix.LOOK_GID).
## nach() setzt Turmhelme und Giebel auf die Eckhäuser (tools/loebtau/sued/aussehen.py) und stattet die Parks aus: Spielgeräte, Kunstwerke,
## Findlinge, Tafeln und Hecken (tools/loebtau/sued/parks.py). Tischtennisplatten baut sports.gd. Am Haltepunkt Plauen kommen Stützmauer, Bahnsteig
## und Dach dazu, an der Haltestelle Tharandter Straße die beiden großen Glasdächer, dazu Schornsteine und kleine Schutzdächer.

const Gaerten := preload("res://scripts/park_gardens.gd")
const ORDNER := "res://assets/models/loebtau/sued/"
const RAND := 0.6                         # m, so weit bleiben Bäume und Ausstattung von den Wänden der Neubauten weg
# Listen der Karte, deren Einträge mit x, z beginnen
const PUNKTE := ["trees", "parked", "props", "lamps"]
const SICHT := 170.0                      # m, so weit sind Spielgeräte zu sehen
const SICHT_HECKE := 260.0
const SICHT_HELM := 1400.0
# Geräte, gegen die man stößt, als Quader: halbe Breite, Höhe, halbe Tiefe
const FEST := {"bau_speicher": Vector3(1.05, 7.9, 1.05), "sp_rutsche": Vector3(0.62, 1.5, 1.8), "sp_turm": Vector3(0.78, 2.7, 0.78), "sp_schiff": Vector3(0.78, 1.1, 1.75), "sp_klettern": Vector3(1.55, 2.4, 1.15),
	"sp_karussell": Vector3(0.7, 0.8, 0.7), "sp_tisch": Vector3(0.9, 0.75, 0.85), "sp_feder": Vector3(0.15, 0.9, 0.45), "sp_wippe": Vector3(0.12, 0.6, 0.2),
	"sp_balken": Vector3(0.1, 0.4, 1.6), "pk_findling": Vector3(0.36, 0.45, 0.26), "pk_maschine_lang": Vector3(1.6, 1.4, 0.35), "pk_maschine_hoch": Vector3(0.95, 2.4, 0.5),
	"pk_tafel": Vector3(0.5, 1.1, 0.15), "pk_muehlstein": Vector3(0.55, 1.0, 0.35), "pk_pumpe": Vector3(0.12, 1.1, 0.12), "pk_kletterfels": Vector3(0.85, 2.6, 0.55),
	"pk_uhr": Vector3(0.7, 1.6, 0.3), "pk_nadel": Vector3(0.4, 3.0, 0.4), "pk_kuh": Vector3(1.1, 1.5, 0.06), "pk_buecherzelle": Vector3(0.45, 2.2, 0.45),
	"pk_fitness": Vector3(0.2, 1.2, 0.7), "pk_beet": Vector3(1.5, 0.8, 1.2), "pk_packstation": Vector3(1.75, 2.1, 0.36), "pk_stele": Vector3(0.23, 1.62, 0.13), "pk_bank_blau": Vector3(1.6, 0.46, 0.22),
	"pk_ladesaeule": Vector3(0.21, 1.58, 0.13), "pk_mobistele": Vector3(0.27, 2.5, 0.07), "pk_kicker": Vector3(0.75, 0.92, 0.42), "pk_grill": Vector3(0.45, 0.42, 0.45)}
# Feste Teile größerer Modelle als Quader [Mitte, Größe] im Modell: Glaswände des Haltestellendachs, Baukörper der Turnhalle
const WAENDE := {"pk_unterstand": [[Vector3(-2.85, 1.2, 1.45), Vector3(0.12, 2.6, 0.12)], [Vector3(0.0, 1.2, 1.45), Vector3(0.12, 2.6, 0.12)], [Vector3(2.85, 1.2, 1.45), Vector3(0.12, 2.6, 0.12)],
	[Vector3(-2.85, 1.2, -1.45), Vector3(0.12, 2.6, 0.12)], [Vector3(0.0, 1.2, -1.45), Vector3(0.12, 2.6, 0.12)], [Vector3(2.85, 1.2, -1.45), Vector3(0.12, 2.6, 0.12)],
	[Vector3(0.0, 0.25, 1.12), Vector3(5.2, 0.5, 0.4)], [Vector3(0.0, 2.7, 0.0), Vector3(6.1, 0.2, 3.24)]],
	"vor_bue39": [[Vector3(0.0, -0.1, 0.78), Vector3(28.2, 1.2, 1.55)], [Vector3(-13.75, 2.0, 0.3), Vector3(0.7, 3.4, 0.6)], [Vector3(0.0, 2.0, 0.3), Vector3(0.7, 3.4, 0.6)],
	[Vector3(13.75, 2.0, 0.3), Vector3(0.7, 3.4, 0.6)]],
	"pk_umlauf": [[Vector3(-0.6, 0.35, -0.75), Vector3(1.5, 1.3, 0.08)], [Vector3(0.6, 0.35, 0.75), Vector3(1.5, 1.3, 0.08)]],
	"pk_haltedach": [[Vector3(-15.9, 1.1, 1.05), Vector3(11.0, 2.4, 0.12)], [Vector3(-0.1, 1.1, 1.05), Vector3(11.0, 2.4, 0.12)],
	[Vector3(15.7, 1.1, 1.05), Vector3(11.0, 2.4, 0.12)], [Vector3(-9.8, 0.9, 0.7), Vector3(0.75, 2.0, 0.55)]],
	"zaun_schule": [[Vector3(0.0, 0.6, 0.0), Vector3(5.75, 2.8, 0.35)]], "zaun_schule_kurz": [[Vector3(0.0, 0.6, 0.0), Vector3(2.9, 2.8, 0.35)]],
	"zaun_schule_tor": [[Vector3(0.0, 0.6, 0.0), Vector3(1.6, 2.8, 0.2)]],
	"tor_schule": [[Vector3(-2.3, 1.7, 0.0), Vector3(1.4, 4.6, 1.4)], [Vector3(2.3, 1.7, 0.0), Vector3(1.4, 4.6, 1.4)], [Vector3(-4.8, 0.7, 0.35), Vector3(3.2, 2.8, 0.7)],
	[Vector3(4.8, 0.7, 0.35), Vector3(3.2, 2.8, 0.7)], [Vector3(-6.7, 0.7, 1.1), Vector3(1.0, 2.8, 1.4)], [Vector3(6.7, 0.7, 1.1), Vector3(1.0, 2.8, 1.4)],
	[Vector3(-7.4, 0.7, 2.2), Vector3(1.0, 2.8, 1.2)], [Vector3(7.4, 0.7, 2.2), Vector3(1.0, 2.8, 1.2)]],
	"bau_sporthalle": [[Vector3(0.0, 3.3, 0.0), Vector3(28.6, 8.3, 23.75)], [Vector3(15.1, 3.12, 0.13), Vector3(1.6, 0.3, 14.2)]],
	"bau_turnhalle": [[Vector3(0.0, 4.5, 0.0), Vector3(21.5, 9.6, 13.4)], [Vector3(13.2, 2.0, -3.35), Vector3(5.2, 5.0, 5.8)], [Vector3(12.8, 2.0, 4.6), Vector3(4.2, 5.0, 3.95)],
	[Vector3(12.0, 1.8, 1.1), Vector3(2.6, 4.4, 3.1)], [Vector3(6.9, 2.0, 9.9), Vector3(16.0, 5.2, 4.3)], [Vector3(8.65, 2.0, 7.2), Vector3(12.5, 5.0, 1.3)]]}
# Ganze Häuser und Mauern, deren Kollisionskörper in knoten.json und mauern.json stehen
const GROSS := ["bau_passage", "bau_kaiserhof", "bau_kes8", "bau_loebtauer", "bau_schule12", "bau_anbau12", "bau_rw78", "bau_rw80", "bau_th74", "bau_rw72", "bau_rw68", "bau_rw5", "bau_th13", "bau_rathauskeller", "bau_gartenmauer", "bau_hofmauer",
	"bau_terrassenmauer", "bau_gartenterrasse", "bau_tiefhof", "bau_zufahrtsmauer", "bau_villenmauer", "bau_schuppenmauer", "bau_rampe_mohorner", "bau_rampe_parkhof"]
# Eigene Wandtöne dieser Häuser: Vorlage in StadtteilBauten (Struktur, Flecken, Fugen), die Farbe kommt aus dem Modell
const TOENE := {"SuedBacksteinbraun": "Klinkerrot", "SuedBacksteingrau": "Klinkerrot", "SuedWeiss": "Putzweiss", "SuedCreme": "Putzweiss", "SuedCremedunkel": "Putzweiss",
	"SuedLilagrau": "Putzweiss", "SuedTaupe": "Putzweiss", "SuedHellblau": "Putzweiss", "SuedPutzhell": "Putzweiss", "SuedPutzmatt": "Putzweiss", "SuedTuerkis": "Putzweiss",
	"SuedGrauputz": "Putzweiss", "SuedGrausockel": "Putzweiss", "SuedSockelbraun": "Putzweiss", "SuedPortal": "Putzweiss", "SuedStein": "Putzweiss", "SuedSandstein": "Putzweiss", "SuedSchulputz": "Putzweiss", "SuedDeck": "Beton",
	"SuedKellerputz": "Putzweiss", "SuedMauerputz": "Putzweiss", "SuedMauerhell": "Putzweiss", "SuedWinkelbeton": "Beton", "SuedKlinker12": "Klinkerrot", "SuedPutz67": "Putzweiss",
	"SuedKlinker16": "Klinkerrot", "SuedKlinker21": "Klinkerrot", "SuedBandrot": "Putzweiss",
	"SuedKlinkerhell": "Klinkerrot", "SuedKlinkerocker": "Klinkerrot", "SuedOrange": "Putzweiss", "SuedFeldgrau": "Putzweiss", "SuedPutzwarm": "Putzweiss", "SuedEgtaupe": "Putzweiss", "SuedGelbputz": "Putzweiss", "SuedCremeputz": "Putzweiss", "SuedOckersockel": "Putzweiss", "SuedPutzgruen": "Putzweiss", "SuedGruenputz": "Putzweiss", "SuedLila": "Putzweiss", "SuedBetonband": "Beton"}
# Boden hinter den Mauerkronen: Textur und Helligkeit
const BODEN := {"SuedLaub": ["forest_floor", 0.8], "SuedRasen": ["grass", 0.8], "SuedWildgras": ["grass_wild", 0.8], "SuedSchotter": ["gravel", 0.8]}
# Stücke, die über den Park hinaus zu sehen sind, in m
const WEIT := {"zaun_schule": 260.0, "zaun_schule_kurz": 260.0, "zaun_schule_tor": 260.0, "tor_schule": 400.0, "pk_nadel": 900.0, "bau_speicher": 600.0, "bau_gartenmauer": 450.0, "bau_hofmauer": 600.0, "bau_rathauskeller": 450.0, "bau_terrassenmauer": 700.0, "bau_gartenterrasse": 500.0, "bau_tiefhof": 450.0, "bau_zufahrtsmauer": 500.0, "bau_villenmauer": 450.0, "bau_schuppenmauer": 400.0, "bau_rampe_mohorner": 350.0, "bau_rampe_parkhof": 350.0, "pk_bahnsteigdach": 900.0, "pk_haltedach": 700.0, "pk_schlot_rund": 2500.0, "pk_schlot_bund": 2500.0, "pk_schlot_ziegel": 900.0, "pk_carport": 400.0,
	"pk_wagendach": 400.0, "pk_stufen": 500.0, "pk_muehlrad": 400.0, "pk_calisthenics": 300.0, "pk_kletterfels": 300.0, "pk_kuh": 300.0}

static var _toene := {}                   # Name -> eigener Abzug des Steinstoffs (_ton)
static var _netze := {}                   # Modell -> Mesh, gemeinsam für alle Kacheln
static var _sperre := Mutex.new()


static func _lesen(datei: String) -> Dictionary:
	var pfad := ORDNER + datei + ".json"
	if not FileAccess.file_exists(pfad):
		return {}
	var d = JSON.parse_string(FileAccess.get_file_as_string(pfad))
	if d is Dictionary:
		return d
	push_warning("Löbtau Süd: %s ist unlesbar" % pfad)
	return {}


static func daten(tile: Tile) -> void:
	var city := tile.city
	var parks := _lesen("parks_" + tile.key)
	var sport: Dictionary = city.get("sports", {})
	if sport.has("pitches"):
		for p: Array in parks.get("platten", []):
			(sport["pitches"] as Array).append([5, p[0], p[1], p[2], 2.74, 1.52])
	var neu_belegt: Array = _lesen("sport_" + tile.key).get("weg", [])
	if sport.has("pitches") and not neu_belegt.is_empty():       # Kunststoffplätze, die die Karte als Rasen zeichnet: loebtau_sport.gd baut sie neu
		sport["pitches"] = (sport["pitches"] as Array).filter(func(p: Array) -> bool:
			return not neu_belegt.any(func(q: Array) -> bool: return Vector2(p[1], p[2]).distance_to(Vector2(q[0], q[1])) < 0.5))
	# Vor den eigenen Stützmauern liegt das Gelände auf der tiefen Seite (tools/loebtau/sued/mauern.py)
	var kappen: Array = _lesen("mauern").get("kappen", {}).get(tile.key, [])
	if not kappen.is_empty():
		city["height_caps"] = (city.get("height_caps", []) as Array) + kappen
	# Tiefgaragenrampen: Fahrbahn so breit wie zwischen den Seitenwänden, Ende vor dem Tor statt unter dem Haus
	var rampen: Dictionary = parks.get("strassen", {})
	if not rampen.is_empty():
		for r: Dictionary in city.get("roads", []):
			var neu: Array = rampen.get(str(int(r["id"])), [])
			if not neu.is_empty():
				r["width"] = neu[0]
				r["pts"] = _mit_hoehe(neu[1], r["pts"])
	var offen: Array = parks.get("durchfahrt_weg", [])
	if not offen.is_empty() and city.has("passages"):
		city["passages"] = (city["passages"] as Array).filter(func(p: Dictionary) -> bool: return not offen.has(str(p["b"])))
	var falsch: Array = parks.get("mauer_weg", [])
	if not falsch.is_empty() and city.has("barriers"):
		# Mauern, die in Wahrheit Sitzstufen sind oder zu einer Baugrube gehörten: erkannt am Anfangspunkt
		city["barriers"] = (city["barriers"] as Array).filter(func(b: Dictionary) -> bool:
			if (b["pts"] as Array).is_empty(): return true
			var a: Array = b["pts"][0]
			return not falsch.any(func(q: Array) -> bool: return Vector2(a[0], a[1]).distance_to(Vector2(q[0], q[1])) < 0.3))
	var halt: Array = parks.get("halt_weg", [])
	if not halt.is_empty() and city.has("stops"):
		city["stops"]["shelters"] = (city["stops"].get("shelters", []) as Array).filter(func(h: Array) -> bool:
			return not halt.any(func(q: Array) -> bool: return Vector2(h[1], h[2]).distance_to(Vector2(q[0], q[1])) < 0.5))
	var kunst: Array = parks.get("kunst_weg", [])
	var leben: Dictionary = city.get("life", {})
	if not kunst.is_empty() and leben.has("monuments"):          # dafür gibt es eigene Modelle in "geraete"
		leben["monuments"] = (leben["monuments"] as Array).filter(func(m: Array) -> bool:
			return not kunst.any(func(q: Array) -> bool: return Vector2(m[1], m[2]).distance_to(Vector2(q[0], q[1])) < 0.5))
	var bank: Array = parks.get("bank_weg", [])
	if not bank.is_empty():
		if leben.has("furniture"):
			leben["furniture"] = (leben["furniture"] as Array).filter(func(m: Array) -> bool:
				return m[0] != "bench" or not bank.any(func(q: Array) -> bool: return Vector2(m[1], m[2]).distance_to(Vector2(q[0], q[1])) < 0.5))
		if city.has("props"):
			city["props"] = (city["props"] as Array).filter(func(m: Array) -> bool:
				return m[-1] != "bench" or not bank.any(func(q: Array) -> bool: return Vector2(m[0], m[1]).distance_to(Vector2(q[0], q[1])) < 0.5))
	var zaun: Array = parks.get("bauzaun_weg", [])
	if not zaun.is_empty() and leben.has("furniture"):           # Bauzäune um Häuser, die inzwischen fertig sind
		leben["furniture"] = (leben["furniture"] as Array).filter(func(m: Array) -> bool:
			return m[0] != "construction_fence" or not zaun.any(func(q: Array) -> bool: return Rect2(q[0], q[1], q[2] - q[0], q[3] - q[1]).has_point(Vector2(m[1], m[2]))))
	if leben.has("furniture"):
		(leben["furniture"] as Array).append_array(parks.get("moebel", []))
	if city.has("trees"):                                        # Einzelbäume aus OpenStreetMap, die im Oberflächenmodell fehlen
		(city["trees"] as Array).append_array(_lesen("baeume_" + tile.key).get("baeume", []))
	_haltepunkt(city, parks)
	var d := _lesen(tile.key)
	if d.is_empty():
		return
	var weg := {}
	for gid: String in d["weg"]:
		weg[gid] = true
	var dach: Dictionary = d["dach"]
	var bleibt: Array = []
	var fort := {}                        # Teilkennungen der abgerissenen Häuser
	for b: Dictionary in city.get("buildings", []):
		var gid := str(b.get("gid", b["id"]))
		if weg.has(gid):
			fort[str(b["id"])] = true
			continue
		if dach.has(gid):
			b["roof_col"] = dach[gid]
		bleibt.append(b)
	# Dasselbe Haus kann schon aus einem anderen Teil des Viertels gekommen sein (loebtau_nord.gd, gleiche Kennungen). Aufbauten gehören dagegen
	# zu einem vorhandenen Haus
	var da := {}
	for b: Dictionary in bleibt:
		da[str(b.get("gid", b["id"]))] = true
	var neu: Array = (d["teile"] as Array).filter(func(b: Dictionary) -> bool:
		return bool(b.get("stacked", false)) or not da.has(str(b["gid"])))
	bleibt.append_array(neu)
	city["buildings"] = bleibt
	_verweise(city, fort)
	_raeumen(city, neu + (d.get("platz", []) as Array))      # platz: Umrisse eigener Modelle auf freiem Grund
	var life: Dictionary = city.get("life", {})
	for q: Array in d["tank_weg"]:
		life["fuel"] = (life.get("fuel", []) as Array).filter(func(s: Array) -> bool: return Vector2(s[0], s[1]).distance_to(Vector2(q[0], q[1])) > 1.0)


static func _mit_hoehe(neu: Array, alt: Array) -> Array:
	## Straßenpunkte tragen als dritten Wert die Geländehöhe. Für den neuen Verlauf kommt sie vom nächsten Stück des alten
	return neu.map(func(q: Array) -> Array:
		var p := Vector2(q[0], q[1])
		var nah := INF
		var y := float(alt[0][2])
		for i in alt.size() - 1:
			var a := Vector2(alt[i][0], alt[i][1])
			var b := Vector2(alt[i + 1][0], alt[i + 1][1])
			var t := clampf((p - a).dot(b - a) / maxf((b - a).length_squared(), 1e-6), 0.0, 1.0)
			var d := p.distance_to(a.lerp(b, t))
			if d < nah:
				nah = d
				y = lerpf(float(alt[i][2]), float(alt[i + 1][2]), t)
		return [p.x, p.y, y])


static func _haltepunkt(city: Dictionary, parks: Dictionary) -> void:
	## Haltepunkt Plauen: senkrechte Stützmauer statt der alten Böschung, dazu der Mittelbahnsteig, der in den Kartendaten fehlt
	var kappen: Array = parks.get("kappen", [])
	if not kappen.is_empty():
		city["height_caps"] = (city.get("height_caps", []) as Array) + kappen
	for neu: Dictionary in parks.get("mauer_neu", []):
		var anfang := Vector2(neu["pts"][0][0], neu["pts"][0][1])
		city["barriers"] = (city.get("barriers", []) as Array).filter(func(b: Dictionary) -> bool:
			return str(b["kind"]) != "retaining_wall" or (b["pts"] as Array).is_empty() or Vector2(b["pts"][0][0], b["pts"][0][1]).distance_to(anfang) > 0.3)
		(city["barriers"] as Array).append(neu)
	var steige: Array = parks.get("bahnsteig", [])
	if steige.is_empty() or not city.has("stops"):
		return
	city["stops"]["platforms"] = (city["stops"].get("platforms", []) as Array) + steige
	var life: Dictionary = city.get("life", {})
	for s: Dictionary in steige:
		var ring := PackedVector2Array()
		for q: Array in s["pts"]:
			ring.append(Vector2(q[0], q[1]))
		var hoch := float(s["pts"][0][2])
		# Die "Bäume" auf dem Bahnsteig sind im Oberflächenmodell sein Dach
		city["trees"] = (city.get("trees", []) as Array).filter(func(t: Array) -> bool: return not Geometry2D.is_point_in_polygon(Vector2(t[0], t[1]), ring))
		for k: String in ["props", "lamps"]:
			for p: Array in city.get(k, []):
				if Geometry2D.is_point_in_polygon(Vector2(p[0], p[1]), ring):
					p[2] = hoch
		for p: Array in life.get("furniture", []):
			if Geometry2D.is_point_in_polygon(Vector2(p[1], p[2]), ring):
				p[4] = hoch


static func vor(tile: Tile, _noise: Texture2D) -> void:
	if tile.terrain != null:
		# Unter den Sitzstufen am Ebertplatz liegt das Gelände als Schräge höher als die Stufen selbst. Die Kollision behält die Schräge, damit
		# man hinaufgehen kann
		for q: Array in _lesen("parks_" + tile.key).get("boden", []):
			var o := int(q[0])
			tile.terrain.heights[o] = minf(tile.terrain.heights[o], float(q[1]))
	_haeuser(tile)


static func _haeuser(tile: Tile) -> void:
	## Häuser, deren Baukörper oder Bauart die Karte falsch führt. Erst hier, weil FacadeParts einen Teil davon selbst ersetzt
	var d := _lesen(tile.key)
	var umbau: Dictionary = d.get("umbau", {})
	var vorgaben := _lesen("look_" + tile.key)
	var aussehen: Dictionary = vorgaben.get("look", {})
	var streifen: Dictionary = vorgaben.get("traufe", {})
	if umbau.is_empty() and aussehen.is_empty():
		return
	var alt := {}                         # Kennung des alten Teils -> Kennung des neuen Hauptteils
	var bleibt: Array = []
	for b: Dictionary in tile.city.get("buildings", []):
		var id := str(b["id"])
		var gid := str(b.get("gid", id))
		if umbau.has(gid):
			alt[id] = str(umbau[gid][0]["id"])
			continue
		var art: Dictionary = aussehen.get(id, aussehen.get(gid, {}))      # Teil vor ganzem Haus
		_ansehen(b, art)
		var h := float(streifen.get(id, 0.0))
		if art.get("mansarde") is Array:
			_traufkante(b, maxf(1.0, h + 0.3), 0.0)
			_brandgiebel(b, art)
		elif h > 0.0:
			_traufkante(b, h + 0.4, h)
		bleibt.append(b)
	for gid: String in umbau:
		for b: Dictionary in umbau[gid]:
			if not b.has("look"):
				_ansehen(b, aussehen.get(str(b["id"]), aussehen.get(gid, {})))
	for gid: String in umbau:
		bleibt.append_array(umbau[gid])
	tile.city["buildings"] = bleibt
	for s: Array in (tile.city.get("life", {}) as Dictionary).get("shops", []):
		s[0] = alt.get(str(s[0]), s[0])
	for p: Dictionary in tile.city.get("passages", []):
		p["b"] = alt.get(str(p["b"]), p["b"])
		if p.has("bs"):
			p["bs"] = (p["bs"] as Array).map(func(i: Variant) -> Variant: return alt.get(str(i), i))


static func _ansehen(b: Dictionary, art: Dictionary) -> void:
	if art.is_empty():
		return
	b["look"] = art
	for feld: String in ["style", "era"]:                       # Ist nur die Farbe belegt, bleiben Bauart und Baualter der Karte
		if art.has(feld):
			b[feld] = art[feld]
	if art.has("wall"):
		b["wall"] = "#" + str(art["wall"])


static func _brandgiebel(b: Dictionary, art: Dictionary) -> void:
	## Brandwände (look "brand", je ein Punkt auf der Wand) gehen vor der Mansarde gerade hoch. FacadeVorgaben.mansard erkennt sie an einem Giebeldreieck
	## auf der Wand, hier 2 cm hoch
	for q: Array in art.get("brand", []):
		var o := Vector2(q[0], q[1])
		var r: Array = b["rings"][0]
		var flaeche := 0.0
		for i in r.size():
			var c: Array = r[(i + 1) % r.size()]
			flaeche += float(r[i][0]) * float(c[1]) - float(r[i][1]) * float(c[0])
		for i in r.size():
			var a := Vector2(r[i][0], r[i][1])
			var c := Vector2(r[(i + 1) % r.size()][0], r[(i + 1) % r.size()][1])
			if a.distance_to(c) < 1.0 or Geometry2D.get_closest_point_to_segment(o, a, c).distance_to(o) > 0.3:
				continue
			var n := (c - a).normalized() * signf(flaeche)
			var h := float(b["eave"])
			var g: Array = b["gables"] if b.get("gables") is Array else []
			g.append_array([n.y, -n.x, a.x, h, a.y, c.x, h, c.y, (a.x + c.x) * 0.5, h + 0.02, (a.y + c.y) * 0.5])
			b["gables"] = g


static func _traufkante(b: Dictionary, grenze: float, hub: float) -> void:
	## Das LoD2 führt an fast jeder Wand einen Füllstreifen zwischen Traufe und Dach als Giebel. FacadeVorgaben.mansard hält solche Wände für
	## Giebelwände und zieht sie gerade hoch, und ohne Mansarde steht der Streifen als blinde Wand über dem Gesims. Streifen unter der Höhe
	## grenze entfallen, die Traufe steigt um hub (tools/loebtau/sued/traufen.py), und die Dachkante rückt auf die Traufe
	var g: Array = b["gables"] if b.get("gables") is Array else []
	var dach: Array = b["roof"] if b.get("roof") is Array else []
	if g.is_empty() or dach.is_empty():
		return
	var kanten: Array[PackedVector2Array] = []
	var hoch := PackedFloat32Array()                              # größte Höhe der Dreiecke je Kante über der Traufe
	for r: Array in b["rings"]:
		for i in r.size():
			kanten.append(PackedVector2Array([Vector2(r[i][0], r[i][1]), Vector2(r[(i + 1) % r.size()][0], r[(i + 1) % r.size()][1])]))
			hoch.append(0.0)
	var unten := float(b["eave"])
	var traufe := unten + hub
	var zu := PackedInt32Array()                                  # Kante je Dreieck
	for k in range(0, g.size() - 10, 11):
		var m := Vector2(float(g[k + 2]) + float(g[k + 5]) + float(g[k + 8]), float(g[k + 4]) + float(g[k + 7]) + float(g[k + 10])) / 3.0
		var nah := -1
		var best := 0.15
		for i in kanten.size():
			var w := Geometry2D.get_closest_point_to_segment(m, kanten[i][0], kanten[i][1]).distance_to(m)
			if w < best:
				best = w
				nah = i
		zu.append(nah)
		if nah >= 0:
			hoch[nah] = maxf(hoch[nah], maxf(float(g[k + 3]), maxf(float(g[k + 6]), float(g[k + 9]))) - unten)
	var rest: Array = []
	for k in zu.size():
		if zu[k] >= 0 and hoch[zu[k]] < grenze:
			continue
		var t := g.slice(k * 11, k * 11 + 11)
		if hub > 0.0:                                             # Giebel beginnen an der neuen Traufe, darunter steht jetzt die Wand
			if maxf(float(t[3]), maxf(float(t[6]), float(t[9]))) <= traufe + 0.02:
				continue
			for i in [3, 6, 9]:
				t[i] = maxf(float(t[i]), traufe)
		rest.append_array(t)
	for k in range(0, dach.size() - 2, 3):
		if float(dach[k + 1]) - unten < grenze:
			var p := Vector2(dach[k], dach[k + 2])
			for i in kanten.size():
				if hoch[i] < grenze and Geometry2D.get_closest_point_to_segment(p, kanten[i][0], kanten[i][1]).distance_to(p) < 0.1:
					dach[k + 1] = traufe
					break
	b["gables"] = rest
	b["eave"] = traufe


static func _verweise(city: Dictionary, fort: Dictionary) -> void:
	## Durchfahrten und Läden hängen an der Kennung des Bauteils und entfallen mit ihm
	if fort.is_empty():
		return
	if city.has("passages"):
		city["passages"] = (city["passages"] as Array).filter(func(p: Dictionary) -> bool: return not fort.has(str(p["b"])))
	var life: Dictionary = city.get("life", {})
	if life.has("shops"):
		life["shops"] = (life["shops"] as Array).filter(func(s: Array) -> bool: return not fort.has(str(s[0])))


static func _raeumen(city: Dictionary, teile: Array) -> void:
	## Was die alte Karte auf dem Bauplatz führt, stünde jetzt im Haus
	var umrisse: Array[PackedVector2Array] = []
	var huellen: Array[Rect2] = []
	for b: Dictionary in teile:
		if b.get("stacked", false):
			continue
		var ring := PackedVector2Array()
		for q: Array in b["rings"][0]:
			ring.append(Vector2(q[0], q[1]))
		if Geometry2D.is_polygon_clockwise(ring):                # Umrisse eigener Modelle laufen auch andersherum, geweitet gälten sie als Loch
			ring.reverse()
		for weit: PackedVector2Array in Geometry2D.offset_polygon(ring, RAND):
			if Geometry2D.is_polygon_clockwise(weit):
				continue
			var h := Rect2(weit[0], Vector2.ZERO)
			for q in weit:
				h = h.expand(q)
			umrisse.append(weit)
			huellen.append(h)
	if umrisse.is_empty():
		return
	var frei := func(x: float, z: float) -> bool:
		var p := Vector2(x, z)
		for i in umrisse.size():
			if huellen[i].has_point(p) and Geometry2D.is_point_in_polygon(p, umrisse[i]):
				return false
		return true
	for name: String in PUNKTE:
		if city.has(name):
			city[name] = (city[name] as Array).filter(func(o: Array) -> bool: return frei.call(float(o[0]), float(o[1])))
	var life: Dictionary = city.get("life", {})
	if life.has("furniture"):
		life["furniture"] = (life["furniture"] as Array).filter(func(o: Array) -> bool: return frei.call(float(o[1]), float(o[2])))


static func nach(tile: Tile, noise: Texture2D) -> void:
	var h := helme(tile.key, noise)
	if h != null:
		tile._mods.append(h)                # der World-Manager hängt die Module nach und nach ein
	_parks(tile)
	var sport := _lesen("sport_" + tile.key)
	if not sport.is_empty() and tile.terrain != null:
		var plaetze: Node3D = (load("res://scripts/loebtau_sport.gd") as GDScript).new()
		plaetze.call("errichten", tile.terrain, sport, noise)
		tile._mods.append(plaetze)
		var wuchs := tile.terrain.cover
		if wuchs != null and not wuchs.is_compressed() and wuchs.get_width() == 1000:
			for q: Array in sport.get("kahl", []):
				wuchs.set_pixel(int(q[0]), int(q[1]), Color(0, 0, 0))


static func helme(key: String, noise: Texture2D) -> Node3D:
	## Eigene Funktion, damit auch das Studio sie zeigen kann
	var liste: Array = _lesen("look_" + key).get("helme", [])
	if liste.is_empty():
		return null
	StadtteilBauten.werkstoffe(noise)
	var knoten := Node3D.new()
	knoten.name = "HelmeLoebtauSued"
	var bauten := {}
	if liste.any(func(h: Array) -> bool: return h[0] in GROSS):
		bauten = _lesen("knoten")
		bauten.merge(_lesen("mauern").get("koerper", {}))
	for h: Array in liste:
		var netz := _netz(h[0])
		if netz == null:
			continue
		var m := MeshInstance3D.new()
		m.mesh = netz
		m.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(h[4])).scaled_local(Vector3(h[5], h[6], h[5])), Vector3(h[1], h[3], h[2]))
		for i in netz.get_surface_count():
			var alt := netz.surface_get_material(i)
			var stoff := str(alt.resource_name) if alt != null else ""
			if TOENE.has(stoff) or StadtteilBauten.STEIN.has(stoff):
				m.set_surface_override_material(i, _ton(stoff, alt))
			elif BODEN.has(stoff):
				m.set_surface_override_material(i, TexLib.tri_material(BODEN[stoff][0], BODEN[stoff][1]))
			elif StadtteilBauten._mats.has(stoff):        # Scheiben behalten den Werkstoff des Modells
				m.set_surface_override_material(i, StadtteilBauten._mats[stoff])
		m.visibility_range_end = WEIT.get(h[0], 2600.0 if String(h[0]).begins_with("bau_") else SICHT_HELM)
		knoten.add_child(m)
		if WAENDE.has(h[0]):
			var koerper := StaticBody3D.new()
			koerper.collision_layer = 1
			_waende(koerper, h[0], m.transform)
			knoten.add_child(koerper)
		elif bauten.has(h[0]):
			knoten.add_child(_rumpf(bauten[h[0]], m.transform))
	return knoten


static func _ton(stoff: String, vorbild: Material) -> Material:
	## Der Steinshader liest das Alter aus der Eckpunktfarbe. Diese Modelle tragen keine, dort gilt 1, und alles stünde im dunkelsten Ton.
	## Der höhere Abzug "jung" bringt sie auf das Alter der gebackenen Nachbarn (0,44), die Neubauten etwas darunter.
	## Gebaut wird außerhalb der Sperre, wie bei _netz
	_sperre.lock()
	var da: Material = _toene.get(stoff)
	_sperre.unlock()
	if da != null:
		return da
	var neu := (StadtteilBauten._mats[TOENE.get(stoff, stoff)] as ShaderMaterial).duplicate() as ShaderMaterial
	neu.set_shader_parameter("jung", (0.9 if TOENE.has(stoff) else 0.8) + float(StadtteilBauten.STEIN[TOENE.get(stoff, stoff)][3].get("jung", 0.24)) - 0.24)
	if TOENE.has(stoff):
		var f := (vorbild as BaseMaterial3D).albedo_color.srgb_to_linear()
		var ziegel: bool = TOENE[stoff] == "Klinkerrot"
		for k: Array in [["c_hell", 1.12 if ziegel else 1.04], ["c_mittel", 0.95 if ziegel else 0.98], ["c_dunkel", 0.5 if ziegel else 0.78]]:
			neu.set_shader_parameter(k[0], Vector3(f.r, f.g, f.b) * float(k[1]))
		if ziegel:
			neu.set_shader_parameter("ton", 0.3)          # bunt sortierter Klinker
	_sperre.lock()
	if _toene.has(stoff):
		neu = _toene[stoff]
	_toene[stoff] = neu
	_sperre.unlock()
	return neu


static func _rumpf(d: Dictionary, lage: Transform3D) -> StaticBody3D:
	## Kollision großer Häuser: Prismen über Dreiecken des Grundrisses, Brüstungen als dünne Quader (tools/loebtau/sued/knoten.py koerper)
	var koerper := StaticBody3D.new()
	koerper.collision_layer = 1
	koerper.transform = lage
	for p: Array in d["prismen"]:
		var ecken := PackedVector3Array()
		for i in 3:
			for h in [p[3], p[4]]:
				ecken.append(Vector3(p[i][0], h, p[i][1]))
		var form := ConvexPolygonShape3D.new()
		form.points = ecken
		var s := CollisionShape3D.new()
		s.shape = form
		koerper.add_child(s)
	for w: Array in d["waende"]:
		var a := Vector3(w[0], w[4], w[1])
		var b := Vector3(w[2], w[4], w[3])
		var quader := BoxShape3D.new()
		quader.size = Vector3(0.36, float(w[5]) - float(w[4]), a.distance_to(b))
		var s := CollisionShape3D.new()
		s.shape = quader
		s.transform = Transform3D(Basis(Vector3.UP, atan2(b.x - a.x, b.z - a.z)), (a + b) * 0.5 + Vector3(0.0, quader.size.y * 0.5, 0.0))
		koerper.add_child(s)
	return koerper


static func _waende(koerper: StaticBody3D, modell: String, lage: Transform3D) -> void:
	for w: Array in WAENDE.get(modell, []):
		var form := BoxShape3D.new()
		form.size = w[1]
		var s := CollisionShape3D.new()
		s.shape = form
		s.transform = lage * Transform3D(Basis(), w[0])
		koerper.add_child(s)


static func _parks(tile: Tile) -> void:
	var d := _lesen("parks_" + tile.key)
	if d.is_empty() or tile.terrain == null:
		return
	var knoten := Node3D.new()
	knoten.name = "ParksLoebtauSued"
	var koerper := StaticBody3D.new()
	koerper.collision_layer = 1
	for g: Array in d["geraete"]:
		var netz := _netz(g[0])
		if netz == null:
			continue
		var lage := Dressing.ground_xf(tile.terrain, float(g[1]), float(g[2]), float(g[3])) if g.size() < 5 \
			else Transform3D(Basis(Vector3.UP, float(g[3])), Vector3(g[1], g[4], g[2]))
		if g.size() > 5:
			lage = lage.scaled_local(Vector3.ONE * float(g[5]))
		var weit: float = WEIT.get(g[0], SICHT)
		var m := MeshInstance3D.new()
		m.mesh = netz
		m.transform = lage
		m.visibility_range_end = weit
		m.visibility_range_end_margin = weit * 0.12
		m.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
		knoten.add_child(m)
		if FEST.has(g[0]):
			var halb: Vector3 = FEST[g[0]]
			var form := BoxShape3D.new()
			form.size = Vector3(halb.x * 2.0, halb.y, halb.z * 2.0)
			var s := CollisionShape3D.new()
			s.shape = form
			s.transform = lage * Transform3D(Basis(), Vector3(0.0, halb.y * 0.5, 0.0))
			koerper.add_child(s)
		_waende(koerper, g[0], lage)
	if koerper.get_child_count() > 0:
		knoten.add_child(koerper)
	else:
		koerper.free()
	if not (d["hecken"] as Array).is_empty():
		Gaerten.hecken(knoten, tile.terrain, d["hecken"], SICHT_HECKE)
	tile._mods.append(knoten)


static func _netz(modell: String) -> Mesh:
	## Geladen wird außerhalb der Sperre: Das Laden ruft den Hauptfaden, der sonst auf dieselbe Sperre warten könnte (wie StreetLife.parts)
	_sperre.lock()
	var da: bool = _netze.has(modell)
	var netz: Mesh = _netze.get(modell)
	_sperre.unlock()
	if da:
		return netz
	var szene := load(ORDNER + modell + ".glb") as PackedScene if ResourceLoader.exists(ORDNER + modell + ".glb") else null
	if szene != null:
		var wurzel := szene.instantiate()
		for m: MeshInstance3D in wurzel.find_children("*", "MeshInstance3D", true, false):
			netz = m.mesh
		wurzel.free()
	_sperre.lock()
	_netze[modell] = netz
	_sperre.unlock()
	return netz
