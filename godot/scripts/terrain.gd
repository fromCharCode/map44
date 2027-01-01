class_name Terrain
extends Node3D
## Gelände: Höhenraster (float32, 1 m) wird im Vertex-Shader angewendet.
## Chunks von 64 m mit zwei Detailstufen; Kollision über HeightMapShape3D.

const WERKSTOFF_VORRAT := preload("res://scripts/werkstoff_vorrat.gd")
const CHUNK := 125.0  # 16×16 Stücke je Kachel (früher 62,5 m = 2048 Instanzen je Kachel: Ruckler beim Einhängen,
                      # ~1000 Zeichenaufrufe allein fürs Gelände)
const LOD0_N := 125  # 1 m Raster, deckungsgleich mit den Stützstellen von height_at (128 lag bis 2 cm daneben)
const LODM_N := 50   # 2,5 m Raster
const LOD1_N := 32   # 4 m Raster
const LOD2_N := 12   # 10,4 m Raster
## Wechsel von 1 auf 2,5 m und von dort auf 4 m, gemessen zur Mitte eines Stücks. Bis 300 m im 1-m-Raster waren es auf der
## Käthe-Kollwitz-Straße 944.000 sichtbare Dreiecke, viele kleiner als ein Bildpunkt (2,6 von 16 ms)
const WEIT_M := 150.0
const WEIT_1 := 300.0
## Von hier an ist auch das 4-m-Raster feiner als nötig: Im Großen Garten standen 1,7 Millionen Dreiecke im Bild, fast alle weit weg
const WEIT_2 := 700.0
const SENKUNG_2 := 0.15
const SENKUNG := 0.05            # Meter: Das gröbere Raster ragt an Kanten sonst durch Markierungen, die knapp über dem Boden liegen

var world_size := 2000.0
var material: ShaderMaterial
var heights: PackedFloat32Array
var grid_w := 2000
var center := Vector2.ZERO
var data_dir := "res://data/"
var ortho_tex: ImageTexture
var cover: Image                 # 1000² (2 m): R = Wiese, G = Wald, B = frei (kein Weg/keine Straße) – für GroundCover
static var _arrays_cache := {}
static var _grid_cache := {}
const Parallel := preload("res://scripts/parallel.gd")
const StreetCache := preload("res://scripts/street_cache.gd")


func build(meta: Dictionary, noise: ImageTexture, dir: String = "res://data/", ctr: Vector2 = Vector2.ZERO) -> void:
	data_dir = dir
	center = ctr
	grid_w = int(meta["width"])
	world_size = float(grid_w)
	var bytes := FileAccess.get_file_as_bytes(data_dir + "terrain.f32")
	heights = Landmarks.ebnen(bytes.to_float32_array(), grid_w, center)      # Zwingerhof ohne Erdhaufen
	_inputs = _landing_inputs()
	_job = Parallel.start(3, _load_street)       # wird erst in set_roads gebraucht
	_make_cover(null, null)
	var baked := load_baked(data_dir) if bake_images.is_empty() else bake_images
	var s1: Image
	var s2: Image
	var ortho: Image
	if not baked.is_empty():
		# vorgebacken (exportiertes Spiel; Datenpaket aus tools/package_release.sh)
		s1 = baked["s1"]
		s2 = baked["s2"]
		ortho = baked["ortho"]
	else:
		var imgs := prepare_images(data_dir)
		s1 = imgs["s1"]
		s2 = imgs["s2"]
		ortho = imgs["ortho"]
	if not _arrays_cache.has("a"):
		_arrays_cache["a"] = ground_arrays(_ground_size())
	var arrays: Dictionary = _arrays_cache["a"]
	material = ShaderMaterial.new()
	material.shader = load("res://shaders/terrain.gdshader")
	material.set_shader_parameter("splat1", Ladetakt.bild(s1))
	material.set_shader_parameter("splat2", Ladetakt.bild(s2))
	ortho_tex = Ladetakt.bild(ortho)
	material.set_shader_parameter("ortho", ortho_tex)
	material.set_shader_parameter("noise_tex", noise)
	material.set_shader_parameter("albedo_arr", arrays["albedo"])
	material.set_shader_parameter("normal_arr", arrays["normal"])
	material.set_shader_parameter("rh_arr", arrays["rh"])
	material.set_shader_parameter("tile_m", arrays["tiles"])
	material.set_shader_parameter("rock_col", TexLib.texture("rock_cliff", "albedo", 2048))
	material.set_shader_parameter("rock_nor", TexLib.texture("rock_cliff", "normal", 2048))
	material.set_shader_parameter("rock_rgh", TexLib.texture("rock_cliff", "rough"))
	material.set_shader_parameter("detail", _detail)
	material.set_shader_parameter("world_size", world_size)
	material.set_shader_parameter("tile_center", center)

	if not _grid_cache.has(0):
		_grid_cache[0] = _grid(LOD0_N)
		_grid_cache[1] = _grid(LOD1_N)
		_grid_cache[2] = _grid(LODM_N, SENKUNG)
		_grid_cache[3] = _grid(LOD2_N, SENKUNG_2)
	var mesh0: ArrayMesh = _grid_cache[0]
	var mesh1: ArrayMesh = _grid_cache[1]
	var n := int(world_size / CHUNK)
	var half := world_size * 0.5
	# Höhe wird im Vertex-Shader verschoben -> Begrenzungsbox muss die echte Höhe der Kachel umfassen
	# (Dresden reicht bis ~ +270 m über base_height; vorher fest -60..+140 m -> Geländestücke fielen weg)
	var hmin := float(meta.get("min", -60.0)) - 5.0
	var hmax := float(meta.get("max", 140.0)) + 15.0
	var chunk_aabb := AABB(Vector3(0, hmin, 0), Vector3(CHUNK, hmax - hmin, CHUNK))
	var cn := int(CHUNK)
	for j in n:
		for i in n:
			var pos := Vector3(i * CHUNK - half + center.x, 0.0, j * CHUNK - half + center.y)
			# Box je Stück aus den echten Höhen (grob alle 4 m + Rand) statt der Höhe der ganzen Kachel:
			# besseres Culling (auch Schatten) und weniger SDFGI-Arbeit
			var lo := 1e9
			var hi := -1e9
			var r0 := j * cn
			var c0 := i * cn
			for rr in range(r0, mini(r0 + cn + 1, grid_w), 4):
				var row := rr * grid_w
				for cc in range(c0, mini(c0 + cn + 1, grid_w), 4):
					var hv := heights[row + cc]
					lo = minf(lo, hv)
					hi = maxf(hi, hv)
			if lo > hi:
				lo = hmin
				hi = hmax
			chunk_aabb = AABB(Vector3(0, lo - 9.0, 0), Vector3(CHUNK, hi - lo + 13.0, CHUNK))
			var m0 := MeshInstance3D.new()
			m0.mesh = mesh0
			m0.position = pos
			m0.custom_aabb = chunk_aabb
			m0.material_override = material
			m0.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			# Sichtweite misst Godot zur Mitte der Box; Ränder mit Schürzen -> harter Wechsel ohne Überblenden
			# (Überblenden zeichnete im Randbereich beide Stufen mit Dither-Transparenz)
			# Beide Stufen wechseln bei genau derselben Entfernung und ohne `margin`: Ohne Überblenden wirkt der Rand
			# als Schaltabstand, ein frisch geladenes Feld zwischen 270 und 330 m bliebe in beiden Stufen unsichtbar.
			m0.visibility_range_end = WEIT_M
			m0.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
			add_child(m0)
			for s: Array in [[2, WEIT_M, WEIT_1], [3, WEIT_2, 0.0]]:
				var mm := MeshInstance3D.new()
				mm.mesh = _grid_cache[s[0]]
				mm.position = pos
				mm.custom_aabb = chunk_aabb
				mm.material_override = material
				mm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				mm.visibility_range_begin = s[1]
				mm.visibility_range_end = s[2]
				mm.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
				add_child(mm)
			var m1 := MeshInstance3D.new()
			m1.mesh = mesh1
			m1.position = pos
			m1.custom_aabb = chunk_aabb
			m1.material_override = material
			m1.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			m1.visibility_range_begin = WEIT_1
			m1.visibility_range_end = WEIT_2
			m1.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
			add_child(m1)


# --- Straßenraum: Bordsteine, angehobener Gehwegstreifen ------------------------------------------------
# Das Höhenraster hat 1 m, ein Bordstein ist 15 cm breit: die Stufe kann nur eigene Geometrie zeigen (roads.gd _curbs).
# Darunter wird das Gelände auf Fahrbahnhöhe gelegt, der Streifen dahinter läuft vom Bordstein auf die natürliche
# Höhe aus. height_at() und die Kollision kennen diese Oberfläche, damit nichts im Gehweg versinkt.
const RoadFix := preload("res://scripts/road_fix.gd")
const LQ := 0.004                # Höhenstufe von _lift
var curbs: Array = []            # Linien aus CurbLines (roads.gd baut daraus die Geometrie)
var stairs: Array = []           # Freitreppen: a (Fußpunkt), t (Richtung), l (Länge), y0, y1, hw (halbe Breite)
var _s0: Image                   # Bodenmaske, bis set_roads() sie hochlädt
const ShortDecks := preload("res://scripts/short_decks.gd")
var short_decks: Array = []      # kurze Brücken mit durchlaufender Straße (scripts/short_decks.gd)
var _raised := false
var _gang := {}                  # Kartendaten mit den kurzen Brücken als gewöhnlicher Straße, nur während set_roads
var over := {}                   # Rasterpunkt -> Straßenhöhe auf kurzen Brücken, wo heights das Bachbett enthält
var on_deck := {}                # Zellen zu 0,25 m, die der Grundriss dieser Brücken berührt; over reicht einen Meter weiter
var _lift := PackedByteArray()   # je Rasterpunkt: Oberfläche des Gehwegstreifens über dem Gelände in LQ
var _done := false
var _job := -1                   # laufender Auftrag _load_street
var _col := PackedFloat32Array() # Kollisionsraster, bis der Körper gebaut ist
var _key := PackedByteArray()    # Kennung der Eingaben (StreetCache)
var _inputs: Array = []          # Eingaben der Anleger für den Schlüssel, vor den Paketen gelesen
var _ids: Array = []             # Prüfsummen von Höhen, Kollision und Kartendaten vor dem Bau
var from_cache := false          # Straßenraum stammt aus dem Zwischenspeicher (Diagnose)
var _cached := {}                # Straßenraum aus dem Zwischenspeicher
var _cut: Image                  # von den Anlegern gelesener Ausschnitt der Bodenmaske aus dem Zwischenspeicher
var _cut_w := 0                  # Breite der ganzen Maske in Pixeln, solange der Ausschnitt gilt
var _cut_rect := Rect2i()        # seine Lage
var _read_rect := Rect2i()       # von den Anlegern in diesem Bau gelesener Bereich
var _read_log := false
var _before: Array = []          # Stand vor den Anlegern aus einer veralteten Datei, siehe _replay_landings
static var bake_to := ""         # nur beim Vorbacken: Zieldatei
static var bake_images := {}     # dabei schon fertige Kacheltexturen, sonst komprimiert build sie noch einmal
static var street_only := false  # Vorbacken und Prüfungen: Tile.build endet nach den Straßen
var store_job := -1              # Auftrag, der das Ergebnis ablegt
var stored := 0                  # geschriebene Bytes
var mask: Image                  # Bodenmaske 1 m je Pixel für Straßen, Mauern, Bewuchs und Straßenleben (tile.gd gibt sie danach frei)
var _wege: Image                 # Wegränder aus tools/wegraender.py, nur während des Rechnens
var _umbuchen := {}              # dazu die Umbuchungen dicht an der Fahrbahn, siehe _path_edges
var belag: Image                 # Belagsbild 1 m je Pixel, ebenso
var _fern: Image                 # Fernkarte der Grundflächen aus tools/fernkarte.py, null ohne Eintrag


func _surface_image(city: Dictionary) -> Image:
	## Belag je Fahrbahn aus OSM (surface): R = Pflaster oder unbefestigt, G = Fahrtrichtung in 32 Stufen auf 180°
	## (Pflasterreihen liegen quer dazu), 192 = Schnellstraße, 255 = unbefestigt. Entlang der Straßenbahn steht die Gleisrichtung.
	## Gezeichnet wird zeilenweise mit Image.fill_rect: Einzelpixel kosteten hier mehrere hundert Millisekunden je Kachel.
	## Darunter liegt der Belag der Fußwege, Plätze und Grünflächen aus OSM, vorab gezeichnet (tools/wegebelag.py).
	## Abseits der Fahrbahnen trägt R die Klasse der Grundfläche ohne Kartenmaske (4 * Klasse, höchstens 28).
	var img := _path_image()
	var ox := center.x - world_size * 0.5
	var oz := center.y - world_size * 0.5
	for ph in 2:
		for r in city.get("roads", []):
			if bool(r["bridge"]):
				continue
			var sf := String(r.get("surf", ""))
			var hw := float(r["width"]) * 0.5
			if ph == 0:
				if sf != "":
					_paint_surface(img, ox, oz, r["pts"], hw + 0.8, 255, 255 if sf == "unbefestigt" else -1)
			elif sf == "":
				var cls := String(r["cls"])
				if cls in ["motorway", "motorway_link", "trunk", "trunk_link"]:
					_paint_surface(img, ox, oz, r["pts"], hw + 0.8, 0, 192)       # Schnellstraße: ohne Schäden
				elif cls in ["primary", "secondary", "tertiary"]:
					# durchgehende Hauptstraße behält an Einmündungen ihren Asphalt
					_paint_surface(img, ox, oz, r["pts"], hw, 0, 0)
	for r in city.get("rails", []):
		if String(r["kind"]) == "tram" and not bool(r["bridge"]):
			_paint_surface(img, ox, oz, r["pts"], 1.8, -1, -1)
	return img


func _path_edges() -> void:
	## Wege durch Wiesen und Parks sowie Plätze mit gerader Kante: Die Maske der Kartendaten ist ohne Kantenglättung gerastert,
	## ihr Rand wellt sich um 10 bis 20 cm und wirkt von Weitem gezackt. tools/wegraender.py hat die Kanten zurückgewonnen und
	## als Abstandsrampe abgelegt; ersetzt werden nur Pixel abseits von Fahrbahn und Gleisen (Alpha 1 oder 2 von 255 = gilt).
	var img := _wege
	var js := _umbuchen
	_wege = null
	_umbuchen = {}
	if img == null or _s0.get_format() != Image.FORMAT_RGBA8 or img.get_size() != _s0.get_size():
		return
	_s0.blit_rect_mask(img, img, Rect2i(Vector2i.ZERO, img.get_size()), Vector2i.ZERO)
	# Dicht an der Fahrbahn nur umbuchen, dort hat curb_lines.gd die Bordecken schon in die Maske gerundet: Platz wird
	# Gehweg oder entfällt, wo in Wirklichkeit Rasen liegt. "voll" schließt die Aussparungen unter Straßenbäumen
	if js.is_empty():
		return
	var data := _s0.get_data()
	for k in 3:
		var n := int(js["n"][k])
		if n == 0:
			continue
		var runs := Marshalls.base64_to_raw(js[["gehweg", "rasen", "voll"][k]]).decompress(n, FileAccess.COMPRESSION_DEFLATE).to_int32_array()
		for i in range(0, runs.size(), 2):
			for o in range(runs[i] * 4, (runs[i] + runs[i + 1]) * 4, 4):
				if k == 0:
					data[o + 1] = mini(data[o + 1] + data[o + 2], 255)
				elif k == 2:
					data[o + 1] = 255 - maxi(data[o], data[o + 3])
				data[o + 2] = 0
	_s0.set_data(_s0.get_width(), _s0.get_height(), false, Image.FORMAT_RGBA8, data)


func _load_paths() -> void:
	var fn := "res://assets/strasse/wege/" + data_dir.trim_suffix("/").get_file() + ".json"
	if not FileAccess.file_exists(fn):
		return
	var js = JSON.parse_string(FileAccess.get_file_as_string(fn))
	var img := Image.new()
	if js is Dictionary and js.has("webp") and img.load_webp_from_buffer(Marshalls.base64_to_raw(js["webp"])) == OK and img.get_format() == Image.FORMAT_RGBA8:
		_wege = img
		_umbuchen = js if js.has_all(["gehweg", "rasen", "voll", "n"]) else {}


const WEG_HUB := 0.10            # so weit folgt das Gelände am Wegrand dem Mittel ganz, beim Doppelten gar nicht mehr


func _level_paths(col: PackedFloat32Array) -> void:
	## Am Rand freier Wege schwankt das Geländemodell von Meter zu Meter um 2 bis 3 cm. Bei flachem Blick verdeckt jede kleine
	## Welle ein Stück der Kante, sie wirkt dann gezackt, obwohl die Maske gerade ist. Die Zellen beiderseits der Kante folgen
	## deshalb dem Mittel ihrer Umgebung (rund 4 m). Wo es weiter abweicht, steht dort eine Stufe oder Böschung, die bleibt.
	## Das muss vor den Bordlinien geschehen, die das Gelände lesen. Umgebucht wird erst danach (_path_edges), die Kanten in
	## _wege gelten aber schon für den umgebuchten Zustand
	var w := grid_w
	if _wege == null or _wege.get_width() != w or _wege.get_height() != w or heights.size() != w * w:
		return
	var weich := Image.create_from_data(w, w, false, Image.FORMAT_RF, heights.to_byte_array())
	weich.resize(w / 2, w / 2, Image.INTERPOLATE_BILINEAR)
	weich.resize(w / 4, w / 4, Image.INTERPOLATE_BILINEAR)
	weich.resize(w, w, Image.INTERPOLATE_CUBIC)
	var low := weich.get_data().to_float32_array()
	var px := _wege.get_data()
	var mit_col := col.size() == (w + 1) * (w + 1)
	var teile: Array = []
	teile.resize(32)
	Parallel.run(32, func level_paths_1(t: int) -> void:
		var id := PackedInt32Array()
		var dh := PackedFloat32Array()
		var ic := PackedInt32Array()
		var dc := PackedFloat32Array()
		for z in range(maxi(w * t / 32, 1), mini(w * (t + 1) / 32, w - 1)):
			for i in range(z * w + 1, z * w + w - 1):
				if px[i * 4 + 3] != 1:                # 2 = nur die Maske ersetzen
					continue
				var d := low[i] - heights[i]
				if absf(d) < 2.0 * WEG_HUB:
					id.append(i)
					dh.append(d * clampf(2.0 - absf(d) / WEG_HUB, 0.0, 1.0))
				if mit_col:                          # Kollision: Punkte auf den Zellecken
					var c := i + z                     # eine Spalte mehr je Zeile
					d = (low[i] + low[i - 1] + low[i - w] + low[i - w - 1]) * 0.25 - col[c]
					if absf(d) < 2.0 * WEG_HUB:
						ic.append(c)
						dc.append(d * clampf(2.0 - absf(d) / WEG_HUB, 0.0, 1.0))
		teile[t] = [id, dh, ic, dc])
	for q: Array in teile:
		var id: PackedInt32Array = q[0]
		var d: PackedFloat32Array = q[1]
		for j in id.size():
			heights[id[j]] += d[j]
		id = q[2]
		d = q[3]
		for j in id.size():
			col[id[j]] += d[j]


func _track_edges() -> void:
	## Gleisbereich der Straßenbahn mit gerader Kante: Die gerasterte Maske der Kartendaten schwankt dort um 10 bis 20 cm.
	## Die vorgerechnete Abstandsrampe (tools/gleispflaster.py) ersetzt sie im Alphakanal; ohne Datei bleibt die alte Maske.
	var fn := "res://assets/strasse/gleis/" + data_dir.trim_suffix("/").get_file() + ".json"
	if not FileAccess.file_exists(fn) or _s0.get_width() != 2000 or _s0.get_format() != Image.FORMAT_RGBA8:
		return
	var js = JSON.parse_string(FileAccess.get_file_as_string(fn))
	if not (js is Dictionary):
		return
	if _s0.has_mipmaps():
		_s0.clear_mipmaps()
	var data := _s0.get_data()
	# Ohne Vorsatz: Großpflaster zwischen den Schienen. Mit "a": Schienen in durchgehendem Asphalt, dort wird das Gleis zur Fahrbahn
	for vor: String in ["", "a"]:
		if int(js.get("n" + vor + "v", 0)) == 0:
			continue
		var runs := Marshalls.base64_to_raw(js[vor + "s"]).decompress(int(js["n" + vor + "s"]), FileAccess.COMPRESSION_DEFLATE).to_int32_array()
		var val := Marshalls.base64_to_raw(js[vor + "v"]).decompress(int(js["n" + vor + "v"]), FileAccess.COMPRESSION_DEFLATE)
		var asphalt := vor == "a"
		var j := 0
		for i in range(0, runs.size(), 2):
			var o := runs[i] * 4
			for k in runs[i + 1]:
				if asphalt:
					data[o] = maxi(data[o], val[j])
					data[o + 3] = 0
				else:
					data[o + 3] = val[j]
				o += 4
				j += 1
	_s0.set_data(2000, 2000, false, Image.FORMAT_RGBA8, data)


func _path_image() -> Image:
	## Wegebelag der Kachel im Grünkanal (128 + 4 * Kennzahl, siehe shaders/terrain.gdshader). Ohne Datei oder Eintrag
	## bleibt das Bild leer, der Shader wählt den Belag dann wie bisher nach Viertel und Platzgröße
	var fn := "res://assets/strasse/belag/" + data_dir.trim_suffix("/").get_file() + ".json"
	if FileAccess.file_exists(fn):
		var js = JSON.parse_string(FileAccess.get_file_as_string(fn))
		var png: PackedByteArray = Marshalls.base64_to_raw(String(js["png"])) if js is Dictionary and js.has("png") else PackedByteArray()
		if js is Dictionary and js.has("fern"):
			var far := Image.new()
			if far.load_webp_from_buffer(Marshalls.base64_to_raw(String(js["fern"]))) == OK:
				far.convert(Image.FORMAT_RGBA8)
				far.generate_mipmaps()
				_fern = far
		var img := Image.new()
		if not png.is_empty() and img.load_png_from_buffer(png) == OK and img.get_width() == 2000 and img.get_height() == 2000:
			img.convert(Image.FORMAT_RG8)
			return img
	return Image.create_empty(2000, 2000, false, Image.FORMAT_RG8)


func ground_class(x: float, z: float) -> int:
	## Klasse der Grundfläche aus tools/grundflaechen.py: 1 Rasen, 2 Pflaster, 3 Asphalt, 4 Splitt, 5 Waldboden, 0 keine Angabe (dann
	## gelten die Kartenmasken). Maßgeblich für Boden und Bewuchs. Nur während des Kachelbaus
	if belag == null:
		return 0
	var px := int(x - center.x + world_size * 0.5)
	var pz := int(z - center.y + world_size * 0.5)
	if px < 0 or pz < 0 or px >= belag.get_width() or pz >= belag.get_height():
		return 0
	var v := belag.get_pixel(px, pz).r8
	return v >> 2 if v < 32 else 0


func asphalt_at(x: float, z: float) -> bool:
	## Fahrbahn aus Asphalt (kein Pflaster, Gleisbett oder Gehweg)? Nur während des Kachelbaus
	var m := mask_at(x, z)
	if m.r < 0.7 or m.a > 0.3 or belag == null:
		return false
	var px := int(x - center.x + world_size * 0.5)
	var pz := int(z - center.y + world_size * 0.5)
	return px >= 0 and pz >= 0 and px < belag.get_width() and pz < belag.get_height() and belag.get_pixel(px, pz).r < 0.5


static func _paint_surface(img: Image, ox: float, oz: float, pts: Array, hw: float, val: int, dir: int) -> void:
	## Band mit runden Enden, je Bildzeile ein Aufruf. val < 0: Belag bleibt, wie er in der Mitte des Stücks ist;
	## dir < 0: Richtung aus dem Abschnitt
	var w := img.get_width()
	var r2 := hw * hw
	for i in pts.size() - 1:
		var sx := float(pts[i][0]) - ox
		var sz := float(pts[i][1]) - oz
		var ex := float(pts[i + 1][0]) - ox - sx
		var ez := float(pts[i + 1][1]) - oz - sz
		var L := sqrt(ex * ex + ez * ez)
		if L < 0.1:
			continue
		var g := dir
		if dir < 0:
			g = (int(round(fposmod(atan2(ez, ex), PI) / PI * 32.0)) % 32) * 4
		var k := maxi(1, int(L / 8.0)) if val < 0 else 1
		var dx := ex / float(k)
		var dz := ez / float(k)
		var qx := -ez / L * hw                          # Versatz der beiden Längsseiten
		var qz := ex / L * hw
		for j in k:
			var ax := sx + dx * float(j)
			var az := sz + dz * float(j)
			var bx := ax + dx
			var bz := az + dz
			var v := val
			if v < 0:
				var mx := int((ax + bx) * 0.5)
				var mz := int((az + bz) * 0.5)
				v = 255 if mx >= 0 and mz >= 0 and mx < w and mz < w and img.get_pixel(mx, mz).r8 > 127 else 0
			# halbe Stufe Zugabe: Image rundet beim Schreiben ab
			var col := Color((float(v) + 0.5) / 255.0, (float(g) + 0.5) / 255.0, 0.0)
			for z in range(maxi(int(minf(az, bz) - hw), 0), mini(int(maxf(az, bz) + hw), w - 1) + 1):
				var y := float(z) + 0.5
				var x0 := INF
				var x1 := -INF
				var e := r2 - (y - az) * (y - az)
				if e > 0.0:
					e = sqrt(e)
					x0 = ax - e
					x1 = ax + e
				e = r2 - (y - bz) * (y - bz)
				if e > 0.0:
					e = sqrt(e)
					x0 = minf(x0, bx - e)
					x1 = maxf(x1, bx + e)
				if absf(dz) > 0.001:
					var t := (y - az - qz) / dz
					if t >= 0.0 and t <= 1.0:
						var x := ax + qx + dx * t
						x0 = minf(x0, x)
						x1 = maxf(x1, x)
					t = (y - az + qz) / dz
					if t >= 0.0 and t <= 1.0:
						var x := ax - qx + dx * t
						x0 = minf(x0, x)
						x1 = maxf(x1, x)
				var c0 := maxi(int(ceil(x0 - 0.5)) if x0 < INF else w, 0)
				var c1 := mini(int(floor(x1 - 0.5)) if x1 > -INF else -1, w - 1)
				if c1 >= c0:
					img.fill_rect(Rect2i(c0, z, c1 - c0 + 1, 1), col)


static var _tr_t := 0
static var _tr_id := 0


static func trace(step: String) -> void:
	## Bauzeit je Teilschritt (nur mit DRESDEN_TRACE); leerer Name setzt die Uhr zurück
	if not OS.has_environment("DRESDEN_TRACE"):
		return
	if step == "":
		_tr_id = OS.get_thread_caller_id()
	elif OS.get_thread_caller_id() != _tr_id:
		return                       # nur der Kachel-Thread misst, nebenher laufende Pakete nicht
	var t := Time.get_ticks_usec()
	if step != "":
		print("  Schritt %s %.1f ms" % [step, (t - _tr_t) / 1000.0])
	_tr_t = Time.get_ticks_usec()


func mask_at(x: float, z: float) -> Color:
	## Bodenmaske (R Straße, G Gehweg, B Platz, A Gleisbett), nur während des Kachelbaus
	if mask == null and _cut_w == 0:
		return Color(0, 0, 0, 0)
	var w := mask.get_width() if mask != null else _cut_w
	var f := float(w) / world_size
	var px := Vector2i(clampi(int((x - center.x + world_size * 0.5) * f), 0, w - 1), clampi(int((z - center.y + world_size * 0.5) * f), 0, w - 1))
	if _read_log:
		var q := Rect2i(px, Vector2i.ONE)
		_read_rect = _read_rect.merge(q) if _read_rect.has_area() else q
	if mask == null:
		if _cut != null and _cut_rect.has_point(px):
			return _cut.get_pixelv(px - _cut_rect.position)
		# Geänderte Anleger greifen neben den abgelegten Ausschnitt: ganze Maske nachladen
		_s0 = Image.load_from_file(data_dir + "splat0.png")
		mask = _s0
		trace("maske_nachladen")
	return mask.get_pixelv(px)


func raise_decks(city: Dictionary) -> void:
	## Unter kurzen Brücken läuft die Straße durch: Gelände und Kollision auf Straßenhöhe heben, vor den Prüfsummen des
	## Zwischenspeichers. Der enthält damit nur, was Mauern, Wege und Bordsteine ab diesem Stand ändern. Von Roads.build vor allem
	## anderen aufgerufen, weil auch Deck und Geländer der Kartendaten mitrücken.
	if _raised:
		return
	_raised = true
	if _job >= 0:
		Parallel.wait(_job)
		_job = -1
	if not _col.is_empty():
		_col = Landmarks.ebnen_kollision(_col, heights, grid_w, center)      # Kollision wie der sichtbare Boden
	short_decks = ShortDecks.raise(self, heights, _col, city)
	trace("kurze_brücken")


func set_roads(city: Dictionary) -> void:
	## Von Roads.build (Kachel-Thread) vor allem anderen aufzurufen: Bordsteinlinien bilden, Gelände anpassen,
	## Höhenkarte und Maske hochladen, Kollision bauen.
	if _done:
		return
	_done = true
	trace("")
	raise_decks(city)
	trace("warten_auf_dateien")
	_gang = ShortDecks.street(city, short_decks)
	var bild := Parallel.start(1, func set_roads_1(_k: int) -> void: belag = _surface_image(_gang))
	if not _key.is_empty():
		# Erst hier vergleichen: Zwischen Terrain.build und den Straßen ändern Altstadt und andere noch Höhen und Kartendaten.
		# Welche Decks kurz sind, hängt auch an den ersetzten Brücken (elb_bridges_city.gd)
		var ids: Array = [null, null, null]
		Parallel.run(3, func set_roads_2(k: int) -> void: ids[k] = StreetCache.city_id(_gang) + str(short_decks.map(func(d) -> String: return String(d.bm["id"]))).md5_buffer() if k == 2 else StreetCache.md5(heights if k == 0 else _col))
		_ids = ids
		trace("stand_prüfen")
	if not _cached.is_empty() and (_cached["ids"] != _ids or (_cached.has("vor") and not _replay_landings(city))):
		_cached = {}
	from_cache = not _cached.is_empty()
	if from_cache:
		curbs = StreetCache.unpack_curbs(_cached["bord"])
		stairs = _cached["treppen"]
		_lift = _cached["lift"]
		StreetCache.apply(heights, _cached["h"])
		StreetCache.apply(_col, _cached["col"])
		var px: PackedByteArray = _cached["maske"]
		var pw := int(round(sqrt(px.size() / 4.0)))
		_s0 = Image.create_from_data(pw, pw, false, Image.FORMAT_RGBA8, px)
		trace("aus_dem_speicher")
	else:
		if _s0 == null:
			_s0 = Image.load_from_file(data_dir + "splat0.png")
		_make_street(city)
	_cached = {}
	if not short_decks.is_empty():
		# Öffnungen wieder auf das Bachbett senken, vor Höhenkarte und Kollision. In eigenen Kopien: Der Auftrag, der den
		# Straßenraum ablegt, liest die bisherigen noch
		heights = heights.duplicate()
		_col = _col.duplicate()
		ShortDecks.lower(self, heights, _col, short_decks)
		ShortDecks.pits(self, short_decks)
		trace("kurze_brücken_öffnen")
	Altstadt.nachkappen(self)       # nach allem, was heights hier noch ändert, und vor der Höhenkarte
	var himg := Image.create_from_data(grid_w, grid_w, false, Image.FORMAT_RF, heights.to_byte_array())
	material.set_shader_parameter("heightmap", Ladetakt.bild(himg))
	trace("höhenkarte")
	_s0.generate_mipmaps()
	material.set_shader_parameter("splat0", Ladetakt.bild(_s0))
	trace("maske")
	Parallel.wait(bild)
	mask = _s0
	_s0 = null
	StreamBank.paint(self, city, belag)     # Rasen auf Berme und Böschung der Weißeritz, Kiesbänke. Erst hier: misst an fertigen Höhen und Maske
	belag.generate_mipmaps()
	_gang = {}
	material.set_shader_parameter("surf_tex", Ladetakt.bild(belag))
	if _fern != null:
		material.set_shader_parameter("fern_tex", Ladetakt.bild(_fern))
		material.set_shader_parameter("has_fern", true)
		_fern = null
	trace("belagsbild")
	_build_collision(_col)
	_col = PackedFloat32Array()
	trace("kollision")
	_drop_tilted(city)
	trace("schiefe_wagen")
	if street_only:
		World.quitting = true


const CAR_TILT := 12.0           # Grad
const CAR_DEEP := 0.2            # Meter


func _drop_tilted(city: Dictionary) -> void:
	## Geparkte Wagen weglassen, die in einer Mulde, an einer Böschung oder über einer Mauerkante stünden. Die Kartendaten setzen sie nach
	## dem Grundriss, das Gelände an Einschnitten und kurzen Brücken kennen sie nicht. Gestellt wie in parked_cars.gd _fit_ground:
	## Neigung aus den vier Rädern, dazu ragt an Bug und Heck kein Boden mehr als CAR_DEEP in den Wagen
	var steep := tan(deg_to_rad(CAR_TILT))
	var keep: Array = []
	for q: Array in city.get("parked", []):
		var p := Vector2(q[0], q[1])
		var f := Vector2(-sin(float(q[2])), -cos(float(q[2])))
		var s := Vector2(-f.y, f.x) * 0.76
		var a := p + f * 1.4
		var b := p - f * 1.4
		var fl := height_at(a.x - s.x, a.y - s.y)
		var fr := height_at(a.x + s.x, a.y + s.y)
		var bl := height_at(b.x - s.x, b.y - s.y)
		var br := height_at(b.x + s.x, b.y + s.y)
		var mid := (fl + fr + bl + br) * 0.25
		var along := (fl + fr - bl - br) / 5.6
		if Vector2(along, (fr + br - fl - bl) / 3.04).length() > steep:
			continue
		var nose := p + f * 2.1
		var tail := p - f * 2.1
		if ground_at(nose.x, nose.y) - mid - along * 2.1 > CAR_DEEP or ground_at(tail.x, tail.y) - mid + along * 2.1 > CAR_DEEP:
			continue
		keep.append(q)
	if city.has("parked"):
		if OS.has_environment("DRESDEN_TRACE"):
			print("Schiefe Wagen: %d von %d entfallen" % [city["parked"].size() - keep.size(), city["parked"].size()])
		city["parked"] = keep


const LANDINGS := "res://scripts/landings.gd"


func _landing_inputs() -> Array:
	## Was die Anleger bestimmt: Konstanten von landings.gd und die Liegeplätze. Gehört in den Schlüssel des Zwischenspeichers.
	## Eine Kachel ohne Anleger führt den Schritt sonst nicht aus und bemerkte nie, dass welche dazugekommen sind. Die Konstanten
	## stehen auch im exportierten Spiel zur Verfügung, der Quelltext nicht.
	if not ResourceLoader.exists(LANDINGS):
		return []
	var c: Dictionary = (load(LANDINGS) as Script).get_script_constant_map()
	var res := []
	for k in c:
		if typeof(c[k]) != TYPE_OBJECT:
			res.append([String(k), c[k]])
			if c[k] is String and String(c[k]).ends_with(".json"):
				res.append(FileAccess.get_md5(c[k]))
	res.sort_custom(func(a, b) -> bool: return var_to_str(a) < var_to_str(b))
	return res


func _landings(city: Dictionary) -> bool:
	## Anleger und Kaikante am Terrassenufer. Der Schritt ändert Höhen und Kollision, legt aber auch Netze und Körper an und
	## nimmt die Ufermauern aus den Kartendaten: Er läuft deshalb bei jedem Besuch, immer nach den Mauern und vor den
	## Bordlinien. Rückgabe: Die Kachel ist betroffen. Ohne landings.gd entfällt er.
	if not ResourceLoader.exists(LANDINGS):
		return false
	var n := get_child_count()
	var walls = city.get("barriers")
	_read_rect = Rect2i()
	_read_log = true
	load(LANDINGS).build_tile(self, city, _col)
	_read_log = false
	return get_child_count() != n or not is_same(walls, city.get("barriers"))


func _replay_landings(city: Dictionary) -> bool:
	## Stand vor den Anlegern herstellen und den Schritt ausführen. Rückgabe: Höhen und Kollision sind danach dieselben wie beim
	## Ablegen. Sonst hat sich an den Anlegern etwas geändert, und _make_street rechnet ab hier neu.
	var v: Array = _cached["vor"]
	var m: Array = v[4]                          # Ausschnitt der Bodenmaske: Lage, Breite des Ganzen, Bildformat, Pixel
	_cut_rect = m[0]
	_cut_w = m[1]
	if _cut_rect.has_area():
		_cut = Image.create_from_data(_cut_rect.size.x, _cut_rect.size.y, false, m[2], m[3])
	StreetCache.apply(heights, v[0])
	StreetCache.apply(_col, v[1])
	stairs = _cached["treppen"]
	_landings(city)
	_cut = null
	_cut_w = 0
	_before = [v[0], v[1]]
	trace("anleger")
	var ids: Array = [null, null]
	Parallel.run(2, func replay_landings_1(k: int) -> void: ids[k] = StreetCache.md5(heights if k == 0 else _col))
	trace("anleger_prüfen")
	return ids[0] == v[2] and ids[1] == v[3]


func _snapshot() -> Array:
	## Abbilder von Höhen und Kollision. Sie teilen sich den Speicher bis zum ersten Schreibzugriff. Der muss hier fallen und
	## nicht später in mehreren Paketen zugleich, sonst legt jedes seine eigene Kopie an
	var res := [heights.duplicate(), _col.duplicate()]
	heights[0] = heights[0]
	if not _col.is_empty():
		_col[0] = _col[0]
	return res


func _paint_lanes(rings: Array) -> void:
	## Fahrbahn bis an den Bordstein eines Modells führen: city["_fahrbahn"], Ringe in Weltmetern. Liegt der Bord der Kartendaten
	## weiter draußen, bliebe dazwischen ein Streifen Gehweg auf Fahrbahnhöhe. CurbLines.shift führt den Bordstein nach, auf der
	## Länge des Modells nimmt ihn city["_ohne_bord"] weg
	var f := _s0.get_width() / world_size
	var o := center - Vector2.ONE * world_size * 0.5
	for ring: PackedVector2Array in rings:
		var box := Rect2(ring[0], Vector2.ZERO)
		for q in ring:
			box = box.expand(q)
		var a := Vector2i(((box.position - o) * f).floor()).max(Vector2i.ZERO)
		var b := Vector2i(((box.end - o) * f).ceil()).min(_s0.get_size())
		for z in range(a.y, b.y):
			for x in range(a.x, b.x):
				if Geometry2D.is_point_in_polygon(o + (Vector2(x, z) + Vector2(0.5, 0.5)) / f, ring):
					_s0.set_pixel(x, z, Color(1.0, 0.0, 0.0, _s0.get_pixel(x, z).a))
	if not rings.is_empty() and _s0.has_mipmaps():
		_s0.generate_mipmaps()


func _make_street(city: Dictionary) -> void:
	## Straßenraum rechnen und für den nächsten Besuch ablegen
	var start := _snapshot()
	var vor: Array = []                          # Stand vor den Anlegern, wenn sie die Kachel betreffen
	mask = _s0
	if _s0 != null:
		RoadFix.paint(self, city.get("_fix", []), _s0)
		ShortDecks.paint(self, short_decks, _s0)
	if _before.is_empty():
		_level_steps(city, _col)
		ShortDecks.keep(heights, _col, short_decks)     # Treppen zum Bach hinab schneiden sonst in die Fahrbahn auf dem Deck
		trace("treppen")
		_level_walls(city, _col)
		Brook.again(self, _col, city)    # bruecken: Bachbett neben Stützmauern wieder öffnen, _fill_wall_pits schüttet es zu
		ShortDecks.keep(heights, _col, short_decks)     # ebenso Stützmauern direkt am Deck
		trace("mauern")
		vor = _snapshot()
		if not _landings(city) and heights == vor[0] and _col == vor[1]:
			vor = []
		trace("anleger")
	var nach := _snapshot() if not vor.is_empty() else start     # hiervon zählen die abgelegten Änderungen
	var cut := [_read_rect, _s0.get_width(), _s0.get_format(), _s0.get_region(_read_rect).get_data() if _read_rect.has_area() else PackedByteArray()] if _s0 != null else []
	var bord := not city.is_empty() and _s0 != null and not OS.has_environment("DRESDEN_NOCURBS")
	if bord:
		_level_lanes(_gang, _col)
		var eck := center - Vector2.ONE * world_size * 0.5
		for cap: Array in CAPS_NACH_FAHRBAHN:
			var b: Rect2 = cap[0]
			if Rect2(eck, Vector2.ONE * world_size).encloses(b):
				for z in range(int(b.position.y - eck.y), int(b.end.y - eck.y)):
					for x in range(int(b.position.x - eck.x), int(b.end.x - eck.x)):
						_cap_at(heights, grid_w, x, z, cap[1])
						_cap_at(_col, grid_w + 1, x, z, cap[1])
		trace("fahrbahnen")
		_load_paths()
		RoadFix.free_paths(self, city.get("_fix", []), _wege)
		ShortDecks.free_paths(self, short_decks, _wege)
		_level_paths(_col)
		trace("wegkanten")
		curbs = CurbLines.make(self, _s0, _gang)
		_paint_lanes(city.get("_fahrbahn", []))      # erst jetzt: Die Tiefe der Gehwege misst make an der Maske der Karte
		CurbLines.shift(curbs, city.get("_fahrbahn", []))
		curbs = CurbLines.cut(curbs, city.get("_ohne_bord", []))
		trace("bordlinien")
		_trim_walks(city)
		ElbBridges.Ends.borde(self)              # Bordlinien an die Borde der Elbbrücken anschließen (elb_bridge_ends.gd)
		trace("streifen_kappen")
		_level_curbs(_col, city, start)
		trace("gelände_an_borden")
	# Maske in 1 m je Pixel (Mip-Stufe 1 aufwärts): der Shader rekonstruiert die Kanten bikubisch, die scharfe
	# Bordsteinkante liefert die Geometrie. Spart 64 MB Grafikspeicher je Kachel.
	if _s0.get_width() >= 4000:
		_s0.shrink_x2()
	if not bord:
		_load_paths()
		RoadFix.free_paths(self, city.get("_fix", []), _wege)
		ShortDecks.free_paths(self, short_decks, _wege)
	_path_edges()
	_track_edges()
	trace("maske_verkleinern")
	if _key.is_empty() or not bord:
		return
	# Vergleichen, packen und schreiben dauert so lange wie das Rechnen, es läuft deshalb neben dem weiteren Bau her. Hohe
	# Priorität, weil _notification auf dem Hauptthread darauf wartet (siehe parallel.gd)
	var data := {"bord": StreetCache.pack_curbs(curbs), "treppen": stairs, "lift": _lift, "maske": _s0.get_data(), "ids": _ids}
	var h1 := heights
	var c1 := _col
	var id := _key
	var alt := _before
	var path := StreetCache.user_file(data_dir.trim_suffix("/").get_file()) if bake_to == "" else bake_to
	store_job = WorkerThreadPool.add_task(func() -> void:
		data["h"] = StreetCache.diff(nach[0], h1)
		data["col"] = StreetCache.diff(nach[1], c1)
		if not alt.is_empty():
			data["vor"] = [alt[0], alt[1], StreetCache.md5(nach[0]), StreetCache.md5(nach[1]), cut]
		elif not vor.is_empty():
			data["vor"] = [StreetCache.diff(start[0], vor[0]), StreetCache.diff(start[1], vor[1]), StreetCache.md5(nach[0]), StreetCache.md5(nach[1]), cut]
		stored = StreetCache.write(path, id, data), true, "Straßenraum ablegen")
	trace("ablage_beginnen")


func _load_street(k: int) -> void:
	## Neben Terrain.build: Bodenmaske entpacken, Zwischenspeicher lesen, Kollisionsraster lesen. Nichts davon darf die Höhen
	## lesen, die Altstadt ändert sie währenddessen
	var tile := data_dir.trim_suffix("/").get_file()
	var files := [data_dir + StreetCache.NAME, StreetCache.user_file(tile)]
	var da := bake_to == "" and not OS.has_environment("DRESDEN_NOCACHE") and files.any(FileAccess.file_exists)
	if k == 0:
		# Die Maske der Kartendaten zu entpacken dauert 100 ms. Liegt der fertige Straßenraum bereit, braucht sie niemand
		if not da:
			_s0 = Image.load_from_file(data_dir + "splat0.png")
	elif k == 1:
		if FileAccess.file_exists(data_dir + "terrain_col.f32"):
			_col = FileAccess.get_file_as_bytes(data_dir + "terrain_col.f32").to_float32_array()
	elif not OS.has_environment("DRESDEN_NOCACHE"):
		_key = StreetCache.key(data_dir, tile, [grid_w, center, HEIGHT_CAPS, BUMPS, HOLES, HEIGHT_CAP_POLY, CAPS_NACH_FAHRBAHN, _inputs, ElbBridges.Ends.kennung()])
		if not da:
			return
		for fn: String in files:
			_cached = StreetCache.read(fn, _key)
			if not _cached.is_empty():
				return
		_s0 = Image.load_from_file(data_dir + "splat0.png")


static func bake_street(src: String, out: String, images: Dictionary) -> int:
	## Vorbacken für das Datenpaket (scripts/dev/bake_textures.gd): Straßenraum der Kachel src nach out/strasse.bin. Die Kachel
	## wird wie im Spiel gebaut und nach den Straßen abgebrochen: Was Wahrzeichen, Brücken und Altstadt vorher an Gelände und
	## Kartendaten ändern, gehört zum Ergebnis. Rückgabe: Dateigröße in Bytes
	var dir := src.trim_suffix("/")
	if dir.get_base_dir().get_file() != "tiles":
		return 0
	# elbe.json liegt beim Projekt und nicht neben den Kacheln: laden, bevor der Datenordner umgestellt wird
	TreeModels.prewarm()
	Water.center_line()
	DataPaths._root = dir.get_base_dir().get_base_dir() + "/"
	bake_to = out.path_join(StreetCache.NAME)
	bake_images = images
	if not _arrays_cache.has("a"):
		_arrays_cache["a"] = {"albedo": null, "normal": null, "rh": null, "tiles": PackedFloat32Array()}
	var tile := build_street_only(dir.get_file())
	var n := tile.terrain.stored if tile.terrain != null else 0
	# Zurücklesen: Auf voller Platte kann die Datei trotz erfolgreichem Schreiben abgeschnitten sein
	if n > 0 and StreetCache.read(bake_to, tile.terrain._key).is_empty():
		n = 0
	free_tile(tile)
	bake_to = ""
	bake_images = {}
	return n


static func build_street_only(key: String) -> Tile:
	TreeModels.prewarm()                 # wie Dressing.prewarm im Spiel, die Altstadt setzt schon Bäume
	var tile := Tile.new()
	street_only = true
	tile.build(key, TexLib.noise_texture(64, 0.02, 3))
	street_only = false
	World.quitting = false
	var t := tile.terrain
	if t != null and t.store_job >= 0:
		WorkerThreadPool.wait_for_task_completion(t.store_job)
		t.store_job = -1
	return tile


static func free_tile(tile: Tile) -> void:
	for m in tile._mods:
		if m is Array:
			for c: Node in m[1]:
				c.free()
			m = m[0]
		(m as Node).free()
	tile._mods.clear()
	tile.free()


func _notification(what: int) -> void:
	# Kachel verworfen, bevor alles fertig war (Spielende): Die Aufträge arbeiten noch mit diesem Objekt
	if what == NOTIFICATION_PREDELETE:
		if _job >= 0:
			Parallel.wait(_job)
		if store_job >= 0:
			WorkerThreadPool.wait_for_task_completion(store_job)


func _enter_tree() -> void:
	set_roads({})                # nur falls Roads.build ausgelassen wurde


static func apron_y(top: float, y_end: float, f: float) -> float:
	## Höhe des Gehwegstreifens: vom Bordstein (f = 0) auf die Geländehöhe am Ende (f = 1)
	return lerpf(top, y_end, smoothstep(0.15, 1.0, f))


# Fehlhöhen im Geländemodell: dort steckt eine Gebäude- oder Baumkronenhöhe im Boden. [Bereich x/z, größte Höhe]
const HEIGHT_CAPS := [
	[Rect2(628.0, -357.0, 74.0, 40.0), 5.85],      # Brühlsche Terrasse, Kopf an der Freitreppe (Raster: 10,2 statt 5,8 m)
]
# Buckel auf ebenen Plätzen (Sockel und Brunnen aus dem Laserscan): [x, z, Radius], abgesenkt auf die Höhe ringsum
const BUMPS := [[547.0, -354.0, 10.0], [621.5, -1029.5, 5.0], [884.0, -1185.5, 5.0], [790.0, -841.0, 7.0],
	[543.0, 1232.5, 8.0], [1218.0, -1782.5, 4.0]]
# Löcher im Boden (Kellerschächte und Baugruben im Laserscan): [x, z, Radius], aufgefüllt auf die Höhe ringsum
const HOLES := [[685.0, -357.8, 4.0], [5150.5, 46.3, 5.0]]
# Spitzen, die _level_lanes neben einer tiefen Kante selbst erzeugt (Randkorrektur der Fahrbahn über die Kante hinaus): [Bereich, größte Höhe]
const CAPS_NACH_FAHRBAHN := [
	[Rect2(5478.0, -173.0, 3.0, 3.0), 4.60],       # Schillerplatz, Nordseite der Auffahrt zum Blauen Wunder, unter der Gehwegplatte
]
# Außerhalb der Treppenwangen liegt der Platz auf Straßenhöhe (das Raster zieht dort die Treppe in die Breite)
const HEIGHT_CAP_POLY := [
	# Gartentreppe des Japanischen Palais, Freitreppe und Vorfahrt am Festspielhaus Hellerau
	[[510.2, -1029.9], [513.2, -1023.9], [509.4, -1021.9], [506.3, -1028.0], -0.40],
	[[1705.5, -7007.4], [1733.6, -7003.1], [1731.2, -6986.9], [1703.1, -6991.1], 99.50],
	[[1717.8, -7057.0], [1736.4, -7054.2], [1735.9, -7050.3], [1717.3, -7053.1], 100.17],
	# Rebekka-Brunnen: Der Sockel steht als 60 cm hoher Buckel im Laserscan, das Modell bringt eigene Stufen mit
	[[884.1, -1189.6], [886.0, -1189.1], [887.3, -1187.8], [887.8, -1185.9], [887.3, -1184.1], [886.0, -1182.7], [884.1, -1182.2], [882.2, -1182.7], [880.9, -1184.1], [880.4, -1185.9], [880.9, -1187.8], [882.2, -1189.1], 1.33],
	# Rundbrunnen am Palaisplatz: Das Becken steht im Laserscan als 50 cm hoher Buckel. Höhe des Pflasters am Plattenkranz
	[[623.0, -1097.4], [627.1, -1096.8], [630.8, -1094.9], [633.7, -1092.0], [635.6, -1088.3], [636.2, -1084.2], [635.6, -1080.1], [633.7, -1076.4], [630.8, -1073.5], [627.1, -1071.6], [623.0, -1071.0], [618.9, -1071.6], [615.2, -1073.5], [612.3, -1076.4], [610.4, -1080.1], [609.8, -1084.2], [610.4, -1088.3], [612.3, -1092.0], [615.2, -1094.9], [618.9, -1096.8], 0.14],
	[[612.0, -350.4], [632.4, -347.7], [634.4, -355.7], [627.0, -362.0], [608.0, -359.0], -0.45],
	[[612.6, -337.0], [628.9, -332.8], [628.7, -325.2], [612.0, -324.0], -0.25],
	# Albertplatz: Im Laserscan stehen die beiden Brunnenbecken als 60 cm hohe Buckel. Platzhöhe rund um den Beckenrand
	[[1131.2, -1377.9], [1129.4, -1371.2], [1124.5, -1366.3], [1117.8, -1364.5], [1111.0, -1366.3], [1106.1, -1371.2], [1104.3, -1377.9], [1106.1, -1384.6], [1111.0, -1389.5], [1117.8, -1391.3], [1124.5, -1389.5], [1129.4, -1384.6], 0.62],
	[[1175.9, -1347.5], [1174.1, -1340.8], [1169.2, -1335.9], [1162.5, -1334.1], [1155.8, -1335.9], [1150.9, -1340.8], [1149.1, -1347.5], [1150.9, -1354.2], [1155.8, -1359.1], [1162.5, -1360.9], [1169.2, -1359.1], [1174.1, -1354.2], 0.64],
]


func _level_steps(city: Dictionary, col: PackedFloat32Array) -> void:
	## Unter Freitreppen eine gleichmäßige Rampe statt des buckligen Höhenrasters (Hügel am Schlossplatz)
	var ox := center.x - world_size * 0.5
	var oz := center.y - world_size * 0.5
	for cap: Array in HEIGHT_CAPS:
		var rc: Rect2 = cap[0]
		if rc.intersects(Rect2(ox, oz, world_size, world_size)):
			for z in range(int(rc.position.y), int(rc.end.y)):
				for x in range(int(rc.position.x), int(rc.end.x)):
					_cap_at(heights, grid_w, x - int(ox), z - int(oz), float(cap[1]))
					_cap_at(col, grid_w + 1, x - int(ox), z - int(oz), float(cap[1]))
	_fix_ground(col)
	for bp: Array in BUMPS + HOLES:
		var c := Vector2(bp[0], bp[1])
		var rad := float(bp[2])
		if not Rect2(ox, oz, world_size, world_size).has_point(c):
			continue
		var ring := PackedFloat32Array()
		for i in 16:
			var q := c + Vector2.from_angle(TAU * float(i) / 16.0) * (rad + 1.5)
			ring.append(ground_at(q.x, q.y))
		ring.sort()
		for z in range(int(c.y - rad), int(c.y + rad) + 1):
			for x in range(int(c.x - rad), int(c.x + rad) + 1):
				if Vector2(x, z).distance_to(c) < rad:
					_cap_at(heights, grid_w, x - int(ox), z - int(oz), ring[9] + 0.03)
					_cap_at(col, grid_w + 1, x - int(ox), z - int(oz), ring[9] + 0.03)
					if HOLES.has(bp):
						_fill_at(heights, grid_w, x - int(ox), z - int(oz), ring[7] - 0.03)
						_fill_at(col, grid_w + 1, x - int(ox), z - int(oz), ring[7] - 0.03)
	for cap: Array in HEIGHT_CAP_POLY + (city.get("height_caps", []) as Array):
		var poly := PackedVector2Array()
		var bb := Rect2(Vector2(cap[0][0], cap[0][1]), Vector2.ZERO)
		for i in cap.size() - 1:
			poly.append(Vector2(cap[i][0], cap[i][1]))
			bb = bb.expand(poly[i])
		if bb.intersects(Rect2(ox, oz, world_size, world_size)):
			for z in range(int(bb.position.y) - 1, int(bb.end.y) + 1):
				for x in range(int(bb.position.x) - 1, int(bb.end.x) + 1):
					if Geometry2D.is_point_in_polygon(Vector2(x + 0.5, z + 0.5), poly):
						_cap_at(heights, grid_w, x - int(ox), z - int(oz), float(cap[cap.size() - 1]))
					if Geometry2D.is_point_in_polygon(Vector2(x, z), poly):
						_cap_at(col, grid_w + 1, x - int(ox), z - int(oz), float(cap[cap.size() - 1]))
	RailDam.fill(self, col)         # bruecken: Bahndamm an der Weißeritz, Graben der Kartendaten schließen
	ElbBridges.Ends.level(self, col)          # Boden an den Deckenden der Elbbrücken (elb_bridge_ends.gd)
	Carola.level(self, col)         # carola: Rampe und Vorhof der Königin-Carola-Brücke
	for st in city.get("steps", []):
		if float(st.get("width", 0.0)) < 8.0:
			continue
		var pts: Array = st["pts"]
		var a := Vector2(pts[0][0], pts[0][1])
		var b := Vector2(pts[pts.size() - 1][0], pts[pts.size() - 1][1])
		var L := a.distance_to(b)
		if L < 2.0 or pts.size() > 2:
			continue
		var t := (b - a) / L
		var y0 := ground_at(a.x - t.x * 1.5, a.y - t.y * 1.5)
		var y1 := ground_at(b.x + t.x * 2.0, b.y + t.y * 2.0)
		if absf(y1 - y0) < 0.35:
			continue
		var hw := float(st["width"]) * 0.5
		var c := (a + b) * 0.5
		# Treppenwangen begrenzen die Breite (die Breite aus OSM ist oft zu groß)
		var side := Vector2(-t.y, t.x)
		for br in city.get("barriers", []):
			if not (String(br.get("kind", "")) in ["retaining_wall", "city_wall", "wall"]):
				continue
			var bp: Array = br["pts"]
			for i in bp.size() - 1:
				var hit = Geometry2D.segment_intersects_segment(c - side * hw, c + side * hw, Vector2(bp[i][0], bp[i][1]), Vector2(bp[i + 1][0], bp[i + 1][1]))
				if hit != null:
					hw = minf(hw, maxf((hit as Vector2).distance_to(c), 3.0))
		stairs.append({"a": a, "t": t, "l": L, "y0": y0, "y1": y1, "hw": hw})
		var rad := int(ceil(L * 0.5 + hw)) + 1
		for z in range(int(c.y) - rad, int(c.y) + rad + 1):
			for x in range(int(c.x) - rad, int(c.x) + rad + 1):
				for k in 2:
					var w := grid_w + k
					var o := 0.5 if k == 0 else 0.0       # Höhenkarte: Rasterpunkte in Zellmitte, Kollision: auf den Ecken
					var rel := Vector2(float(x) + o, float(z) + o) - a
					var f := rel.dot(t)
					var ix := x - int(ox)
					var iz := z - int(oz)
					if f < -0.5 or f > L + 1.0 or absf(rel.cross(t)) > hw or ix < 0 or iz < 0 or ix >= w or iz >= w:
						continue
					var y := lerpf(y0, y1, clampf(f / L, 0.0, 1.0))
					if k == 0:
						heights[iz * w + ix] = y - 0.09
					elif col.size() == w * w:
						col[iz * w + ix] = y


static var _korrektur = null            # assets/strasse/boden.json, einmal gelesen


func _fix_ground(col: PackedFloat32Array) -> void:
	## Fehler des Höhenrasters auf befestigten Flächen (tools/bodenkorrektur.py): Fahrbahnen über Bachdurchlässen laufen
	## durch, statt ins Bachbett zu tauchen, und Buckel aus dem Laserscan auf ebenen Plätzen werden gekappt
	if _korrektur == null:
		var js = JSON.parse_string(FileAccess.get_file_as_string("res://assets/strasse/boden.json")) if FileAccess.file_exists("res://assets/strasse/boden.json") else null
		_korrektur = js if js is Dictionary else {}
	var e: Dictionary = (_korrektur as Dictionary).get(data_dir.trim_suffix("/").get_file(), {})
	var ox := center.x - world_size * 0.5
	var oz := center.y - world_size * 0.5
	for k in 2:
		var h := heights if k == 0 else col
		var w := grid_w + k
		var off := 0.5 if k == 0 else 0.0          # Höhenkarte: Rasterpunkte in Zellmitte, Kollision: auf den Ecken
		if h.size() != w * w:
			continue
		for q: Array in e.get("kreis", []):
			var rad := float(q[2])
			for z in range(maxi(int(q[1] - oz - rad), 0), mini(int(q[1] - oz + rad) + 2, w)):
				for x in range(maxi(int(q[0] - ox - rad), 0), mini(int(q[0] - ox + rad) + 2, w)):
					var dx := float(x) + off + ox - float(q[0])
					var dz := float(z) + off + oz - float(q[1])
					if dx * dx + dz * dz < rad * rad:
						h[z * w + x] = minf(h[z * w + x], float(q[3]) + float(q[4]) * dx + float(q[5]) * dz)
		for q: Array in e.get("band", []):
			var a := Vector2(q[0], q[1])
			var b := Vector2(q[3], q[4])
			var t := (b - a).normalized()
			var L := a.distance_to(b)
			var hw := float(q[6])
			var box := Rect2(a, Vector2.ZERO).expand(b).grow(hw + 1.0)
			for z in range(maxi(int(box.position.y - oz), 0), mini(int(box.end.y - oz) + 1, w)):
				for x in range(maxi(int(box.position.x - ox), 0), mini(int(box.end.x - ox) + 1, w)):
					var rel := Vector2(float(x) + off + ox, float(z) + off + oz) - a
					var f := rel.dot(t)
					if f > -0.3 and f < L + 0.3 and absf(rel.cross(t)) < hw:
						h[z * w + x] = lerpf(float(q[2]), float(q[5]), clampf(f / L, 0.0, 1.0))
		if k == 0:
			heights = h


static func _fill_at(h: PackedFloat32Array, w: int, x: int, z: int, floor_y: float) -> void:
	if x >= 0 and z >= 0 and x < w and z < w and h.size() == w * w and h[z * w + x] < floor_y:
		h[z * w + x] = floor_y


func _level_walls(city: Dictionary, col: PackedFloat32Array) -> void:
	## Das 1-m-Raster verschleift die Höhe an Stützmauern: Vor dem Mauerfuß lag deshalb ein Pflasterwall auf Gehweg und
	## Straße. Auf befestigten Flächen wird der Streifen vor der Mauer auf die Höhe in 2,6 m Abstand gekappt
	## (walls.gd wird danach gebaut und zieht die Mauer bis zum neuen Boden hinunter).
	var ox := center.x - world_size * 0.5
	var oz := center.y - world_size * 0.5
	Parallel.run(2, func level_walls_1(k: int) -> void: _fill_wall_pits(city, heights if k == 0 else col, grid_w + k, 0.5 if k == 0 else 0.0))
	for br in city.get("barriers", []):
		if not (String(br.get("kind", "")) in ["retaining_wall", "city_wall"]) or bool(br.get("bridge", false)):
			continue
		var pts: Array = br["pts"]
		for i in pts.size() - 1:
			var a := Vector2(pts[i][0], pts[i][1])
			var b := Vector2(pts[i + 1][0], pts[i + 1][1])
			var L := a.distance_to(b)
			if L < 0.5:
				continue
			var t := (b - a) / L
			var n := Vector2(-t.y, t.x)
			var k := maxi(1, int(ceil(L / 0.7)))
			for j in k + 1:
				var p := a + t * (L * float(j) / float(k))
				var hl := ground_at(p.x + n.x * 2.6, p.y + n.y * 2.6)
				var hr := ground_at(p.x - n.x * 2.6, p.y - n.y * 2.6)
				if absf(hl - hr) < 0.5:
					continue
				var s := n if hl < hr else -n
				var m := mask_at(p.x + s.x * 2.0, p.y + s.y * 2.0)
				if m.r + m.g + m.b < 0.5:
					continue                      # Böschung oder Beet: bleibt, wie sie ist
				var top := minf(hl, hr) + 0.04
				var o := -0.6
				while o < 2.6:
					var q := p + s * o
					o += 0.6
					var cx := floori(q.x)
					var cz := floori(q.y)
					if (Vector2(cx + 0.5, cz + 0.5) - p).dot(s) > -0.45:
						_cap_at(heights, grid_w, cx - int(ox), cz - int(oz), top)
					if (Vector2(cx, cz) - p).dot(s) > -0.1:
						_cap_at(col, grid_w + 1, cx - int(ox), cz - int(oz), top)


func _fill_wall_pits(city: Dictionary, h: PackedFloat32Array, w: int, off: float) -> void:
	## Am Mauerfuß steht im Raster stellenweise ein 2 bis 5 m breiter, metertiefer Graben (Höhe der unteren Straße).
	## Darin standen Autos hochkant. Zellen nahe einer Mauer, die quer zu ihr beidseits (4 m) deutlich höhere Nachbarn
	## haben, werden auf den niedrigeren Nachbarn angehoben. Tiefe Fahrbahnen bleiben (Rampen zwischen Mauern), auch schmale
	## Zufahrten zu Tiefgaragen.
	if h.size() != w * w:
		return
	var ox := center.x - world_size * 0.5 - off
	var oz := center.y - world_size * 0.5 - off
	var seen := PackedByteArray()
	seen.resize(w * w)
	var fi := PackedInt32Array()                # gefüllt wird erst am Ende: sonst wirkte eine Zelle auf ihre Nachbarn
	var fv := PackedFloat32Array()
	for br in city.get("barriers", []):
		if not (String(br.get("kind", "")) in ["retaining_wall", "city_wall"]) or bool(br.get("bridge", false)):
			continue
		var pts: Array = br["pts"]
		for i in pts.size() - 1:
			var a := Vector2(pts[i][0], pts[i][1])
			var b := Vector2(pts[i + 1][0], pts[i + 1][1])
			var n := (b - a).normalized().orthogonal()
			var d := int(round(n.y * 4.0)) * w + int(round(n.x * 4.0))
			var d2 := int(round(n.y * 2.0)) * w + int(round(n.x * 2.0))
			for j in int(a.distance_to(b) / 0.8) + 1:
				var p := a.move_toward(b, 0.8 * float(j))
				for m in range(-8, 9):
					var x := int(round(p.x + n.x * 0.75 * m - ox)) if off == 0.0 else floori(p.x + n.x * 0.75 * m - ox - 0.5)
					var z := int(round(p.y + n.y * 0.75 * m - oz)) if off == 0.0 else floori(p.y + n.y * 0.75 * m - oz - 0.5)
					var idx := z * w + x
					if x < 4 or z < 4 or x >= w - 4 or z >= w - 4 or seen[idx] > 0:
						continue
					seen[idx] = 1
					var h0 := h[idx]
					var dep := minf(h[idx + d], h[idx - d])
					# schmaler als 4 m ist keine Fahrbahn, auch wenn die Maske dort Straße zeigt
					var slim := minf(h[idx + d2], h[idx - d2])
					if slim - h0 > 0.6:
						fi.append(idx)
						fv.append(slim)
					elif dep - h0 > 0.6 and (dep - h0 < 2.8 or mask_at(float(x) + ox + off, float(z) + oz + off).r < 0.6):
						fi.append(idx)
						fv.append(dep)
	var frei := _on_ramp(city, h, w, off, fi)
	for i in fi.size():
		if frei[i] == 0:
			h[fi[i]] = fv[i]


func _on_ramp(city: Dictionary, h: PackedFloat32Array, w: int, off: float, cells: PackedInt32Array) -> PackedByteArray:
	## 1 = Punkt liegt auf einer Fahrbahn und etwa auf Höhe ihrer Achse. Dann ist die Straße selbst so tief und kein Graben
	var res := PackedByteArray()
	res.resize(cells.size())
	var ox := center.x - world_size * 0.5 + off
	var oz := center.y - world_size * 0.5 + off
	var grob := {}                               # Feld von 16 m -> Nummern der Punkte darin
	for i in cells.size():
		var q := Vector2i(cells[i] % w >> 4, cells[i] / w >> 4)
		if not grob.has(q):
			grob[q] = PackedInt32Array()
		grob[q].append(i)
	if grob.is_empty():
		return res
	for r: Dictionary in city.get("roads", []):
		if bool(r.get("bridge", false)) or String(r["cls"]) in ["track", "path", "footway", "cycleway", "steps"]:
			continue
		var pts: Array = r["pts"]
		var hw := float(r["width"]) * 0.5 + 0.6
		for s in pts.size() - 1:
			var a := Vector2(pts[s][0] - ox, pts[s][1] - oz)
			var b := Vector2(pts[s + 1][0] - ox, pts[s + 1][1] - oz)
			var box := Rect2(a, Vector2.ZERO).expand(b).grow(hw)
			for z in range(floori(box.position.y / 16.0), floori(box.end.y / 16.0) + 1):
				for x in range(floori(box.position.x / 16.0), floori(box.end.x / 16.0) + 1):
					for i: int in grob.get(Vector2i(x, z), PackedInt32Array()):
						var p := Vector2(cells[i] % w, cells[i] / w)
						var c := Geometry2D.get_closest_point_to_segment(p, a, b)
						if c.distance_to(p) >= hw or c.x < 0.0 or c.y < 0.0 or c.x > w - 1.01 or c.y > w - 1.01:
							continue
						var j := int(c.y) * w + int(c.x)
						var fx := c.x - int(c.x)
						var fz := c.y - int(c.y)
						var y := lerpf(lerpf(h[j], h[j + 1], fx), lerpf(h[j + w], h[j + w + 1], fx), fz)
						if h[cells[i]] > y - 0.3:
							res[i] = 1
	return res


const GRUBE_AB := 0.08           # Abweichung der Fahrbahnkante vom ruhigen Querschnitt, ab der ausgeglichen wird
const QUER_MAX := 0.045
const GRUBE_BIS := 1.0           # mehr ist keine Grube, sondern eine Rampe, Unterführung oder verschobene Straßenachse


func _level_lanes(city: Dictionary, col: PackedFloat32Array) -> void:
	## Das Geländemodell hat am Fahrbahnrand einzelne Gruben und Buckel (Schächte, Hecken, Mauerfüße), die eine Straße nicht
	## hat. Randlinie, Rinne und Bordstein knickten dort. Der Querschnitt aus Achshöhe und mittlerer Querneigung der
	## Umgebung ersetzt sie, bevor die Bordlinien entstehen.
	var list: Array = []
	var zufahrten: Array = []
	for r: Dictionary in city.get("roads", []):
		if bool(r.get("bridge", false)):
			continue
		if String(r["cls"]) in ["service", "track", "path", "footway"]:
			zufahrten.append(r)
		elif float(r["width"]) >= 4.5:
			list.append(r)
	# Rampen zu Tiefgaragen liegen oft in der Straße selbst und sind keine Gruben
	var rampe := {}
	for q: Vector2i in Parallel.collect(zufahrten, _ramp_cells):
		rampe[q] = true
	var stellen := Parallel.collect(list, func level_lanes_1(r: Dictionary, out: Array) -> void: _lane_pits(r, rampe, out))
	if not stellen.is_empty():
		Parallel.run(2, func level_lanes_2(k: int) -> void: _fill_lanes(stellen, heights if k == 0 else col, grid_w + k, 0.5 if k == 0 else 0.0))


func _ramp_cells(r: Dictionary, out: Array) -> void:
	## 1-m-Zellen um die steilen Stücke einer Zufahrt
	var pts: Array = r["pts"]
	var rad := float(r["width"]) * 0.5 + 1.5
	for i in pts.size() - 1:
		var a := Vector2(pts[i][0], pts[i][1])
		var b := Vector2(pts[i + 1][0], pts[i + 1][1])
		var t := (b - a).normalized()
		for j in int(a.distance_to(b)) + 1:
			var p := a.move_toward(b, float(j))
			if absf(ground_at(p.x + t.x * 1.5, p.y + t.y * 1.5) - ground_at(p.x - t.x * 1.5, p.y - t.y * 1.5)) < 0.18:
				continue
			for z in range(floori(p.y - rad), ceili(p.y + rad) + 1):
				for x in range(floori(p.x - rad), ceili(p.x + rad) + 1):
					if Vector2(x + 0.5, z + 0.5).distance_to(p) < rad:
						out.append(Vector2i(x, z))


func _lane_pits(r: Dictionary, rampe: Dictionary, out: Array) -> void:
	## Stationen (alle 1 m) mit einer Grube oder einem Buckel am Rand: [Punkt, Richtung, halbe Breite, Achshöhe, Längsneigung,
	## Kantenhöhe links und rechts gegen die Achse, fehlende Höhe links und rechts, Gewicht links und rechts]
	var P := PackedVector2Array()
	var pts: Array = r["pts"]
	var rest := 0.0
	for i in pts.size() - 1:
		var a := Vector2(pts[i][0], pts[i][1])
		var b := Vector2(pts[i + 1][0], pts[i + 1][1])
		var l := a.distance_to(b)
		while rest < l:
			P.append(a.lerp(b, rest / l))
			rest += 1.0
		rest -= l
	var n := P.size()
	if n < 20:
		return
	var hw := float(r["width"]) * 0.5
	var o := hw - 0.35
	var T := PackedVector2Array()
	var y := PackedFloat32Array()
	for i in n:
		T.append((P[mini(i + 1, n - 1)] - P[maxi(i - 1, 0)]).normalized())
		y.append(ground_at(P[i].x, P[i].y))
	# Die Querneigung läuft langsam mit, eine Grube nicht: Abweichung vom Median über 60 m. Eine Rinne am Mauerfuß kann
	# länger sein als das, deshalb zählt höchstens die übliche Querneigung
	var ruhig: Array[PackedFloat32Array] = []
	var ab: Array[PackedFloat32Array] = []
	for sd: float in [-o, o]:
		var v := PackedFloat32Array()
		for i in n:
			v.append(ground_at(P[i].x - T[i].y * sd, P[i].y + T[i].x * sd) - y[i])
		var roh := PackedFloat32Array()
		var med := PackedFloat32Array()
		var d := PackedFloat32Array()
		for i in n:
			var f := PackedFloat32Array()
			for j in range(maxi(i - 30, 0), mini(i + 31, n), 3):
				f.append(v[j])
			f.sort()
			roh.append(clampf(f[f.size() / 2], -QUER_MAX * o, QUER_MAX * o))
		for i in n:
			var sum := 0.0
			for j in range(maxi(i - 5, 0), mini(i + 6, n)):
				sum += roh[j]
			med.append(sum / float(mini(i + 6, n) - maxi(i - 5, 0)))
			d.append(v[i] - med[i])
		ruhig.append(med)
		ab.append(d)
	var gew: Array[PackedFloat32Array] = []
	var da := false
	for k in 2:
		var w := PackedFloat32Array()
		w.resize(n)
		var v: PackedFloat32Array = ab[k]
		var u: PackedFloat32Array = ab[1 - k]
		var i := 0
		while i < n:
			if absf(v[i]) <= GRUBE_AB:
				i += 1
				continue
			var j := i
			var m := i
			var frei := true
			while j + 1 < n and absf(v[j + 1]) > GRUBE_AB * 0.6:
				j += 1
				if absf(v[j]) > absf(v[m]):
					m = j
			for p in range(i, j + 1):
				var e := P[p] + Vector2(-T[p].y, T[p].x) * (o if k == 1 else -o)
				frei = frei and not rampe.has(Vector2i(floori(e.x), floori(e.y)))
			# Beide Ränder gleich stark: Entweder neigt sich die Straße in einer Kurve, oder die Achse selbst liegt daneben
			if frei and absf(v[m]) <= GRUBE_BIS and absf(absf(v[m]) - absf(u[m])) > 0.4 * absf(v[m]):
				for p in range(maxi(i - 4, 0), mini(j + 5, n)):
					w[p] = maxf(w[p], clampf(1.0 - float(maxi(i - p, p - j)) / 5.0, 0.0, 1.0))
				da = true
			i = j + 1
		gew.append(w)
	if not da:
		return
	for i in n:
		if gew[0][i] > 0.0 or gew[1][i] > 0.0:
			var st := (y[mini(i + 1, n - 1)] - y[maxi(i - 1, 0)]) / float(maxi(mini(i + 1, n - 1) - maxi(i - 1, 0), 1))
			out.append([P[i], T[i], hw, y[i], st, ruhig[0][i], ruhig[1][i], -ab[0][i], -ab[1][i], gew[0][i], gew[1][i]])


func _fill_lanes(stellen: Array, h: PackedFloat32Array, w: int, off: float) -> void:
	if h.size() != w * w:
		return
	var ox := center.x - world_size * 0.5 + off
	var oz := center.y - world_size * 0.5 + off
	var neu := {}                                # Zelle -> [Abstand zur Station, Änderung]
	for s: Array in stellen:
		var p: Vector2 = s[0]
		var t: Vector2 = s[1]
		var hw: float = s[2]
		var voll := hw + 0.75                    # die Zelle hinter der Kante bestimmt die Höhe an der Kante mit
		var rand := voll + 1.5
		for z in range(maxi(floori(p.y - rand - oz), 0), mini(ceili(p.y + rand - oz), w - 1) + 1):
			for x in range(maxi(floori(p.x - rand - ox), 0), mini(ceili(p.x + rand - ox), w - 1) + 1):
				var d := Vector2(x + ox, z + oz) - p
				var lang := d.dot(t)
				if absf(lang) > 0.75:
					continue
				var quer := d.x * -t.y + d.y * t.x
				var k := 1 if quer > 0.0 else 0
				var g: float = s[9 + k]
				if g <= 0.0 or absf(quer) >= rand:
					continue
				var idx := z * w + x
				var alt = neu.get(idx)
				if alt != null and alt[0] <= absf(lang):
					continue
				var dy: float = s[7 + k] * (rand - absf(quer)) / 1.5       # neben der Fahrbahn läuft die Korrektur der Kante aus
				if absf(quer) <= voll:
					dy = s[3] + s[4] * lang + s[5 + k] * minf(absf(quer), hw) / (hw - 0.35) - h[idx]
				neu[idx] = [absf(lang), clampf(dy, -GRUBE_BIS, GRUBE_BIS) * g]
	for idx: int in neu:
		h[idx] += neu[idx][1]


static func _cap_at(h: PackedFloat32Array, w: int, x: int, z: int, top: float) -> void:
	if x >= 0 and z >= 0 and x < w and z < w and h.size() == w * w and h[z * w + x] > top:
		h[z * w + x] = top


const INSEL_STUFE := 0.5              # größerer Höhenunterschied quer: keine Insel, sondern zwei Gehwege


func _trim_walks(city: Dictionary) -> void:
	## Der Gehwegstreifen neben dem Bordstein endet an Stützmauern und Geländesprüngen: Er kragte sonst über die
	## Mauerkante aus oder lief als schiefe Ebene in den Hang. Eine „Insel“, durch die eine Stützmauer läuft, ist
	## keine: Dort liegen zwei Gehwege auf verschiedener Höhe, jeder reicht nur bis an die Mauer.
	var segs := {}                    # 8-m-Zelle -> Mauerabschnitte [a, b, ...]
	for br in city.get("barriers", []):
		if not (String(br.get("kind", "")) in ["retaining_wall", "city_wall"]) or bool(br.get("bridge", false)):
			continue
		var pts: Array = br["pts"]
		for i in pts.size() - 1:
			var a := Vector2(pts[i][0], pts[i][1])
			var b := Vector2(pts[i + 1][0], pts[i + 1][1])
			var r := Rect2(a, Vector2.ZERO).expand(b).grow(6.5)
			for cx in range(floori(r.position.x / 8.0), floori(r.end.x / 8.0) + 1):
				for cz in range(floori(r.position.y / 8.0), floori(r.end.y / 8.0) + 1):
					var key := Vector2i(cx, cz)
					if not segs.has(key):
						segs[key] = PackedVector2Array()
					segs[key].append(a)
					segs[key].append(b)
	Parallel.each(curbs, func trim_walks_1(c: Dictionary, _k: int) -> void:
		var p: PackedVector2Array = c["p"]
		var n: PackedVector2Array = c["n"]
		var d: PackedFloat32Array = c["d"]
		var isl: PackedByteArray = c["isl"]
		for i in p.size():
			if isl[i] == 0 and d[i] < 0.6:
				continue
			var reach := d[i] * 2.0 + 0.5 if isl[i] > 0 else d[i] + 0.45
			var near: PackedVector2Array = segs.get(Vector2i(floori(p[i].x / 8.0), floori(p[i].y / 8.0)), PackedVector2Array())
			for k in range(0, near.size(), 2):
				var hit = Geometry2D.segment_intersects_segment(p[i], p[i] + n[i] * reach, near[k], near[k + 1])
				if hit != null:
					d[i] = clampf(p[i].distance_to(hit) - 0.45, 0.2, 3.0 if isl[i] > 0 else d[i])
					isl[i] = 0
			var px := p[i].x
			var pz := p[i].y
			var nx := n[i].x
			var nz := n[i].y
			if isl[i] > 0:
				# Zwischen zwei Straßen auf verschiedener Höhe liegt eine Böschung. Als Insel hinge der Gehweg waagrecht über ihr
				var h0 := ground_at(px + nx * 0.3, pz + nz * 0.3)
				var a := 0.8
				while a < d[i] * 2.0 and absf(ground_at(px + nx * a, pz + nz * a) - h0) < INSEL_STUFE:
					a += 0.5
				if a >= d[i] * 2.0:
					continue
				isl[i] = 0
				d[i] = minf(d[i] * 2.0, 3.0)
			var g0 := ground_at(px + nx * 0.3, pz + nz * 0.3)
			# grob in Meterschritten; fein (0,3 m) nur, wo zwischen zwei Proben ein Sprung liegen kann
			var gp := g0
			var flat := true
			var q := 0.3
			while q < d[i] + 0.3:
				q = minf(q + 1.0, d[i] + 0.3)
				var gq := ground_at(px + nx * q, pz + nz * q)
				if absf(gq - gp) > 0.2:
					flat = false
					break
				gp = gq
			if flat:
				continue
			var o := 0.6
			while o <= d[i] + 0.3:
				var g := ground_at(p[i].x + n[i].x * o, p[i].y + n[i].y * o)
				if absf(g - g0) > 0.2:
					d[i] = maxf(o - 0.45, 0.2)
					break
				g0 = g
				o += 0.3
		c["d"] = d
		c["isl"] = isl)


# Übergang der Kollision von der Fahrbahn auf den Gehweg, Abstand zur Bordkante in m. Eine Kante kennt das Meterraster nicht.
# Ziel bei 11 cm Bord: 30 cm davor höchstens 4 cm über der Fahrbahn, 30 cm dahinter höchstens 5 cm unter dem Gehweg. Gemessen
# halten das 97 % der Punkte davor und 91 % dahinter. Weiter hinten beginnend sänken Füße tiefer ein, weiter vorn schwebten Räder.
# Eine Stufe an der Kante läge je nach Lage zum Raster bis 9 cm daneben.
const BORD_VOR := 0.6
const BORD_NACH := 0.9
const STREIFEN := 100.0            # Breite der Arbeitsstreifen in _level_curbs (Reichweite eines Abschnitts unter 12 m)


func _level_curbs(col: PackedFloat32Array, city: Dictionary, start: Array) -> void:
	## Gelände an die Bordsteine anpassen:
	## Unter Bordstein und Streifen liegt es höchstens auf Fahrbahnhöhe (nur absenken: Böschungen bleiben) und bleibt unter
	## dem ganzen Streifen, sonst schaut es zwischen den Netzknoten hervor. Die Oberfläche des Streifens merkt sich `_lift`
	## für height_at, die Kollision bekommt sie direkt. start = [Höhen, Kollision] vor dem Straßenbau.
	var alle := _all_strips()                    # gilt, bis _refine Querschnitte einfügt
	_separate_walks(alle)
	trace("borde_trennen")
	Parallel.each(curbs, func level_curbs_1(c: Dictionary, _k: int) -> void: c["e"] = _back_edges(c))
	var has_col := col.size() == (grid_w + 1) * (grid_w + 1)
	# Stand vor dem Senken, siehe _refill. Der erste Schreibzugriff trennt das Abbild, das muss vor den Threads geschehen
	var vorher := heights.duplicate()
	heights[0] = heights[0]
	var breit: Array = []
	for c in curbs:
		breit.append((c["d"] as PackedFloat32Array).duplicate())
	var todo := PackedInt32Array()               # [Bordlinie, Abschnitt, Bordlinie, Abschnitt, ...], in der ersten Runde alle
	# Senkt eine Nachbarlinie das Gelände an der Hinterkante, fällt der Streifen dorthin steiler ab und das Gelände darunter
	# muss nachrücken. Es wird nur gesenkt, das kommt nach wenigen Runden zur Ruhe.
	var pruefen: Array = []                      # je Bordlinie und Abschnitt: 1 = am Ende genau prüfen
	for ci in curbs.size():
		var leer := PackedByteArray()
		leer.resize(curbs[ci]["p"].size())
		pruefen.append(leer)
	var felder := _curb_fields()
	for runde in 6:
		var eng := PackedInt32Array()
		var nahe := _near_fields(todo) if runde > 0 else PackedByteArray()
		for teil: PackedInt32Array in (_run_strips(alle, _sink_strip) if runde == 0 else _in_strips(todo, _sink_strip)):
			eng.append_array(teil)
		var neu: Array = []
		neu.resize(curbs.size())
		for ci in curbs.size():
			neu[ci] = PackedInt32Array()
		for q in range(0, eng.size(), 2):
			pruefen[eng[q]][eng[q + 1]] = 1
		for teil: PackedInt64Array in _in_strips(eng, _buried, STREIFEN, true):
			for q in range(0, teil.size(), 3):
				var gekuerzt: PackedInt32Array = neu[teil[q]]
				var i := teil[q + 1]
				# Das Gelände wird hier nur tiefer: Was vorhin unter dem Streifen lag, bleibt darunter. Nur wenn der Nachbarabschnitt
				# kürzer geworden ist, liegt auch dieser Streifen anders und wird ganz geprüft
				var reihen := -1 if gekuerzt.has(i - 1) or gekuerzt.has(i + 1) else teil[q + 2]
				if reihen != 0 and _clear_walk(curbs[teil[q]], i, col if has_col else PackedFloat32Array(), reihen) > 0:
					gekuerzt.append(i)
		# Ab der zweiten Runde nur Linien, in deren Nähe sich das Gelände geändert haben kann. Bei den anderen käme dasselbe heraus
		Parallel.each(curbs, func level_curbs_2(c: Dictionary, ci: int) -> void:
			if runde == 0 or (felder[ci] as PackedInt32Array).size() > 0 and Array(felder[ci]).any(func(b: int) -> bool: return nahe[b] > 0):
				neu[ci] = _follow_ground(c, neu[ci]))
		todo = PackedInt32Array()
		for ci in curbs.size():
			for i: int in neu[ci]:
				todo.append(ci)
				todo.append(i)
		trace("borde_runde_%d" % runde)
		if todo.is_empty():
			break
	_refill(vorher, breit, col if has_col else PackedFloat32Array(), start[1], pruefen, alle)
	trace("borde_mulden")
	# Eine Bordlinie je Paket: Die Linien sind sehr verschieden lang, nur wenige brauchen die genaue Prüfung
	Parallel.run(curbs.size(), func level_curbs_3(ci: int) -> void: _refine(curbs[ci], pruefen[ci]))
	trace("borde_verfeinern")
	_follow_lanes(col, city, start)
	trace("kollision_der_fahrbahnen")
	_lift.resize(grid_w * grid_w)
	var surf := PackedFloat32Array()             # Streifenoberfläche + 1000 (0 = keine)
	surf.resize(grid_w * grid_w)
	var cs := PackedFloat32Array()               # ebenso für die Punkte der Kollision
	if has_col:
		cs.resize(col.size())
	# Es zählt der höchste Wert je Punkt, die Reihenfolge ist gleich. Schmale Streifen verteilen die Arbeit besser
	var hits := _run_strips(_all_strips(40.0), _lift_strip.bind(col, surf, cs))
	Parallel.run(hits.size(), func level_curbs_4(s: int) -> void:
		for idx in (hits[s][0] as PackedInt32Array):
			_lift[idx] = clampi(int((surf[idx] - 1000.0 - heights[idx]) / LQ), 0, 255))
	# Jeder Punkt steht nur in einer der Listen, darum dürfen sie gleichzeitig schreiben
	Parallel.run(hits.size(), func level_curbs_5(s: int) -> void:
		for ci in (hits[s][1] as PackedInt32Array):
			var ys := cs[ci] - 1000.0
			var dy := absf(col[ci] - ys)
			# Mehr als 40 cm: am Rand einer Böschung trägt der Streifen trotzdem, über einem Tunnel nicht. Dort liegt die
			# Kollision schon in den Kartendaten tiefer als das Gelände
			if dy < 0.4 or (dy < 1.5 and _same_ground(start, ci)):
				col[ci] = ys)


func _curb_fields() -> Array:
	## Je Bordlinie die 16-m-Felder, in denen ihre Punkte liegen (zwei Felder Rand)
	var nb := int(ceil(world_size / 16.0)) + 4
	var org := center - Vector2(world_size, world_size) * 0.5
	var res: Array = []
	res.resize(curbs.size())
	Parallel.each(curbs, func curb_fields_1(c: Dictionary, ci: int) -> void:
		var lst := PackedInt32Array()
		var zuletzt := -1
		for p: Vector2 in c["p"]:
			var b := (clampi(int((p.y - org.y) / 16.0), 0, nb - 5) + 2) * nb + clampi(int((p.x - org.x) / 16.0), 0, nb - 5) + 2
			if b != zuletzt:
				lst.append(b)
				zuletzt = b
		res[ci] = lst)
	return res


func _near_fields(todo: PackedInt32Array) -> PackedByteArray:
	## 16-m-Felder im Umkreis dieser Abschnitte. Ein Abschnitt ändert das Gelände keine 12 m weit, die Hinterkante eines anderen
	## liegt höchstens 3 m neben dessen Bordpunkt: Ein Feld Umkreis deckt beides ab
	var nb := int(ceil(world_size / 16.0)) + 4
	var org := center - Vector2(world_size, world_size) * 0.5
	var nah := PackedByteArray()
	nah.resize(nb * nb)
	for q in range(0, todo.size(), 2):
		var p: Vector2 = curbs[todo[q]]["p"][todo[q + 1]]
		var b := (clampi(int((p.y - org.y) / 16.0), 0, nb - 5) + 2) * nb + clampi(int((p.x - org.x) / 16.0), 0, nb - 5) + 2
		if nah[b] == 2:
			continue
		for dz in [-nb, 0, nb]:
			for dx in range(-1, 2):
				nah[b + dz + dx] = maxi(nah[b + dz + dx], 1)
		nah[b] = 2
	return nah


func _refill(vorher: PackedFloat32Array, breit: Array, col: PackedFloat32Array, c0: PackedFloat32Array, pruefen: Array, alle: Array) -> void:
	## Wird ein Streifen in den Runden gekürzt, bleibt dahinter die Mulde zurück, die für den breiteren gesenkt wurde: ein nackter
	## Bordstein vor einem Abbruch, wo die Karte ebenes Gelände hat. Hier kommt das Gelände zurück, höchstens so weit, wie es
	## unter den endgültigen Streifen der Umgebung Platz hat. Es wird nur angehoben. breit = Tiefen vor der ersten Runde,
	## c0 = Kollision vor dem Straßenbau. Über einem Tunnel liegt sie tiefer als das Gelände, das bleibt so
	var gw := grid_w
	var kurz := PackedInt32Array()
	for ci in curbs.size():
		var d: PackedFloat32Array = curbs[ci]["d"]
		var alt: PackedFloat32Array = breit[ci]
		if d == alt:
			continue
		for i in d.size() - 1:
			if d[i] < alt[i] - 0.1 or d[i + 1] < alt[i + 1] - 0.1:
				kurz.append(ci)
				kurz.append(i)
	if kurz.is_empty():
		return
	var grenze := PackedFloat32Array()           # je Rasterpunkt einer Mulde die höchste erlaubte Höhe + 1000 (0 = keine Mulde)
	grenze.resize(gw * gw)
	var feld := PackedByteArray()                # 1 = Mulde oder Nachbarpunkt davon
	feld.resize(gw * gw)
	var nb := int(ceil(world_size / 4.0)) + 2
	var nah := PackedByteArray()                 # dasselbe in 4-m-Feldern, ein Feld Rand
	nah.resize(nb * nb)
	grenze[0] = 0.0                              # eigener Speicher, bevor mehrere Threads schreiben
	feld[0] = 0
	nah[0] = 0
	var funde := _in_strips(kurz, _find_pits.bind(vorher, breit, grenze, feld, nah), 60.0)
	# Hinterkante der gekürzten Streifen: Gerechnet wird mit der Höhe, die sie wieder bekommen soll
	var soll := {}
	for fund: Array in funde:
		var pkt: PackedInt32Array = fund[1]
		for q in range(0, pkt.size(), 2):
			var ci := pkt[q]
			var i := pkt[q + 1]
			if not soll.has(ci):
				soll[ci] = (curbs[ci]["e"] as PackedFloat32Array).duplicate()
			var c: Dictionary = curbs[ci]
			var g := _at(vorher, c["p"][i].x + c["n"][i].x * c["d"][i], c["p"][i].y + c["n"][i].y * c["d"][i])
			soll[ci][i] = maxf(c["e"][i], minf(g, c["y"][i]))
	if soll.is_empty():
		return
	_run_strips(alle, _limit_pits.bind(soll, grenze, feld, nah))
	for fund: Array in funde:
		var hoch := PackedInt32Array()
		for idx: int in fund[0]:
			if grenze[idx] - 1000.0 > heights[idx]:
				heights[idx] = grenze[idx] - 1000.0
				hoch.append(idx)
		if col.is_empty():
			continue
		for idx in hoch:
			for q in 4:
				var x := clampi(idx % gw + (q & 1), 1, gw - 1)
				var z := clampi(idx / gw + (q >> 1), 1, gw - 1)
				var i := z * gw + x
				col[i + z] = maxf(col[i + z], minf(c0[i + z], (heights[i] + heights[i - 1] + heights[i - gw] + heights[i - gw - 1]) * 0.25))
	# Hinterkanten auf das angehobene Gelände setzen, die Streifen dort am Ende genau prüfen
	for fund: Array in funde:
		var pkt: PackedInt32Array = fund[1]
		for q in range(0, pkt.size(), 2):
			var c: Dictionary = curbs[pkt[q]]
			var i := pkt[q + 1]
			c["e"][i] = maxf(c["e"][i], ground_at(c["p"][i].x + c["n"][i].x * c["d"][i], c["p"][i].y + c["n"][i].y * c["d"][i]))
			pruefen[pkt[q]][i] = 1


const MULDE := 0.25                          # flachere Mulden bleiben


func _find_pits(lst: PackedInt32Array, h0: PackedFloat32Array, breit: Array, grenze: PackedFloat32Array, feld: PackedByteArray, nah: PackedByteArray) -> Array:
	## Rasterpunkte der Mulden hinter gekürzten Streifen. Rückgabe: [Rasterpunkte, betroffene Bordpunkte als Paare Linie, Punkt]
	var gw := grid_w
	var org := center - Vector2(world_size, world_size) * 0.5
	var nb := int(ceil(world_size / 4.0)) + 2
	var zellen := PackedInt32Array()
	var punkte := PackedInt32Array()
	for t in range(0, lst.size(), 2):
		var c: Dictionary = curbs[lst[t]]
		var alt: PackedFloat32Array = breit[lst[t]]
		var i := lst[t + 1]
		var p0: Vector2 = c["p"][i] - org
		var p1: Vector2 = c["p"][i + 1] - org
		var n0: Vector2 = c["n"][i]
		var n1: Vector2 = c["n"][i + 1]
		var d0: float = c["d"][i]
		var d1: float = c["d"][i + 1]
		var war := false
		var k := maxi(1, int(ceil(p0.distance_to(p1) / 0.7)))
		for j in k + 1:
			var f := float(j) / float(k)
			var q := p0.lerp(p1, f)
			var m := n0.lerp(n1, f)
			var o := lerpf(d0, d1, f)
			var bis := lerpf(alt[i], alt[i + 1], f) + 0.8
			while o <= bis:
				var x := int(q.x + m.x * o)
				var z := int(q.y + m.y * o)
				o += 0.6
				if x < 1 or z < 1 or x >= gw - 1 or z >= gw - 1:
					continue
				var idx := z * gw + x
				if grenze[idx] > 0.0:
					war = true
				elif heights[idx] < h0[idx] - MULDE:
					war = true
					grenze[idx] = h0[idx] + 1000.0
					zellen.append(idx)
					for dz in [-gw, 0, gw]:
						feld[idx + dz - 1] = 1
						feld[idx + dz] = 1
						feld[idx + dz + 1] = 1
					var b := ((z >> 2) + 1) * nb + (x >> 2) + 1
					if nah[b] < 2:                       # 2 = Umgebung schon eingetragen
						for dz in [-nb, 0, nb]:
							for dx in range(-1, 2):
								nah[b + dz + dx] = maxi(nah[b + dz + dx], 1)
						nah[b] = 2
		if war:
			for e in 2:
				punkte.append(lst[t])
				punkte.append(i + e)
	return [zellen, punkte]


func _limit_pits(lst: PackedInt32Array, soll: Dictionary, grenze: PackedFloat32Array, feld: PackedByteArray, nah: PackedByteArray) -> void:
	## Das Netz im Quadrat um einen Streifenpunkt hängt an neun Rasterpunkten. Liegen alle neun unter dem Streifen, dann auch das Netz
	var gw := grid_w
	var nb := int(ceil(world_size / 4.0)) + 2
	var org := center - Vector2(world_size, world_size) * 0.5
	for t in range(0, lst.size(), 2):
		var c: Dictionary = curbs[lst[t]]
		var i := lst[t + 1]
		var e: PackedFloat32Array = soll.get(lst[t], c["e"])
		var p0: Vector2 = c["p"][i] - org
		var p1: Vector2 = c["p"][i + 1] - org
		var n0: Vector2 = c["n"][i]
		var n1: Vector2 = c["n"][i + 1]
		var d0: float = c["d"][i]
		var d1: float = c["d"][i + 1]
		# Mulden in der Nähe? Proben alle 2 m an Vorder- und Hinterkante: Kein Punkt des Streifens liegt weiter als 1,8 m von einer
		# entfernt, dazu 2 m für die neun Rasterpunkte. Das bleibt unter der Feldbreite
		var kn := maxi(1, int(ceil(p0.distance_to(p1) / 2.0)))
		var da := false
		for j in kn + 1:
			var f := float(j) / float(kn)
			var a := p0.lerp(p1, f)
			var b := a + n0.lerp(n1, f) * lerpf(d0, d1, f)
			if nah[(clampi(int(a.y / 4.0), 0, nb - 3) + 1) * nb + clampi(int(a.x / 4.0), 0, nb - 3) + 1] > 0 \
					or nah[(clampi(int(b.y / 4.0), 0, nb - 3) + 1) * nb + clampi(int(b.x / 4.0), 0, nb - 3) + 1] > 0:
				da = true
				break
		if not da:
			continue
		var k := maxi(1, int(ceil(p0.distance_to(p1) / 0.7)))
		for j in k + 1:
			var f := float(j) / float(k)
			var qx := p0.x + (p1.x - p0.x) * f
			var qz := p0.y + (p1.y - p0.y) * f
			var mx := n0.x + (n1.x - n0.x) * f
			var mz := n0.y + (n1.y - n0.y) * f
			var d := d0 + (d1 - d0) * f
			var o := 0.0
			while true:
				var x := int(qx + mx * o)
				var z := int(qz + mz * o)
				if x > 0 and z > 0 and x < gw - 1 and z < gw - 1 and feld[z * gw + x] > 0:
					var y := lerpf(c["y"][i], c["y"][i + 1], f)
					var top := y + lerpf(c["h"][i], c["h"][i + 1], f)
					var hoch := minf(y, _strip_y(top, lerpf(e[i], e[i + 1], f), d, o) - 0.03) + 1000.0
					for dz in [-gw, 0, gw]:
						for idx in range(z * gw + x + dz - 1, z * gw + x + dz + 2):
							if grenze[idx] > hoch:
								grenze[idx] = hoch
				if o >= d:
					break
				o = minf(o + 0.7, d)


func _at(h: PackedFloat32Array, x: float, z: float) -> float:
	## Wie ground_at, für ein Abbild der Höhen
	var fx := clampf(x - center.x + world_size * 0.5 - 0.5, 0.0, grid_w - 1.001)
	var fz := clampf(z - center.y + world_size * 0.5 - 0.5, 0.0, grid_w - 1.001)
	var i := int(fz) * grid_w + int(fx)
	return lerpf(lerpf(h[i], h[i + 1], fx - int(fx)), lerpf(h[i + grid_w], h[i + grid_w + 1], fx - int(fx)), fz - int(fz))


func _same_ground(start: Array, k: int) -> bool:
	## Lag der Kollisionspunkt k vor dem Straßenbau auf dem gezeichneten Netz?
	var w := grid_w
	var x := k % (w + 1)
	var z := k / (w + 1)
	if x < 1 or z < 1 or x >= w or z >= w or start.size() < 2 or start[0].size() != w * w or start[1].size() != (w + 1) * (w + 1):
		return false
	var h0: PackedFloat32Array = start[0]
	var i := z * w + x
	return absf(start[1][k] - (h0[i] + h0[i - 1] + h0[i - w] + h0[i - w - 1]) * 0.25) < 0.01


func _follow_lanes(col: PackedFloat32Array, city: Dictionary, start: Array) -> void:
	## Kollision der Fahrbahnen auf das gezeichnete Netz legen. Dessen Punkte liegen wie die der Kollision auf ganzen Metern,
	## ihre Höhe ist das Mittel der vier Zellen ringsum. So liefern es auch die Kartendaten. Die Schritte davor ändern beide
	## Raster aber getrennt, Autos schwebten danach oder sanken ein. Wo die Kollision schon vorher absichtlich anders lag
	## (Tunnel, abgesenkte Unterführungen), bleibt sie. Die Gehwege kommen danach in _lift_strip.
	var w := grid_w
	var m := w + 1
	if col.size() != m * m or start.size() < 2 or start[0].size() != w * w or start[1].size() != m * m:
		return
	var h := heights
	var h0: PackedFloat32Array = start[0]
	var c0: PackedFloat32Array = start[1]
	var ox := center.x - world_size * 0.5
	var oz := center.y - world_size * 0.5
	var list: Array = []
	for r: Dictionary in city.get("roads", []):
		if not bool(r.get("bridge", false)) and not String(r["cls"]) in ["track", "path", "footway", "cycleway", "steps"]:
			list.append(r)
	# Die Höhe eines Punkts hängt nur vom Netz ab. Treffen sich zwei Straßen, schreiben beide dort denselben Wert, die Reihenfolge
	# spielt keine Rolle. Der erste Schreibzugriff trennt col vom Abbild in start, bevor mehrere Fäden schreiben
	col[0] = col[0]
	Parallel.each(list, func follow_lanes_1(r: Dictionary, _k: int) -> void:
		var pts: Array = r["pts"]
		var hw := float(r["width"]) * 0.5 + 1.0          # die Bordlinie kann neben der Kartenbreite liegen
		for s in pts.size() - 1:
			var ax := float(pts[s][0]) - ox
			var az := float(pts[s][1]) - oz
			var bx := float(pts[s + 1][0]) - ox
			var bz := float(pts[s + 1][1]) - oz
			var l := Vector2(bx - ax, bz - az).length()
			if l < 0.01:
				continue
			var tx := (bx - ax) / l
			var tz := (bz - az) / l
			var rand_z := absf(tx) * hw + absf(tz) * 1.0 # in Längsrichtung 1 m Überstand für die Knicke
			for z in range(maxi(ceili(minf(az, bz) - rand_z), 1), mini(floori(maxf(az, bz) + rand_z), w - 1) + 1):
				# Strecke dieser Zeile innerhalb des Straßenbands
				var dz := float(z) - az
				var von := -INF
				var bis := INF
				if absf(tz) > 0.0001:                    # quer: |dx * -tz + dz * tx| <= hw
					von = dz * tx / tz - hw / absf(tz)
					bis = dz * tx / tz + hw / absf(tz)
				elif absf(dz * tx) > hw:
					continue
				if absf(tx) > 0.0001:                    # längs: -1 <= dx * tx + dz * tz <= l + 1
					var u := (-1.0 - dz * tz) / tx
					var v := (l + 1.0 - dz * tz) / tx
					von = maxf(von, minf(u, v))
					bis = minf(bis, maxf(u, v))
				elif dz * tz < -1.0 or dz * tz > l + 1.0:
					continue
				var x0 := maxi(ceili(ax + von), 1)
				var x1 := mini(floori(ax + bis), w - 1)
				if x0 > x1:
					continue
				var links := h[z * w + x0 - 1] + h[z * w + x0 - w - 1]
				for i in range(z * w + x0, z * w + x1 + 1):
					var k := i + z                       # eine Spalte mehr je Zeile
					var rechts := h[i] + h[i - w]
					var y := (links + rechts) * 0.25
					links = rechts
					if absf(col[k] - y) > 0.0005 and absf(c0[k] - (h0[i] + h0[i - 1] + h0[i - w] + h0[i - w - 1]) * 0.25) < 0.01:
						col[k] = y)


func _in_strips(todo: PackedInt32Array, f: Callable, breite: float = STREIFEN, nur_lesen: bool = false) -> Array:
	## f(Abschnitte) je Arbeitsstreifen von Nord nach Süd: erst alle geraden, dann alle ungeraden. Gleichzeitig bearbeitete
	## Streifen liegen damit weit auseinander und schreiben nie in dieselben Rasterpunkte. Ein Abschnitt reicht keine 12 m weit,
	## breite muss über dem Doppelten liegen. nur_lesen: gleich große Pakete ohne Trennung, die Reihenfolge bleibt dieselbe.
	var ns := int(ceil(world_size / breite))
	var oz := center.y - world_size * 0.5
	var teile: Array = []
	for s in ns:
		teile.append(PackedInt32Array())
	for q in range(0, todo.size(), 2):
		var z: float = curbs[todo[q]]["p"][todo[q + 1]].y
		var lst: PackedInt32Array = teile[clampi(int((z - oz) / breite), 0, ns - 1)]
		lst.append(todo[q])
		lst.append(todo[q + 1])
	var res: Array = []
	if nur_lesen:
		var alle := PackedInt32Array()
		for teil: PackedInt32Array in teile:
			alle.append_array(teil)
		var m := alle.size() / 2
		var np := mini(32, m)
		res.resize(np)
		Parallel.run(np, func(k: int) -> void: res[k] = f.call(alle.slice(m * k / np * 2, m * (k + 1) / np * 2)), f.get_method())
		return res
	return _run_strips(teile, f)


func _run_strips(teile: Array, f: Callable) -> Array:
	## Erst alle geraden, dann alle ungeraden Arbeitsstreifen, siehe _in_strips
	var ns := teile.size()
	var res: Array = []
	res.resize(ns)
	for ph in 2:
		Parallel.run((ns + 1 - ph) / 2, func(k: int) -> void: res[k * 2 + ph] = f.call(teile[k * 2 + ph]), f.get_method())
	return res


func _all_strips(breite: float = STREIFEN) -> Array:
	## Alle Abschnitte aller Linien, verteilt wie in _in_strips. Einige Zehntausend je Kachel, darum gleichzeitig
	var ns := int(ceil(world_size / breite))
	var oz := center.y - world_size * 0.5
	var m := mini(Parallel.PAKETE, curbs.size())
	var pakete: Array = []
	pakete.resize(m)
	Parallel.run(m, func all_strips_1(k: int) -> void:
		var eigen: Array = []
		for s in ns:
			eigen.append(PackedInt32Array())
		for ci in range(curbs.size() * k / m, curbs.size() * (k + 1) / m):
			var p: PackedVector2Array = curbs[ci]["p"]
			for i in p.size() - 1:
				var lst: PackedInt32Array = eigen[clampi(int((p[i].y - oz) / breite), 0, ns - 1)]
				lst.append(ci)
				lst.append(i)
		pakete[k] = eigen)
	var teile: Array = []
	for s in ns:
		var lst := PackedInt32Array()
		for eigen: Array in pakete:
			lst.append_array(eigen[s])
		teile.append(lst)
	return teile


func _separate_walks(alle: Array) -> void:
	## Liegen zwei Straßen verschieden hoch nebeneinander, überlappen sich ihre Gehwegstreifen am Hang dazwischen. Jeder
	## Rasterpunkt gehört dem näheren Bordstein; der andere Streifen endet davor und lässt der Böschung Platz.
	var gw := grid_w
	var ox := center.x - world_size * 0.5
	var oz := center.y - world_size * 0.5
	var nah := PackedFloat32Array()              # Abstand zum nächsten Bordstein und Höhe seines Gehwegs
	var lage := PackedFloat32Array()
	nah.resize(gw * gw)
	lage.resize(gw * gw)
	nah.fill(99.0)
	_run_strips(alle, func separate_walks_1(lst: PackedInt32Array) -> void:
		for q in range(0, lst.size(), 2):
			var c: Dictionary = curbs[lst[q]]
			var i := lst[q + 1]
			var a: Vector2 = c["p"][i] - Vector2(ox, oz)
			var b: Vector2 = c["p"][i + 1] - Vector2(ox, oz)
			var na: Vector2 = c["n"][i]
			var nb: Vector2 = c["n"][i + 1]
			var da: float = c["d"][i]
			var db: float = c["d"][i + 1]
			var ta: float = c["y"][i] + c["h"][i]
			var tb: float = c["y"][i + 1] + c["h"][i + 1]
			var k := maxi(1, int(ceil(a.distance_to(b) / 0.7)))
			for j in k:
				var f := float(j) / float(k)
				var p := a.lerp(b, f)
				var n := na.lerp(nb, f)
				var d := lerpf(da, db, f)
				var o := 0.0
				while o <= d:
					var x := p.x + n.x * o
					var z := p.y + n.y * o
					if x >= 0.0 and z >= 0.0 and x < gw and z < gw:
						var idx := int(z) * gw + int(x)
						if o < nah[idx]:
							nah[idx] = o
							lage[idx] = lerpf(ta, tb, f)
					o += 0.7)
	Parallel.each(curbs, func separate_walks_2(c: Dictionary, _k: int) -> void:
		var p: PackedVector2Array = c["p"]
		var n: PackedVector2Array = c["n"]
		var y: PackedFloat32Array = c["y"]
		var h: PackedFloat32Array = c["h"]
		var d: PackedFloat32Array = c["d"]
		var isl: PackedByteArray = c["isl"]
		for i in p.size():
			var o := 0.5
			while o < d[i] + 0.7:
				var x := p[i].x + n[i].x * o - ox
				var z := p[i].y + n[i].y * o - oz
				if x < 0.0 or z < 0.0 or x >= gw or z >= gw:
					break
				var idx := int(z) * gw + int(x)
				if nah[idx] < o - 0.1 and absf(lage[idx] - y[i] - h[i]) > 0.3:
					d[i] = clampf(o - 0.7, 0.2, d[i])
					isl[i] = 0
					break
				o += 0.35)


func _back_edges(c: Dictionary) -> PackedFloat32Array:
	## Höhe der Hinterkante des Streifens aus dem noch unveränderten Gelände
	var p: PackedVector2Array = c["p"]
	var n: PackedVector2Array = c["n"]
	var y: PackedFloat32Array = c["y"]
	var h: PackedFloat32Array = c["h"]
	var d: PackedFloat32Array = c["d"]
	var isl: PackedByteArray = c["isl"]
	var e := PackedFloat32Array()
	e.resize(p.size())
	for i in p.size():
		var di := d[i]
		if isl[i] > 0:
			e[i] = y[i] + h[i]
			continue
		var g := ground_at(p[i].x + n[i].x * di, p[i].y + n[i].y * di)
		# ansteigendes Gelände liegt bis knapp 2 m hinter dem Bord auf Fahrbahnhöhe (siehe _sink_strip). Platz und
		# Gleisbereich auf Gehweghöhe sind kein Anstieg, der Streifen schließt eben an
		if g > y[i] and di < 2.4 and (g > y[i] + h[i] + 0.04 or ground_at(p[i].x + n[i].x * (di + 0.55), p[i].y + n[i].y * (di + 0.55)) > g + 0.1):
			g = lerpf(y[i], g, smoothstep(1.4, 2.4, di))
		e[i] = g
	return e


func _buried(todo: PackedInt32Array) -> PackedInt64Array:
	## Abschnitte, durch deren Gehwegstreifen noch Gelände steht: Bordlinie, Abschnitt und dessen Querschnitte (siehe _clear_walk)
	var res := PackedInt64Array()
	var q1 := PackedFloat32Array()               # Querschnitt am Ende des vorigen Abschnitts, meist zugleich der nächste Anfang
	var q1_c := -1
	var q1_i := -1
	for q in range(0, todo.size(), 2):
		var c: Dictionary = curbs[todo[q]]
		var i := todo[q + 1]
		var k := maxi(2, int(ceil(c["p"][i].distance_to(c["p"][i + 1]) / 0.5)))
		var q0 := q1 if q1_c == todo[q] and q1_i == i else _profile(c, i, false)
		q1 = _profile(c, i + 1, false)
		q1_c = todo[q]
		q1_i = i + 1
		if _pokes(c["p"][i], c["p"][i + 1], c["n"][i], c["n"][i + 1], q0, q1, k, 0.03):
			res.append(todo[q])
			res.append(i)
			res.append(_clear_walk(c, i, PackedFloat32Array(), -1, true))
	return res


func _follow_ground(c: Dictionary, kurz: PackedInt32Array) -> PackedInt32Array:
	## Hinterkante auf das gesenkte Gelände setzen. kurz: Abschnitte, deren Streifen gerade gekürzt wurde. Rückgabe: Abschnitte,
	## deren Streifen dadurch anders liegt als zuvor
	var p: PackedVector2Array = c["p"]
	var n: PackedVector2Array = c["n"]
	var d: PackedFloat32Array = c["d"]
	var e: PackedFloat32Array = c["e"]
	var isl: PackedByteArray = c["isl"]
	var res := PackedInt32Array()
	var last := -1
	for i in p.size():
		var g := e[i]
		if isl[i] == 0:
			g = ground_at(p[i].x + n[i].x * d[i], p[i].y + n[i].y * d[i])
		if g < e[i] - 0.04 or (not kurz.is_empty() and (kurz.has(i) or kurz.has(i - 1))):
			for q in [i - 1, i]:
				if q > last and q >= 0 and q < p.size() - 1:
					res.append(q)
					last = q
		e[i] = g
	return res


func _profile(c: Dictionary, i: int, drape: bool = true) -> PackedFloat32Array:
	return apron_profile(c["p"][i], c["n"][i], c["y"][i] + c["h"][i], c["d"][i], c["e"][i], c["isl"][i] > 0, drape)


func apron_profile(p: Vector2, n: Vector2, top: float, d: float, e: float, isl: bool, drape: bool = true) -> PackedFloat32Array:
	## Querschnitt des Gehwegstreifens, wie ihn roads.gd baut: Abstände und Höhen der vier Knoten hinter dem Bordstein
	## [o0, o1, o2, o3, y0, y1, y2, y3]. An den Knoten liegt er nie unter dem Gelände, die Hinterkante taucht knapp ein.
	var dd := maxf(d, 0.2)
	var o1 := 0.16 + (dd - 0.16) / 3.0
	var o2 := 0.16 + (dd - 0.16) / 1.5
	if isl:
		e = top
	var res := PackedFloat32Array([0.16, o1, o2, dd, apron_y(top, e, 0.16 / dd), apron_y(top, e, o1 / dd), apron_y(top, e, o2 / dd), e])
	if drape:
		for k in 3:
			res[4 + k] = maxf(res[4 + k], road_at(p.x + n.x * res[k], p.y + n.y * res[k]) + 0.012)
		var g := road_at(p.x + n.x * dd, p.y + n.y * dd)
		res[7] = maxf(top, g + 0.012) if isl else g - 0.012
	return res


func _refine(c: Dictionary, eng: PackedByteArray) -> void:
	## Zwischen zwei weit entfernten Querschnitten läuft der Streifen gerade durch. Wo das Gelände dort noch heraussteht,
	## kommen Querschnitte im Abstand von 0,5 m dazwischen, jeder liegt an seinen Knoten auf dem Gelände.
	if eng.count(1) == 0:
		return
	var p: PackedVector2Array = c["p"]
	var n: PackedVector2Array = c["n"]
	var y: PackedFloat32Array = c["y"]
	var h: PackedFloat32Array = c["h"]
	var d: PackedFloat32Array = c["d"]
	var e: PackedFloat32Array = c["e"]
	var isl: PackedByteArray = c["isl"]
	var teile := PackedInt32Array()              # je Abschnitt: in wie viele Stücke er geteilt wird
	teile.resize(p.size())
	teile.fill(1)
	var mehr := false
	var q0 := PackedFloat32Array()
	var q1 := PackedFloat32Array()               # Querschnitt am Ende des vorigen Abschnitts
	var q1_i := -1
	for i in p.size() - 1:
		if eng[i] == 0:
			continue
		var k := int(ceil(p[i].distance_to(p[i + 1]) / 0.5))
		q0 = q1 if q1_i == i else _profile(c, i)
		q1 = _profile(c, i + 1)
		q1_i = i + 1
		if not _pokes(p[i], p[i + 1], n[i], n[i + 1], q0, q1, maxi(k, 2), 0.03):
			continue
		q1_i = -1                                # die Tiefe ändert sich gleich
		for g: int in [i, i + 1]:
			if isl[g] == 0:
				d[g] = _end_at_crest(p[g], n[g], y[g] + h[g], d[g])
				e[g] = ground_at(p[g].x + n[g].x * d[g], p[g].y + n[g].y * d[g])
		if k > 1 and _pokes(p[i], p[i + 1], n[i], n[i + 1], _profile(c, i), _profile(c, i + 1), k, 0.03):
			teile[i] = k
			mehr = true
	if not mehr:
		return
	var neu := {"p": PackedVector2Array(), "n": PackedVector2Array(), "y": PackedFloat32Array(), "h": PackedFloat32Array(),
		"d": PackedFloat32Array(), "e": PackedFloat32Array(), "isl": PackedByteArray()}
	for i in p.size():
		var k := teile[i]
		for j in k:
			var g := i if j == 0 else i + 1
			var f := float(j) / float(k)
			var pp := p[i].lerp(p[g], f)
			var nn := n[i].lerp(n[g], f)
			var dd := lerpf(d[i], d[g], f)
			var fl := isl[i] if isl[g] > 0 else 0
			if j > 0 and fl == 0:
				dd = _end_at_crest(pp, nn, lerpf(y[i] + h[i], y[g] + h[g], f), dd)
			neu["p"].append(pp)
			neu["n"].append(nn)
			neu["y"].append(lerpf(y[i], y[g], f))
			neu["h"].append(lerpf(h[i], h[g], f))
			neu["d"].append(dd)
			neu["isl"].append(fl)
			neu["e"].append(e[i] if j == 0 else (lerpf(e[i], e[g], f) if fl > 0 else ground_at(pp.x + nn.x * dd, pp.y + nn.y * dd)))
	for key: String in neu:
		c[key] = neu[key]


static func _strip_y(top: float, y_end: float, d: float, o: float) -> float:
	## Höhe des gebauten Streifens im Abstand o: gerade zwischen den vier Knoten aus apron_profile, ohne deren Auflage aufs Gelände
	var dd := maxf(d, 0.2)
	var s := clampf((o - 0.16) / (dd - 0.16), 0.0, 1.0) * 3.0
	var k := mini(int(s), 2)
	var a := 0.16 + (dd - 0.16) * float(k) / 3.0
	var b := 0.16 + (dd - 0.16) * float(k + 1) / 3.0
	return lerpf(apron_y(top, y_end, a / dd), apron_y(top, y_end, b / dd), s - float(k))


func _end_at_crest(p: Vector2, n: Vector2, top: float, d: float) -> float:
	## Liegt vor der Hinterkante eine Kuppe, die über den Streifen steht, endet er schon auf ihr. Rückgabe: Tiefe
	for runde in 4:
		if d < 0.6:
			break
		var q := apron_profile(p, n, top, d, ground_at(p.x + n.x * d, p.y + n.y * d), false)
		var hoch := 0.05
		var wo := -1.0
		for s4 in 12:
			var s := s4 >> 2
			var w := 0.25 * float(s4 & 3)
			var o := lerpf(q[s], q[s + 1], w)
			var g := ground_at(p.x + n.x * o, p.y + n.y * o) - lerpf(q[4 + s], q[5 + s], w)
			if g > hoch and o > 0.4:
				hoch = g
				wo = o
		if wo < 0.0:
			break
		d = wo
	return d


const QUER := [Vector2(0, 0), Vector2(0, 0.5), Vector2(1, 0), Vector2(1, 0.5), Vector2(2, 0), Vector2(2, 0.3), Vector2(2, 0.55), Vector2(2, 0.8)]


func _pokes(p0: Vector2, p1: Vector2, n0: Vector2, n1: Vector2, q0: PackedFloat32Array, q1: PackedFloat32Array, k: int, tol: float) -> bool:
	## Steht das Gelände zwischen zwei Querschnitten über dem gerade durchlaufenden Streifen? Ausgeschrieben statt über
	## ground_at, die Prüfung läuft hunderttausendfach je Kachel
	var gw := grid_w
	var hts := heights
	var lim := float(gw) - 1.001
	var mitte := center - Vector2.ONE * (world_size * 0.5 - 0.5)
	p0 -= mitte
	p1 -= mitte
	var fk := 1.0 / float(k)
	for m: Vector2 in QUER:                      # Knoten und Punkte dazwischen quer zum Bord, hinten dichter
		var s := int(m.x)
		var q := p0 + n0 * lerpf(q0[s], q0[s + 1], m.y)
		var y := lerpf(q0[4 + s], q0[5 + s], m.y) + tol
		var dq := (p1 + n1 * lerpf(q1[s], q1[s + 1], m.y) - q) * fk
		var dy := (lerpf(q1[4 + s], q1[5 + s], m.y) + tol - y) * fk
		for j in range(1, k):
			q += dq
			y += dy
			var cx := clampf(q.x, 0.0, lim)
			var cz := clampf(q.y, 0.0, lim)
			var x := int(cx)
			var z := int(cz)
			cx -= x
			cz -= z
			x += z * gw
			if (hts[x] * (1.0 - cx) + hts[x + 1] * cx) * (1.0 - cz) + (hts[x + gw] * (1.0 - cx) + hts[x + gw + 1] * cx) * cz > y:
				return true
	return false


func _sink_strip(todo: PackedInt32Array) -> PackedInt32Array:
	## Gelände unter Bordstein und Streifen senken. Rückgabe: Abschnitte, durch die danach noch Gelände stehen könnte
	var gw := grid_w
	var ox := center.x - world_size * 0.5
	var oz := center.y - world_size * 0.5
	var gf := float(gw)
	var hts := heights                           # dieselben Daten, kein Abbild
	var eng := PackedInt32Array()
	var last := -1
	var p: PackedVector2Array
	var n: PackedVector2Array
	var y: PackedFloat32Array
	var h: PackedFloat32Array
	var d: PackedFloat32Array
	var e: PackedFloat32Array
	for ti in range(0, todo.size(), 2):
		var i := todo[ti + 1]
		if todo[ti] != last:
			last = todo[ti]
			var c: Dictionary = curbs[last]
			p = c["p"]
			n = c["n"]
			y = c["y"]
			h = c["h"]
			d = c["d"]
			e = c["e"]
		var p0 := p[i]
		var p1 := p[i + 1]
		var k := maxi(1, int(ceil(p0.distance_to(p1) / 0.7)))
		var fk := 1.0 / float(k)
		var ax := p0.x - ox
		var az := p0.y - oz
		var nx := n[i].x
		var nz := n[i].y
		var yy := y[i]
		var hh := h[i]
		var ye := e[i]
		var dd := d[i]
		var s_px := (p1.x - p0.x) * fk
		var s_pz := (p1.y - p0.y) * fk
		var s_nx := (n[i + 1].x - nx) * fk
		var s_nz := (n[i + 1].y - nz) * fk
		var s_y := (y[i + 1] - yy) * fk
		var s_h := (h[i + 1] - hh) * fk
		var s_e := (e[i + 1] - ye) * fk
		var s_d := (d[i + 1] - dd) * fk
		var hoch := false
		for j in k:
			var top := yy + hh
			var rise := ye - top
			# Mauer oder Böschung gleich hinter dem Streifen: Bis dorthin liegt das Gelände auf Fahrbahnhöhe. Sonst nur am
			# Bordstein, denn eine Senke bis an die Hinterkante zöge Gleise und Pflaster daneben mit hinunter
			var hx := ax + nx * (dd + 0.55)
			var hz := az + nz * (dd + 0.55)
			var steil := hx >= 0.0 and hz >= 0.0 and hx < gf and hz < gf and hts[int(hz) * gw + int(hx)] > ye + 0.1
			hoch = hoch or steil
			var lim := minf(dd + 0.1, 1.9)
			var inv := 1.0 / maxf(dd, 0.05)
			var o := 0.0
			while o < dd or o < lim:
				var wx := ax + nx * o
				var wz := az + nz * o
				if wx >= 0.0 and wz >= 0.0 and wx < gf and wz < gf:
					var cx := int(wx)
					var cz := int(wz)
					var idx := cz * gw + cx
					var hv := hts[idx]
					# Lage der Zellmitte quer zum Bord
					var oc := (float(cx) + 0.5 - ax) * nx + (float(cz) + 0.5 - az) * nz
					if o < lim and hv > yy and (steil or oc < 0.75):
						hv = yy
					if oc >= 0.0 and oc <= dd - 0.45:
						var f := clampf((oc * inv - 0.15) / 0.85, 0.0, 1.0)
						hv = minf(hv, top + rise * f * f * (3.0 - 2.0 * f) - 0.045)
					hts[idx] = hv
					if not hoch and o > 0.3 and (hv > ye or hv > top):
						var f2 := clampf((o * inv - 0.15) / 0.85, 0.0, 1.0)
						hoch = hv > top + rise * f2 * f2 * (3.0 - 2.0 * f2) + 0.02
				o += 0.36 if o == 0.0 else 0.64      # dicht hinter dem Stein beginnen, sonst fehlt dort die Gehweghöhe
			ax += s_px
			az += s_pz
			nx += s_nx
			nz += s_nz
			yy += s_y
			hh += s_h
			ye += s_e
			dd += s_d
		if hoch:
			eng.append(last)
			eng.append(i)
	return eng


func _lift_strip(todo: PackedInt32Array, col: PackedFloat32Array, surf: PackedFloat32Array, cs: PackedFloat32Array) -> Array:
	## Oberfläche des fertigen Streifens in das Raster für height_at (surf) und für die Kollision (cs) eintragen, col wird hier
	## nur gelesen. Rückgabe: belegte Punkte beider Raster
	var gw := grid_w
	var ox := center.x - world_size * 0.5
	var oz := center.y - world_size * 0.5
	var gf := float(gw)
	var cw := gw + 1
	var has_col := cs.size() == cw * cw
	var hit := PackedInt32Array()
	var hit_c := PackedInt32Array()
	var last := -1
	var p: PackedVector2Array
	var n: PackedVector2Array
	var y: PackedFloat32Array
	var h: PackedFloat32Array
	var d: PackedFloat32Array
	var e: PackedFloat32Array
	for ti in range(0, todo.size(), 2):
		var i := todo[ti + 1]
		if todo[ti] != last:
			last = todo[ti]
			var c: Dictionary = curbs[last]
			p = c["p"]
			n = c["n"]
			y = c["y"]
			h = c["h"]
			d = c["d"]
			e = c["e"]
		var p0 := p[i]
		var p1 := p[i + 1]
		var k := maxi(1, int(ceil(p0.distance_to(p1) / 0.7)))
		var fk := 1.0 / float(k)
		var ax := p0.x - ox
		var az := p0.y - oz
		var nx := n[i].x
		var nz := n[i].y
		var yy := y[i]
		var hh := h[i]
		var ye := e[i]
		var dd := d[i]
		var s_px := (p1.x - p0.x) * fk
		var s_pz := (p1.y - p0.y) * fk
		var s_nx := (n[i + 1].x - nx) * fk
		var s_nz := (n[i + 1].y - nz) * fk
		var s_y := (y[i + 1] - yy) * fk
		var s_h := (h[i + 1] - hh) * fk
		var s_e := (e[i + 1] - ye) * fk
		var s_d := (d[i + 1] - dd) * fk
		for j in k:
			var top := yy + hh
			var rise := ye - top
			var inv := 1.0 / maxf(dd, 0.05)
			# Die Kollision steigt schon vor der Kante an, der Streifen beginnt dahinter. Ohne Gehweg dahinter kein Anstieg
			var o := -0.28 if dd > 0.36 else INF
			while o < dd:
				var wx := ax + nx * o
				var wz := az + nz * o
				if wx >= 0.0 and wz >= 0.0 and wx < gf and wz < gf:
					if o > 0.0:
						var idx := int(wz) * gw + int(wx)
						var f2 := clampf((o * inv - 0.15) / 0.85, 0.0, 1.0)
						var ys := top + rise * f2 * f2 * (3.0 - 2.0 * f2)
						var sv := surf[idx]
						if ys + 1000.0 > sv:
							if sv == 0.0:
								hit.append(idx)
							surf[idx] = ys + 1000.0
					if has_col:
						var kx := int(wx + 0.5)
						var kz := int(wz + 0.5)
						# Lage des Punkts selbst quer zum Bord, er liegt bis 70 cm neben der Probe
						var oc := (float(kx) - ax) * nx + (float(kz) - az) * nz
						if oc > -BORD_VOR and oc < dd + 0.1:
							var ci := kz * cw + kx
							var f3 := clampf((oc * inv - 0.15) / 0.85, 0.0, 1.0)
							var ziel := top + rise * f3 * f3 * (3.0 - 2.0 * f3)
							if oc < BORD_NACH:
								ziel = (yy if oc >= 0.0 else col[ci]) + (ziel - yy) * (oc + BORD_VOR) / (BORD_VOR + BORD_NACH)
							if ziel + 1000.0 > cs[ci]:
								if cs[ci] == 0.0:
									hit_c.append(ci)
								cs[ci] = ziel + 1000.0
				o += 0.64
			ax += s_px
			az += s_pz
			nx += s_nx
			nz += s_nz
			yy += s_y
			hh += s_h
			ye += s_e
			dd += s_d
	return [hit, hit_c]


func _clear_walk(c: Dictionary, i: int, col: PackedFloat32Array, reihen: int, nur_suchen: bool = false) -> int:
	## Steht hinter dem Gehwegstreifen eine Mauer oder Böschung, steigt das Gelände zwischen dem letzten tiefen und dem
	## ersten hohen Rasterpunkt schräg durch den Streifen. Punkte unter dem Streifen werden gesenkt; liegt der hohe Punkt
	## dahinter, endet der Streifen vor dem Anstieg. Rückgabe: 1, wenn der Streifen gekürzt wurde.
	## reihen: je Querschnitt ein Bit, nur die gesetzten werden bearbeitet (ab dem 62. teilen sie sich eines). nur_suchen: nichts
	## ändern und die Querschnitte zurückgeben, an denen Gelände durch den Streifen steht. Das darf gleichzeitig laufen.
	## An abfallendem Gelände wird nur gesenkt. Ein kürzerer Streifen fiele dort auf das schon gesenkte Gelände steiler ab, das
	## müsste wieder nachrücken, und nach einigen Runden bliebe ein nackter Bordstein vor einer Stufe übrig.
	var gw := grid_w
	var ox := center.x - world_size * 0.5
	var oz := center.y - world_size * 0.5
	var p0: Vector2 = c["p"][i]
	var p1: Vector2 = c["p"][i + 1]
	var n0: Vector2 = c["n"][i]
	var n1: Vector2 = c["n"][i + 1]
	var d0: float = c["d"][i]
	var d1: float = c["d"][i + 1]
	var t0: float = c["y"][i] + c["h"][i]
	var t1: float = c["y"][i + 1] + c["h"][i + 1]
	var e0: float = c["e"][i]
	var e1: float = c["e"][i + 1]
	var k := maxi(1, int(ceil(p0.distance_to(p1) / 0.6)))
	var kurz := 1.0                              # Anteil der Tiefe, der frei bleibt
	var half := world_size * 0.5
	var rand := gw - 1.001
	var offen := 0
	for j in k + 1:
		if reihen >> mini(j, 62) & 1 == 0:
			continue
		var f := float(j) / float(k)
		var p := p0.lerp(p1, f)
		var n := n0.lerp(n1, f)
		var d := lerpf(d0, d1, f)
		var top := lerpf(t0, t1, f)
		var ye := lerpf(e0, e1, f)
		# Hier laufen je Kachel einige Hunderttausend Proben nacheinander. Darum stehen _strip_y und ground_at ausgeschrieben da
		var dd := maxf(d, 0.2)
		var ya := apron_y(top, ye, 0.16 / dd)
		var yb := apron_y(top, ye, (0.16 + (dd - 0.16) * 1.0 / 3.0) / dd)
		var yc := apron_y(top, ye, (0.16 + (dd - 0.16) * 2.0 / 3.0) / dd)
		var yd := apron_y(top, ye, (0.16 + (dd - 0.16) * 3.0 / 3.0) / dd)
		var o := 0.3
		while o < d * kurz:
			var x := p.x + n.x * o
			var z := p.y + n.y * o
			var s := clampf((o - 0.16) / (dd - 0.16), 0.0, 1.0) * 3.0
			var y := lerpf(ya, yb, s) if s < 1.0 else (lerpf(yb, yc, s - 1.0) if s < 2.0 else lerpf(yc, yd, s - 2.0))
			var fx := clampf(x - center.x + half - 0.5, 0.0, rand)
			var fz := clampf(z - center.y + half - 0.5, 0.0, rand)
			var gi := int(fz) * gw + int(fx)
			fx -= int(fx)
			fz -= int(fz)
			if (heights[gi] * (1.0 - fx) + heights[gi + 1] * fx) * (1.0 - fz) + (heights[gi + gw] * (1.0 - fx) + heights[gi + gw + 1] * fx) * fz > y + 0.02:
				if nur_suchen:
					offen |= 1 << mini(j, 62)
					break
				var tiefer := 0.045
				var g := 0.0
				var cx := clampi(int(x - ox - 0.5), 0, gw - 2)
				var cz := clampi(int(z - oz - 0.5), 0, gw - 2)
				for mal in 3:
					for q in 4:
						var gx := cx + (q & 1)
						var gz := cz + (q >> 1)
						var oc := (float(gx) + 0.5 + ox - p.x) * n.x + (float(gz) + 0.5 + oz - p.y) * n.y
						if oc < d + 0.1:
							_cap_at(heights, gw, gx, gz, _strip_y(top, ye, d, oc) - tiefer)
						# Kollision: Rasterpunkte liegen auf den Ecken; sie folgt der Oberfläche des Streifens
						gx = int(x - ox) + (q & 1)
						gz = int(z - oz) + (q >> 1)
						oc = (float(gx) + ox - p.x) * n.x + (float(gz) + oz - p.y) * n.y
						if oc < d + 0.1:
							_cap_at(col, gw + 1, gx, gz, _strip_y(top, ye, d, oc))
					g = ground_at(x, z)
					if g <= y + 0.02 or ye > top - 0.05:
						break
					tiefer += g - y
				if g > y + 0.02:
					kurz = minf(kurz, maxf(o - 0.3, 0.15) / d)
					break
			o += 0.3
	if nur_suchen:
		return offen
	if kurz >= 1.0:
		return 0
	c["d"][i] = minf(c["d"][i], d0 * kurz)
	c["d"][i + 1] = minf(c["d"][i + 1], d1 * kurz)
	c["isl"][i] = 0
	c["isl"][i + 1] = 0
	return 1


func _build_collision(col: PackedFloat32Array) -> void:
	# Kollision: 4x4 Felder (je 500 m), damit Jolt sie einzeln und über mehrere Frames aufbaut
	var W := grid_w + 1
	if col.size() == W * W:
		var P := 4
		var S := (W - 1) / P          # Meter je Feld
		for pj in P:
			for pi in P:
				var data := PackedFloat32Array()
				for r in S + 1:
					var src := (pj * S + r) * W + pi * S
					data.append_array(col.slice(src, src + S + 1))
				var sh := HeightMapShape3D.new()
				sh.map_width = S + 1
				sh.map_depth = S + 1
				sh.map_data = data
				var bd := StaticBody3D.new()
				bd.name = "TerrainBody_%d_%d" % [pi, pj]
				bd.collision_layer = 1
				bd.position = Vector3(center.x - world_size * 0.5 + (pi + 0.5) * S, 0.0, center.y - world_size * 0.5 + (pj + 0.5) * S)
				var cs2 := CollisionShape3D.new()
				cs2.shape = sh
				bd.add_child(cs2)
				add_child(bd)
				Ladetakt.menge(Ladetakt.JE_BILD)       # Jolt rechnet beim Setzen zweimal die Hülle aller Punkte, auf dem Hauptfaden: 16 Felder am Stück 26 ms
	else:
		var body := StaticBody3D.new()
		body.name = "TerrainBody"
		body.collision_layer = 1
		var shape := HeightMapShape3D.new()
		shape.map_width = grid_w
		shape.map_depth = grid_w
		shape.map_data = heights
		body.position = Vector3(center.x, 0.0, center.y)
		var cs := CollisionShape3D.new()
		cs.shape = shape
		body.add_child(cs)
		add_child(body)


func _make_cover(_s0: Image, _s1: Image) -> void:
	## Bewuchsbild kommt fertig aus der Pipeline (tools/make_cover.py / vegetation.py): cover.png 1000² RGB
	var p := data_dir + "cover.png"
	if FileAccess.file_exists(p):
		cover = Image.load_from_file(p)


const BAKED := {"s1": "tex_splat1.res", "s2": "tex_splat2.res", "ortho": "tex_ortho.res"}


static func prepare_images(dir: String) -> Dictionary:
	## Splat1/Splat2/Luftbild laden und BC-komprimieren (nur mit Editor-Binary möglich, sonst unkomprimiert).
	# Speicher je Kachel (früher ~320 MB unkomprimiert): CPU-Komprimierung im Kachel-Thread. BC7 (BPTC) rechnet
	# Godot auf der GPU (Betsy) und blockierte dabei das Bild (Ruckler 120–330 ms je Splat) -> nicht verwenden.
	# splat0 (Straße/Gehweg/Pflaster, scharfe Kanten) bleibt unkomprimiert; splat1 BC3 (Alpha = Wassermaske; ein
	# Zwischenwert erzwingt BC3, sonst wählt Godot bei 0/255-Alpha BC1 mit Transparenz und löscht die Gewichte);
	# splat2 nutzt Alpha nicht -> RGB/BC1. Luftbild BC1.
	var s1 := Image.load_from_file(dir + "splat1.png")
	var s2 := Image.load_from_file(dir + "splat2.png")
	var ortho := Image.load_from_file(dir + "ortho.jpg")
	var c1 := s1.get_pixel(0, 0)
	s1.set_pixel(0, 0, Color(c1.r, c1.g, c1.b, maxf(c1.a, 1.0 / 255.0) if c1.a < 0.5 else 254.0 / 255.0))
	s1.generate_mipmaps()
	s1.compress(Image.COMPRESS_S3TC, Image.COMPRESS_SOURCE_GENERIC)
	s2.convert(Image.FORMAT_RGB8)
	s2.generate_mipmaps()
	s2.compress(Image.COMPRESS_S3TC, Image.COMPRESS_SOURCE_GENERIC)
	ortho.generate_mipmaps()
	ortho.compress(Image.COMPRESS_S3TC, Image.COMPRESS_SOURCE_SRGB)
	return {"s1": s1, "s2": s2, "ortho": ortho}


static func load_baked(dir: String) -> Dictionary:
	## Vorgebackene Kacheltexturen (nur, wenn nicht älter als die Quellbilder, falls diese daneben liegen)
	var res := {}
	var srcs := {"s1": "splat1.png", "s2": "splat2.png", "ortho": "ortho.jpg"}
	for k in BAKED:
		var p: String = dir + String(BAKED[k])
		if not FileAccess.file_exists(p):
			return {}
		var sp: String = dir + String(srcs[k])
		if FileAccess.file_exists(sp) and FileAccess.get_modified_time(sp) > FileAccess.get_modified_time(p):
			return {}
		var im = ResourceLoader.load(p, "Image", ResourceLoader.CACHE_MODE_IGNORE)
		if not (im is Image) or (im as Image).is_empty():
			return {}
		res[k] = im
	return res


func cover_at(x: float, z: float) -> Color:
	## Bewuchs an Spielkoordinate (R Wiese, G Wald, B frei)
	if cover == null:
		return Color(0, 0, 0)
	var half := world_size * 0.5
	var px := clampi(int((x - center.x + half) * 0.5), 0, 999)
	var py := clampi(int((z - center.y + half) * 0.5), 0, 999)
	return cover.get_pixel(px, py)


const TUNNEL_CUT := """	if (has_tunnel) {
		// Gelände im Lichtraum der Tunnelröhre ausblenden (Portalöffnung, flache Abschnitte unter dem Kastendach)
		vec2 tv = texture(tunnel_tex, huv).rg;
		if (tv.g > 0.5 && wpos.y < tv.r + 4.9 && wpos.y > tv.r - 3.0) {
			discard;
		}
	}
"""
static var _tun_shader: Shader = null


func set_tunnel_mask(img: Image) -> void:
	## Tunnelband (scripts/tunnels.gd): der Shader blendet Gelände im Lichtraum der Röhre aus. Nur Kacheln mit
	## Tunnel bekommen die Variante mit discard (discard kostet ~0,7 ms GPU, wenn er im Shader aller Kacheln steht).
	if _tun_shader == null:
		var code: String = material.shader.code
		_tun_shader = WERKSTOFF_VORRAT.eigener(code.replace("\t//@TUNNEL_CUT\n", TUNNEL_CUT))
	var vals := {}
	for u in RenderUtil.uniformnamen(material.shader.code):         # nicht get_shader_uniform_list(): Die Abfrage wartet im Kachelfaden auf den Hauptfaden
		vals[u] = material.get_shader_parameter(u)
	material.shader = _tun_shader
	for k in vals:
		if vals[k] != null:
			material.set_shader_parameter(k, vals[k])
	material.set_shader_parameter("tunnel_tex", ImageTexture.create_from_image(img))
	material.set_shader_parameter("has_tunnel", true)


func ground_at(x: float, z: float) -> float:
	## Geländehöhe ohne Gehwegstreifen (Fahrbahn, Markierungen, Schienen), bilinear aus dem Raster.
	var half := world_size * 0.5
	var c := clampf(x - center.x + half - 0.5, 0.0, grid_w - 1.001)
	var r := clampf(z - center.y + half - 0.5, 0.0, grid_w - 1.001)
	var c0 := int(c)
	var r0 := int(r)
	var fc := c - c0
	var fr := r - r0
	var i := r0 * grid_w + c0
	var top := heights[i] * (1.0 - fc) + heights[i + 1] * fc
	var bot := heights[i + grid_w] * (1.0 - fc) + heights[i + grid_w + 1] * fc
	return top * (1.0 - fr) + bot * fr


func road_at(x: float, z: float) -> float:
	## wie ground_at, auf kurzen Brücken die Straße statt des Bachbetts darunter
	if over.is_empty():
		return ground_at(x, z)
	var half := world_size * 0.5
	var c := clampf(x - center.x + half - 0.5, 0.0, grid_w - 1.001)
	var r := clampf(z - center.y + half - 0.5, 0.0, grid_w - 1.001)
	var i := int(r) * grid_w + int(c)
	if not (over.has(i) or over.has(i + 1) or over.has(i + grid_w) or over.has(i + grid_w + 1)):
		return ground_at(x, z)
	var fc := c - int(c)
	var top := lerpf(over.get(i, heights[i]), over.get(i + 1, heights[i + 1]), fc)
	var bot := lerpf(over.get(i + grid_w, heights[i + grid_w]), over.get(i + grid_w + 1, heights[i + grid_w + 1]), fc)
	return lerpf(top, bot, r - int(r))


func height_at(x: float, z: float, road := true) -> float:
	## Sichtbare Oberfläche an Spielkoordinaten: Gelände, auf Gehwegen am Bordstein der angehobene Streifen.
	## road = false: Boden unter kurzen Brücken statt der Straße darauf (Ufer, Pfeiler)
	if _lift.is_empty() and over.is_empty():
		return ground_at(x, z)
	var half := world_size * 0.5
	var c := clampf(x - center.x + half - 0.5, 0.0, grid_w - 1.001)
	var r := clampf(z - center.y + half - 0.5, 0.0, grid_w - 1.001)
	var c0 := int(c)
	var r0 := int(r)
	var fc := c - c0
	var fr := r - r0
	var i := r0 * grid_w + c0
	var near := i + (1 if fc > 0.5 else 0) + (grid_w if fr > 0.5 else 0)
	# neben dem Deck zählt die Böschung, sonst stünden Gras und Mauern in der Luft
	road = road and not on_deck.is_empty() and on_deck.has(int((z - center.y + half) * 4.0) * grid_w * 4 + int((x - center.x + half) * 4.0))
	var ln := 0 if _lift.is_empty() else _lift[near]
	if ln == 0:
		return road_at(x, z) if road else ground_at(x, z)
	# Nachbarpunkte ohne Streifen (Fahrbahn) nicht einmischen, sonst sinkt die Fläche zum Bordstein hin ab
	var i01 := i + 1
	var i10 := i + grid_w
	var i11 := i10 + 1
	var h00 := heights[i]
	var h01 := heights[i01]
	var h10 := heights[i10]
	var h11 := heights[i11]
	var hn := heights[near]
	if road:
		h00 = over.get(i, h00)
		h01 = over.get(i01, h01)
		h10 = over.get(i10, h10)
		h11 = over.get(i11, h11)
		hn = over.get(near, hn)
	hn += ln * LQ
	h00 = h00 + _lift[i] * LQ if _lift[i] > 0 else maxf(h00, hn)
	h01 = h01 + _lift[i01] * LQ if _lift[i01] > 0 else maxf(h01, hn)
	h10 = h10 + _lift[i10] * LQ if _lift[i10] > 0 else maxf(h10, hn)
	h11 = h11 + _lift[i11] * LQ if _lift[i11] > 0 else maxf(h11, hn)
	var top := h00 * (1.0 - fc) + h01 * fc
	var bot := h10 * (1.0 - fc) + h11 * fc
	return top * (1.0 - fr) + bot * fr


# --- Bodenmaterialien ------------------------------------------------------------------------------------
# assets/textures/ground/<schicht>: albedo, normal, rh (Rauheit + Höhe), erzeugt von tools/make_ground_textures.py.
# Reihenfolge = Schichtnummern im Shader (shaders/terrain.gdshader), Zahl = Kachelgröße in m.
const LAYERS := [["asphalt_a", 2.2], ["asphalt_b", 1.6], ["slabs_granite", 4.0], ["setts_large", 1.75], ["setts_fan", 5.4],
	["gravel", 1.9], ["grass", 2.0], ["grass_wild", 1.7], ["forest_floor", 1.7], ["mud_bank", 2.0], ["slabs_concrete", 2.0],
	["sandstone", 2.5], ["mosaic", 3.4], ["damage", 8.0], ["granite", 1.0]]
const GROUND_DIR := "assets/textures/ground/"
const GROUND_VER := 2
static var _detail := 2          # 0 niedrig, 1 mittel, 2 hoch (Parallaxe, feine Schäden)


static func _ground_size() -> int:
	return 2048 if _quality() >= 2 else 1024


static func _quality() -> int:
	var ml := Engine.get_main_loop()
	if ml is SceneTree and (ml as SceneTree).current_scene != null:
		var em = (ml as SceneTree).current_scene.get("env_mgr")
		if em != null:
			return int(em.quality)
	return 2


static func ground_image(layer: String, kind: String, size: int, bake_dir := "") -> Image:
	## Komprimiertes Bild mit Mipmaps; Zwischenspeicher wie TexLib.image (neuere Quelldatei erzeugt es neu),
	## im exportierten Spiel vorgebacken unter res://texcache (bake_ground).
	var src := "res://" + GROUND_DIR + layer + "/" + kind + ".jpg"
	var fname := "ground_%s_%s_%d_v%d.res" % [layer, kind, size, GROUND_VER]
	if bake_dir == "" and ResourceLoader.exists(TexLib.BAKED_DIR + fname):
		var bim = ResourceLoader.load(TexLib.BAKED_DIR + fname, "Image", ResourceLoader.CACHE_MODE_IGNORE)
		if bim is Image and not (bim as Image).is_empty():
			return bim
	var cp := (bake_dir if bake_dir != "" else TexLib.CACHE_DIR) + fname
	if bake_dir == "" and FileAccess.file_exists(cp) and (not FileAccess.file_exists(src) or FileAccess.get_modified_time(cp) >= FileAccess.get_modified_time(src)):
		var im = ResourceLoader.load(cp, "Image", ResourceLoader.CACHE_MODE_IGNORE)
		if im is Image and not (im as Image).is_empty():
			return im
	var img := Image.new()
	if not FileAccess.file_exists(src) or img.load(src) != OK:
		push_warning("Bodentextur fehlt: " + src)
		img = Image.create_empty(size, size, false, Image.FORMAT_RGB8)
		img.fill(Color(0.5, 0.5, 1.0) if kind == "normal" else (Color(0.35, 0.35, 0.35) if kind == "albedo" else Color(0.85, 0.5, 0.0)))
	img.convert(Image.FORMAT_RG8 if kind == "rh" else Image.FORMAT_RGBA8)
	if img.get_width() != size or img.get_height() != size:
		img.resize(size, size, Image.INTERPOLATE_LANCZOS)
	img.generate_mipmaps(kind == "normal")
	var srcs := {"albedo": Image.COMPRESS_SOURCE_SRGB, "normal": Image.COMPRESS_SOURCE_NORMAL, "rh": Image.COMPRESS_SOURCE_GENERIC}
	img.compress(Image.COMPRESS_S3TC, srcs[kind])               # BC1, BC5 (XY), BC5 (Rauheit, Höhe)
	DirAccess.make_dir_recursive_absolute(cp.get_base_dir())
	ResourceSaver.save(img, cp, ResourceSaver.FLAG_COMPRESS)
	return img


static func ground_arrays(size: int) -> Dictionary:
	var res := {}
	for kind: String in ["albedo", "normal", "rh"]:
		var imgs: Array[Image] = []
		for l in LAYERS:
			imgs.append(ground_image(String(l[0]), kind, size))
		var ta := Texture2DArray.new()
		ta.create_from_images(imgs)
		res[kind] = ta
	var tiles := PackedFloat32Array()
	for l in LAYERS:
		tiles.append(float(l[1]))
	tiles.resize(16)
	res["tiles"] = tiles
	return res


static func bake_ground(dir: String) -> int:
	## Vorbacken für das exportierte Spiel (scripts/dev/bake_textures.gd --texcache)
	var n := 0
	for l in LAYERS:
		for kind: String in ["albedo", "normal", "rh"]:
			for size: int in [1024, 2048]:
				ground_image(String(l[0]), kind, size, dir)
				n += 1
	return n


var _qt := 0.0


func _process(delta: float) -> void:
	## Grafikstufe an den Bodenshader weitergeben (kann im Spiel umgeschaltet werden)
	_qt -= delta
	if _qt > 0.0:
		return
	_qt = 1.0
	_detail = _quality()
	if material != null and int(material.get_shader_parameter("detail")) != _detail:
		material.set_shader_parameter("detail", _detail)


func _grid(n: int, senkung := 0.0) -> ArrayMesh:
	## COLOR.b = Senkung in Metern (shaders/terrain.gdshader); im gewöhnlichen Gelände hat der Kanal sonst keine Bedeutung
	var step := CHUNK / n
	var verts := PackedVector3Array()
	var norms := PackedVector3Array()
	var cols := PackedColorArray()
	var idx := PackedInt32Array()
	for j in n + 1:
		for i in n + 1:
			verts.append(Vector3(i * step, 0.0, j * step))
			norms.append(Vector3.UP)
			cols.append(Color(0, 0, senkung, 1))
	var w := n + 1
	for j in n:
		for i in n:
			var a := j * w + i
			var b := a + 1
			var c := a + w
			var d := c + 1
			idx.append_array([a, b, c, b, d, c])
	# Schürzen gegen Risse zwischen Detailstufen
	var edges: Array = []
	for i in n:
		edges.append([i, i + 1])                          # Nord
		edges.append([n * w + i + 1, n * w + i])          # Süd
		edges.append([(i + 1) * w, i * w])                # West
		edges.append([i * w + n, (i + 1) * w + n])        # Ost
	for e in edges:
		var v0: Vector3 = verts[e[0]]
		var v1: Vector3 = verts[e[1]]
		var k := verts.size()
		verts.append(v0)
		norms.append(Vector3.UP)
		cols.append(Color(1, 0, senkung, 1))
		verts.append(v1)
		norms.append(Vector3.UP)
		cols.append(Color(1, 0, senkung, 1))
		idx.append_array([e[0], e[1], k, e[1], k + 1, k])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = verts
	arr[Mesh.ARRAY_NORMAL] = norms
	arr[Mesh.ARRAY_COLOR] = cols
	arr[Mesh.ARRAY_INDEX] = idx
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	Ladetakt.netz(arr)
	mesh.custom_aabb = AABB(Vector3(0, -60, 0), Vector3(CHUNK, 200, CHUNK))
	return mesh


func contains(x: float, z: float) -> bool:
	var h := world_size * 0.5
	return absf(x - center.x) < h and absf(z - center.y) < h
