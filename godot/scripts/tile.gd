class_name Tile
extends Node3D
## Eine 2x2-km-Kachel der Stadt: Gelände, Gebäude, Wasser, Straßendetails, Bäume usw.
## Wird im Worker-Thread gebaut (Knoten noch nicht im Baum) und dann vom World-Manager eingehängt.

const SIZE := 2000.0
const ORIGIN_E := 411000.0
const ORIGIN_N := 5656200.0

const RoadFix := preload("res://scripts/road_fix.gd")
const Vorplatz := preload("res://scripts/tunnel_vorplatz.gd")
var key := ""            # "410_5656"
var e_km := 0
var n_km := 0
var city: Dictionary
var terrain: Terrain
var buildings: Buildings
var water: Water
var roads_node: Roads
var walls: Walls
var dressing: Dressing
var parked: ParkedCars
var landmarks: Landmarks
var road_index: RoadIndex
var tram_container: Node3D
var ok := false
static var build_step := ""     # aktueller Bauschritt im Kachel-Thread (Diagnose)
var _mods: Array = []     # Module, die der World-Manager nach und nach einhängt


static func key_of(e_km_: int, n_km_: int) -> String:
	return "%d_%d" % [e_km_, n_km_]


static func center_of(e_km_: int, n_km_: int) -> Vector2:
	## Mitte der Kachel in Spielkoordinaten (x, z).
	return Vector2((e_km_ + 1) * 1000.0 - ORIGIN_E, -((n_km_ + 1) * 1000.0 - ORIGIN_N))


static func key_at(x: float, z: float) -> String:
	var e := x + ORIGIN_E
	var n := ORIGIN_N - z
	return key_of(int(floorf(e / 2000.0)) * 2, int(floorf(n / 2000.0)) * 2)


func build(k: String, noise: ImageTexture) -> void:
	key = k
	var p := k.split("_")
	e_km = int(p[0])
	n_km = int(p[1])
	name = "Tile_" + k
	var dir := DataPaths.file("tiles/%s/" % k)
	city = JSON.parse_string(FileAccess.get_file_as_string(dir + "city.json"))
	if city == null:
		return
	ElbBridges.attach(self)          # Elbbrücken: Modelle statt LoD2-Körper (scripts/elb_bridges.gd)
	RoadFix.apply(city, k, Rect2(center_of(e_km, n_km) - Vector2.ONE * SIZE * 0.5, Vector2.ONE * SIZE))     # versetzte Achsen, falsche Breiten (strasse)
	Underpass.prepare(city, k)       # bruecken: Widerlager und Gehwege unter Brücken (underpass.gd), nach RoadFix wegen city["_fix"]
	Vorplatz.vor(city, k)            # TUNNEL: Fahrbahn vor den Portalen am Waldschlößchen (tunnel_vorplatz.gd), nach RoadFix wegen city["_fix"]
	Carola.attach(self)              # carola: Königin-Carola-Brücke von 1895 mit Straßen und Verkehrsnetz (carola.gd)
	# Verkehr: Lage der Gleise in der Fahrbahn für Straßen und Verkehrsnetz, damit Markierung und Fahrwege dieselbe Aufteilung
	# haben (LaneLayout). Dazu die Bahnsteigkanten: Neben einer Insel fährt man an der haltenden Bahn vorbei, sonst wartet man
	# auf die Fahrgäste.
	if LaneLayout.lay_tracks(city) > 0 and city.has("graph"):
		var edge := PackedVector2Array()
		for pl in (city.get("stops", {}) as Dictionary).get("platforms", []):
			for q in pl["pts"]:
				edge.append(Vector2(q[0], q[1]))
		city["graph"]["platforms"] = edge
	SignalCtl.tune(city.get("graph", {}), city.get("signal_heads", []))   # Verkehr: Grünzeiten nach Belastung, bevor Leuchten und Verkehr sie lesen
	Landmarks.filter_stadt(city)      # Wahrzeichen: Mauern, Treppen und Becken im Zwinger kommen aus dem Modell
	Loebtau.daten(self)              # LÖBTAU: Kartendaten des Viertels, verteilt an scripts/loebtau_*.gd
	preload("res://scripts/gorki.gd").daten(self)              # GORKI: Häuser und Gärten um Maxim-Gorki- und Hans-Sachs-Straße
	Blasewitz.daten(self)          # BLASEWITZ: verteilt an scripts/blasewitz_*.gd
	Alleys.lay(city)                                    # Verkehr: Lücken zum Ausweichen in engen Straßen
	FacadeParts.apply(city, k)               # Aufrufzeile gebaeude: Gebäudeteile jenseits der Kachelgrenze ergänzen
	Wertstoff.daten(self)            # WERTSTOFFHÖFE: ersetzte Häuser, falsche Bäume, Leuchten, geparkte Autos (wertstoff.gd), nach den ergänzten Gebäudeteilen
	var meta = JSON.parse_string(FileAccess.get_file_as_string(dir + "terrain.json"))
	terrain = Terrain.new()
	terrain.name = "Terrain"
	_mods.append(terrain)
	if World.quitting:
		return
	build_step = "terrain"
	var _t_terrain := Time.get_ticks_msec()
	terrain.build(meta, noise, dir, center_of(e_km, n_km))
	if Time.get_ticks_msec() - _t_terrain > 150: print("Kachel %s: terrain %d ms" % [k, Time.get_ticks_msec() - _t_terrain])

	Altstadt.einbauen(self, noise)      # ALTSTADT: ersetzt LoD2-Gebäude durch Modelle, vor dem Gebäudebau (altstadt.gd)
	Nahbau.aufnehmen(self)
	Neustadt.einbauen(self, noise)      # NEUSTADT: Bauten der Inneren Neustadt, gleicher Weg wie bei der Altstadt (neustadt.gd)
	Moderne.einbauen(self, noise)       # MODERNE: Kulturpalast und andere Bauten der Moderne, gleicher Ablauf (moderne.gd)
	Wtc.einbauen(self, noise)           # WTC: World Trade Center und Häuser der Freiberger Straße (wtc.gd)
	Sporthallen.einbauen(self, noise)   # SPORT: Eishalle im Ostragehege und Ballsporthalle, gleicher Ablauf, innen begehbar (sporthallen.gd)
	Dynamo.einbauen(self, noise)        # DYNAMO: Rudolf-Harbig-Stadion, ersetzt die einfache Schüssel aus sports.gd (dynamo.gd)
	Einkauf.einbauen(self, noise)       # EINKAUF: Simmel-Center am Albertplatz und Elbepark, gleicher Ablauf (einkauf.gd)
	Nahbau.aufnehmen(self)
	Kirchen.einbauen(self, noise)       # KIRCHEN: Kirchen und Rathäuser der Stadtteile, gleicher Weg wie bei der Altstadt (kirchen.gd)
	Pillnitz.einbauen(self, noise)      # PILLNITZ: Schloss Pillnitz und Orte am Elbweg, gleicher Weg wie bei der Altstadt (pillnitz.gd)
	Postplatz.einbauen(self, noise)     # POSTPLATZ: Käseglocke, Postmeilensäule, Haltestellendächer (postplatz.gd)
	StadtteilBauten.einbauen(self, noise)          # Aufrufzeile stadtteile: Einzelbauten mit eigenem Modell, vor den Gebäuden
	Presse.einbauen(self, noise)        # HAUS DER PRESSE und Bahnbögengalerie: eigene Modelle, vor den Gebäuden (presse.gd)
	Messe.einbauen(self, noise)         # MESSE: Hallen und Schlachthofbauten im Ostragehege, vor den Gebäuden (messe.gd)
	Loebtau.vor(self, noise)            # LÖBTAU: eigene Modelle, vor den Gebäuden
	Blasewitz.vor(self, noise)          # BLASEWITZ: verteilt an scripts/blasewitz_*.gd
	Trachenberge.vor(self, noise)       # TRACHENBERGE: Modelle und Fassadenvorgaben (trachenberge.gd)
	Nahbau.aufnehmen(self)              # Feinteile der Bauwerke gleich wieder freigeben, sie laden erst in Kameranähe
	buildings = Buildings.new()
	buildings.name = "Buildings"
	_mods.append(buildings)
	if World.quitting:
		return
	buildings.passages = city.get("passages", [])
	buildings.shops = city.get("life", {}).get("shops", [])
	build_step = "buildings"
	var _t_buildings := Time.get_ticks_msec()
	var photo_list := PhotoFacades.load_list(k, dir)
	buildings.tile_key = k
	buildings.terrain = terrain
	Loschwitz.einbauen(self, noise)          # Bergbahnen und Bauten in Loschwitz (loschwitz.gd)
	buildings.roads = city["roads"]          # Aufrufzeile gebaeude: Haustüren zur Straße
	buildings.build(Landmarks.filter_buildings(city["buildings"]), noise)
	if Time.get_ticks_msec() - _t_buildings > 150: print("Kachel %s: buildings %d ms" % [k, Time.get_ticks_msec() - _t_buildings])
	if not photo_list.is_empty():
		var pf := PhotoFacades.new()
		pf.name = "PhotoFacades"
		_mods.append(pf)
		pf.build(terrain, k, dir, photo_list)
	Vorgarten.einbauen(self)                 # Aufrufzeile stadtteile: Zäune, Hecken und Wege der Vorgärten, nach den Gebäuden
	Loebtau.nach(self, noise)                # LÖBTAU: Ausstattung nach den Gebäuden
	Blasewitz.nach(self, noise)          # BLASEWITZ: verteilt an scripts/blasewitz_*.gd
	landmarks = Landmarks.new()
	landmarks.name = "Landmarks"
	_mods.append(landmarks)
	if World.quitting:
		return
	build_step = "landmarks"
	var _t_landmarks := Time.get_ticks_msec()
	landmarks.build(terrain, noise)
	Nahbau.aufnehmen(self)
	if Time.get_ticks_msec() - _t_landmarks > 150: print("Kachel %s: landmarks %d ms" % [k, Time.get_ticks_msec() - _t_landmarks])

	water = Water.new()
	water.name = "Water"
	_mods.append(water)
	if World.quitting:
		return
	build_step = "water"
	var _t_water := Time.get_ticks_msec()
	water.build(city["water"], noise)
	if Time.get_ticks_msec() - _t_water > 150: print("Kachel %s: water %d ms" % [k, Time.get_ticks_msec() - _t_water])

	road_index = RoadIndex.new()
	build_step = "road_index"
	var _t_road_index := Time.get_ticks_msec()
	road_index.build(city["roads"])
	# Wege über Plätze brauchen die Bodenmaske der Kartendaten. Liegt der Straßenraum im Zwischenspeicher, lädt terrain.gd sie nicht
	if terrain._job >= 0:
		Terrain.Parallel.wait(terrain._job)
		terrain._job = -1
	if terrain._s0 == null:
		terrain._s0 = Image.load_from_file(terrain.data_dir + "splat0.png")
	Vorplatz.boden(terrain, k)       # TUNNEL: Höhen dazu, vor den Straßen und nach dem Einlesen der Kollision
	city["walks"] = Peds.side_walks(city, road_index, terrain)       # FAHRZEUGE: Gehwege und Wege über Plätze schon im Ladefaden rechnen
	if Time.get_ticks_msec() - _t_road_index > 150: print("Kachel %s: road_index %d ms" % [k, Time.get_ticks_msec() - _t_road_index])
	roads_node = Roads.new()
	roads_node.name = "Roads"
	_mods.append(roads_node)
	if World.quitting:
		return
	build_step = "roads_node"
	var _t_roads_node := Time.get_ticks_msec()
	roads_node.build(terrain, city, road_index)
	Loebtau.boden(self, noise)               # LÖBTAU: was auf Gehweg und Fahrbahn liegt, erst jetzt gibt es Bordsteine und angehobene Gehwege
	Wertstoff.boden(self, noise)             # WERTSTOFFHÖFE: Mulden, Zäune, Bauten und Leute auf dem fertigen Gelände
	Blasewitz.boden(self, noise)          # BLASEWITZ: verteilt an scripts/blasewitz_*.gd
	if Time.get_ticks_msec() - _t_roads_node > 150: print("Kachel %s: roads_node %d ms" % [k, Time.get_ticks_msec() - _t_roads_node])

	if not (city.get("tunnels", []) as Array).is_empty() and not OS.has_environment("DRESDEN_NOTUNNELS"):
		var tunnels := Tunnels.new()
		tunnels.name = "Tunnels"
		_mods.append(tunnels)
		tunnels.build(terrain, city["tunnels"], center_of(e_km, n_km))
		tunnels.build_troughs(city.get("troughs", []))
		var tm := tunnels.mask_image()
		if tm != null and not OS.has_environment("DRESDEN_NOTUNMASK"):
			terrain.set_tunnel_mask(tm)

	walls = Walls.new()
	walls.name = "Walls"
	_mods.append(walls)
	if World.quitting:
		return
	build_step = "walls"
	var _t_walls := Time.get_ticks_msec()
	Vorplatz.mauern(terrain, city)
	walls.build(terrain, city)
	if Time.get_ticks_msec() - _t_walls > 150: print("Kachel %s: walls %d ms" % [k, Time.get_ticks_msec() - _t_walls])

	dressing = Dressing.new()
	dressing.name = "Dressing"
	_mods.append(dressing)
	if World.quitting:
		return
	build_step = "dressing"
	var _t_dressing := Time.get_ticks_msec()
	if OS.has_environment("DRESDEN_TRACE"): print("Kachel %s: %s start" % [k, "dressing"])
	dressing.build(terrain, city, road_index)
	if OS.has_environment("DRESDEN_TRACE"): print("Kachel %s: %s ende" % [k, "dressing"])
	if Time.get_ticks_msec() - _t_dressing > 150: print("Kachel %s: dressing %d ms" % [k, Time.get_ticks_msec() - _t_dressing])

	var life := StreetLife.new()
	life.name = "StreetLife"
	_mods.append(life)
	if World.quitting:
		return
	build_step = "life"
	var _t_life := Time.get_ticks_msec()
	if OS.has_environment("DRESDEN_TRACE"): print("Kachel %s: %s start" % [k, "life"])
	life.build(terrain, city.get("life", {}))
	terrain.mask = null                      # Bodenmaske (21 MB): ab hier fragt niemand mehr danach
	if OS.has_environment("DRESDEN_TRACE"): print("Kachel %s: %s ende" % [k, "life"])
	if Time.get_ticks_msec() - _t_life > 150: print("Kachel %s: life %d ms" % [k, Time.get_ticks_msec() - _t_life])

	var stops := Stops.new()
	stops.name = "Stops"
	_mods.append(stops)
	if World.quitting:
		return
	build_step = "stops"
	var _t_stops := Time.get_ticks_msec()
	stops.build(terrain, city.get("stops", {}))
	# Wartehallen leuchten nachts mit: gleicher Lichtvorrat wie die Straßenlaternen
	for h in stops.light_heads:
		dressing.lamp_heads.append(h)
		dressing.lamp_kinds.append(StreetLights.SHELTER)
	if Time.get_ticks_msec() - _t_stops > 150: print("Kachel %s: stops %d ms" % [k, Time.get_ticks_msec() - _t_stops])
	RenderUtil.gi_off(stops)

	if city.has("sports"):
		var sports := Sports.new()
		sports.name = "Sports"
		_mods.append(sports)
		if World.quitting:
			return
		build_step = "sports"
		sports.build(terrain, city["sports"])
		RenderUtil.gi_off(sports)

	if city.has("allotments"):
		var allot := Allotments.new()
		allot.name = "Allotments"
		_mods.append(allot)
		if World.quitting:
			return
		build_step = "allotments"
		var _t_al := Time.get_ticks_msec()
		allot.build(terrain, city["allotments"])
		if Time.get_ticks_msec() - _t_al > 150: print("Kachel %s: allotments %d ms" % [k, Time.get_ticks_msec() - _t_al])
		RenderUtil.gi_off(allot)

	parked = ParkedCars.new()
	parked.name = "Parked"
	_mods.append(parked)
	if World.quitting:
		return
	build_step = "parked"
	var _t_parked := Time.get_ticks_msec()
	if OS.has_environment("DRESDEN_TRACE"): print("Kachel %s: %s start" % [k, "parked"])
	parked.build(terrain, city)
	if OS.has_environment("DRESDEN_TRACE"): print("Kachel %s: %s ende" % [k, "parked"])
	if Time.get_ticks_msec() - _t_parked > 150: print("Kachel %s: parked %d ms" % [k, Time.get_ticks_msec() - _t_parked])

	tram_container = Node3D.new()
	tram_container.name = "TramRails"
	_mods.append(tram_container)
	if World.quitting:
		return
	# Kleinteile und Wasser aus der globalen Beleuchtung nehmen (siehe RenderUtil.gi_off)
	for gm in [dressing, life, parked, water, tram_container]:
		RenderUtil.gi_off(gm)
	Nahbau.aufnehmen(self)          # Feinteile der Bauwerke erst laden, wenn die Kamera herankommt
	# Nur der Bau braucht Umrisse und Brückennetze der Karte. Als Dictionary belegen sie das Zehnfache der Datei
	for schluessel: String in ["buildings", "bridge_meshes", "bridge_arches"]:
		city.erase(schluessel)
	Traffic.vorrechnen(city.get("graph", {}))
	if terrain != null:
		GroundCover.gaerten_malen(terrain, city.get("allotments", {}))
	# Kinder vorübergehend lösen: der Manager hängt sie zeitbudgetiert wieder ein
	for m: Node in _mods:
		if m.has_method("boden_formen"):
			m.call("boden_formen")
	var lst: Array = []
	for m: Node in _mods:
		_kollision_teilen(m)
		var kids: Array = m.get_children()
		for c in kids:
			m.remove_child(c)
		lst.append([m, kids])
	_mods = lst
	ok = true


const HOEHENFELD := 251             # Punkte je Seite eines Kollisionsfelds: 1,8 ms beim Einhängen, 501 Punkte kosten 6,6 ms


static func _hoehenfeld_teilen(m: Node, koerper: StaticBody3D, form: CollisionShape3D) -> void:
	## Kollisionsfeld des Geländes (501 Punkte je Seite) vierteln. Auch das Höhenfeld baut Jolt erst beim Einhängen auf dem Hauptfaden.
	## Erst hier, am Ende des Baus: Tunnel, Autobahn und Altstadt ändern die großen Felder vorher noch und rechnen mit ihrer Größe
	var feld: HeightMapShape3D = form.shape
	var w := feld.map_width
	if w != feld.map_depth or w <= HOEHENFELD or (w - 1) % (HOEHENFELD - 1) != 0:
		return
	var d := feld.map_data
	var s := HOEHENFELD - 1
	var n := (w - 1) / s
	for j in n:
		for i in n:
			var data := PackedFloat32Array()
			for r in s + 1:
				var ab := (j * s + r) * w + i * s
				data.append_array(d.slice(ab, ab + s + 1))
			var teil := HeightMapShape3D.new()
			teil.map_width = s + 1
			teil.map_depth = s + 1
			teil.map_data = data
			var cs := CollisionShape3D.new()
			cs.shape = teil
			var neu := StaticBody3D.new()
			neu.name = "%s_%d_%d" % [koerper.name, i, j]
			neu.position = koerper.position + Vector3((i + 0.5) * s - (w - 1) * 0.5, 0.0, (j + 0.5) * s - (w - 1) * 0.5)
			neu.collision_layer = koerper.collision_layer
			neu.collision_mask = koerper.collision_mask
			neu.physics_material_override = koerper.physics_material_override
			for g: StringName in koerper.get_groups():
				neu.add_to_group(g)
			for meta: StringName in koerper.get_meta_list():
				neu.set_meta(meta, koerper.get_meta(meta))
			neu.add_child(cs)
			m.add_child(neu)
			Ladetakt.menge(Ladetakt.JE_BILD / 2)       # die Hülle rechnet der Hauptfaden
	m.remove_child(koerper)
	koerper.free()


const NETZ_FLAECHEN := 2500        # Dreiecke je Kollisionskörper, das Einhängen kostet auf einem M5 Pro 0,5 ms je 1000


static func _kollision_teilen(m: Node) -> void:
	## Große Kollisionsnetze auf mehrere Körper verteilen. Jolt baut den Suchbaum eines Netzes erst beim Einhängen, auf dem
	## Hauptfaden: Rathaus, Schloss oder ein Straßenzug hielten das Bild bis 24 ms an. Die Teile kommen über mehrere Bilder verteilt
	for k: Node in m.get_children():
		if not k is StaticBody3D or k is AnimatableBody3D or k.get_script() != null:
			continue
		var koerper: StaticBody3D = k
		for c: Node in koerper.get_children():
			var form := c as CollisionShape3D
			if form != null and form.shape is HeightMapShape3D and not form.disabled:
				_hoehenfeld_teilen(m, koerper, form)
				break
			if form == null or not form.shape is ConcavePolygonShape3D or form.disabled:
				continue
			var netz: ConcavePolygonShape3D = form.shape
			var f := netz.get_faces()
			var je := NETZ_FLAECHEN * 3
			if f.size() <= je * 3 / 2:
				continue
			for ab in range(je, f.size(), je):
				var teil := ConcavePolygonShape3D.new()
				teil.backface_collision = netz.backface_collision
				teil.set_faces(f.slice(ab, ab + je))
				var cs := CollisionShape3D.new()
				cs.shape = teil
				cs.transform = form.transform
				var neu := StaticBody3D.new()
				neu.transform = koerper.transform
				neu.collision_layer = koerper.collision_layer
				neu.collision_mask = koerper.collision_mask
				neu.physics_material_override = koerper.physics_material_override
				for g: StringName in koerper.get_groups():
					neu.add_to_group(g)
				for meta: StringName in koerper.get_meta_list():
					neu.set_meta(meta, koerper.get_meta(meta))
				neu.add_child(cs)
				m.add_child(neu)
			netz.set_faces(f.slice(0, je))
