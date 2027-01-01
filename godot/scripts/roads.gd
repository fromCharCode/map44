class_name Roads
extends Node3D
## Fahrbahnmarkierungen, Zebrastreifen, Brücken und Gleise.

const CELL := 250.0

var terrain: Terrain
var city: Dictionary
var index: RoadIndex
var mark_mat: ShaderMaterial
var rail_mat: ShaderMaterial
var wear_mat: ShaderMaterial
var deck_mat: StandardMaterial3D
var stone_mat: StandardMaterial3D
var concrete_mat: StandardMaterial3D
var concrete_dark_mat: StandardMaterial3D
var junctions: Dictionary = {}
var _gen_piers := true
var _slab_rails: Array = []      # Geländer der OSM-Plattenbrücken (gleiche Darstellung wie bridge_rails)

# Sammler je Zelle
var _mk: Dictionary = {}
var _rl: Dictionary = {}
var _wr: Dictionary = {}         # Fahrspuren (Reifenabrieb, Öl)
var _sleepers: Dictionary = {}   # Zelle -> Array[Transform3D]
var _plates: BridgePlates        # Brückenplatten, auf denen Striche und Schienen aufliegen


func build(t: Terrain, c: Dictionary, idx: RoadIndex) -> void:
	terrain = t
	city = c
	index = idx
	terrain.raise_decks(c)           # Brücken (bruecken): verschiebt kurze Decks samt Geländer, deshalb vor dem Einpassen
	city = Terrain.ShortDecks.street(c, terrain.short_decks)     # auf kurzen Brücken gelten die Regeln der gewöhnlichen Straße
	# Geländer an die Decks anpassen braucht nur die Kartendaten, das kann neben dem Gelände laufen
	var fit: Array = []
	var fit_job := Terrain.Parallel.start(1, func build_1(_k: int) -> void: fit.append(BridgeCache.rails(terrain.data_dir.trim_suffix("/").get_file(), _fit_inputs(), _fit_rails.bind(city.get("bridge_rails", [])))))
	terrain.set_roads(c)             # Bordsteinlinien und angepasstes Gelände vor allem, was auf der Straße liegt
	# Autobahn: berichtigte Achsen und Aufteilung, danach stimmt auch der Straßenindex wieder
	var bahn := Autobahn.laden(self, terrain, [c] if is_same(c, city) else [c, city])
	if bahn != null:
		index.cells.clear()
		index.build(c["roads"])
	Terrain.trace("")
	_materials()
	_find_junctions()
	_near_junction(0.0, 0.0, 0.0)    # legt das Kreuzungsraster an, danach wird es nur noch gelesen
	Terrain.trace("material")
	_plates = BridgePlates.new(city.get("bridge_meshes", []))         # danach nur noch gelesen
	# Markierungen, Gleise und Straßenbett sammeln nur Punkte in eigene Listen: Das läuft neben dem Bau der Brücken her.
	# Netze und Körper legt danach allein dieser Thread an.
	var bed := {}
	var teile := Terrain.Parallel.start(3 if bahn == null else 4, func build_2(k: int) -> void:
		if k == 3:
			bahn.sammeln()
		elif k == 0:
			_find_halts()
			for r in city["roads"]:
				_markings(r)
			_crossings()
			_stop_lines()
		elif k == 1:
			for rl in city["rails"]:
				_rail(rl)
		else:
			_street_bed(terrain.curbs if bahn == null else _bahn_borde, bed))
	_bridges(fit, fit_job)
	Terrain.trace("brücken")
	Terrain.Parallel.wait(teile)
	Terrain.trace("warten_auf_straßen")
	_flush(_wr, wear_mat, 130.0)
	_flush(_mk, mark_mat, 230.0)
	if not _gr.is_empty():
		var gm := StandardMaterial3D.new()
		gm.albedo_color = Color(0.62, 0.64, 0.66)
		gm.metallic = 0.75
		gm.roughness = 0.42
		gm.cull_mode = BaseMaterial3D.CULL_DISABLED
		_flush3d(_gr, gm, 420.0, true)
	if not _gp.is_empty():
		var pm := StandardMaterial3D.new()
		pm.albedo_color = Color(0.93, 0.93, 0.91)
		pm.roughness = 0.6
		_flush3d(_gp, pm, 260.0, false)
	if bahn != null:
		bahn.fertig()
	_flush(_rl, rail_mat, 260.0)
	_flush_sleepers()
	_flush_bed(bed)
	Terrain.trace("netze")
	# terrain.mask bleibt noch stehen: Mauern, Bäume, Baumscheiben und Straßenleben fragen danach, tile.gd gibt sie frei
	terrain.belag = null
	# Baupuffer freigeben: Nach dem Bau liest sie niemand mehr, sie blieben sonst, solange die Kachel steht (rund 30 MB je Kachel)
	for d: Dictionary in [_mk, _rl, _wr, _gr, _gp, _jgrid]:
		d.clear()
	_halts.clear()
	_slab_rails.clear()
	_plates = null


var _bahn_borde: Array = []      # Bordlinien ohne die Stücke auf der Autobahndecke (autobahn.gd)
var _bahn_gel_weg: Array = []    # Geländer der Karte, die an der Autobahn entfallen: [x, z, x, z, Höhe]
var _bahn_platten := {}           # Brücken aus city["bridges"], deren Platte autobahn.gd baut
var _bahn_gelaender: Array = []   # Geländer dazu, Format wie _slab_rails


func _bridges(fit: Array, fit_job: int) -> void:
	for b in city["bridges"]:
		if not _bahn_platten.has(int(b["id"])):         # Autobahnbrücken baut autobahn.gd unter ihrer Decke
			_bridge(b)
	_slab_rails.append_array(_bahn_gelaender)
	Terrain.trace("brücken_platten")
	var arches: Dictionary = city.get("bridge_arches", {})
	var stone_parts := {}
	for pid in arches.get("lod2", []):
		stone_parts[String(pid)] = true
	for bm in city.get("bridge_meshes", []):
		_lod2_bridge(bm, stone_parts.has(String(bm.get("id", ""))))
	for d in terrain.short_decks:
		_static_faces(d.build(self, terrain), "kurzdeck")
	Terrain.trace("brücken_lod2")
	var slab_ids := {}
	for b in city["bridges"]:
		slab_ids[int(b["id"])] = true
	for wid in arches.get("ways", []):
		slab_ids[int(wid)] = true                  # recherchierte Brücken: Pfeiler kommen aus bridge_arches/Modell
	# Standardpfeiler: aus der Pipeline (bridge_arches.py "gpiers", nie auf Straßen/Gleisen darunter); alte Daten: hier
	_gen_piers = not arches.has("gpiers")
	for r in city["roads"]:
		if _gen_piers and r["bridge"] and not slab_ids.has(int(r["id"])):    # JSON-Zahlen sind float -> int vergleichen
			_piers(r["pts"], float(r["width"]) + 2.0, 1.0, "road:%d" % int(r["id"]))
	Terrain.trace("standardpfeiler")
	Terrain.Parallel.wait(fit_job)
	var fitted: Array = fit[0]
	if not _bahn_gel_weg.is_empty():
		# Das Einpassen läuft neben dem Laden der Autobahn und kennt deren Wegfall nicht
		fitted = fitted.filter(func(g: Array) -> bool:
			var m := Vector2(float(g[0]) + float(g[2]), float(g[1]) + float(g[3])) * 0.5
			return not _bahn_gel_weg.any(func(p: Array) -> bool:
				return absf(float(g[4]) - float(p[4])) < 2.0 and m.distance_to(Geometry2D.get_closest_point_to_segment(m, Vector2(p[0], p[1]), Vector2(p[2], p[3]))) < 1.0))
	Terrain.trace("geländer_einpassen")
	_bridge_rails(fitted + _slab_rails)
	Terrain.trace("geländer")
	_bridge_arches(city.get("bridge_arches", {}))
	Terrain.trace("bögen")


func _materials() -> void:
	# Markierung, Schienen und Fahrspuren lesen dieselben Bodentexturen wie das Gelände: Splitt und Nässe laufen durch
	mark_mat = _ground_mat("res://shaders/road_marks.gdshader")
	mark_mat.render_priority = 1
	rail_mat = _ground_mat("res://shaders/rail.gdshader")
	wear_mat = _ground_mat("res://shaders/road_wear.gdshader")
	deck_mat = _tri_mat("asphalt_worn", 4.0, 1.1)
	stone_mat = _tri_mat("sandstone", 2.0, 1.0)
	concrete_mat = _tri_mat("concrete", 2.0, 1.1)
	concrete_dark_mat = _tri_mat("concrete", 2.0, 0.6)


func _ground_mat(path: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load(path)
	for k: String in ["albedo_arr", "normal_arr", "rh_arr", "noise_tex"]:
		m.set_shader_parameter(k, terrain.material.get_shader_parameter(k))
	return m


func _tri_mat(name: String, _tile: float, boost: float) -> StandardMaterial3D:
	return TexLib.tri_material(name, boost)     # gemeinsam für alle Kacheln (komprimiert, einmal geladen)


func _find_junctions() -> void:
	var cnt := {}
	for e in city["graph"]["edges"]:
		cnt[e["a"]] = cnt.get(e["a"], 0) + 1
		cnt[e["b"]] = cnt.get(e["b"], 0) + 1
	for n in city["graph"]["nodes"]:
		if cnt.get(n["id"], 0) >= 3:
			junctions[n["id"]] = Vector2(n["pos"][0], n["pos"][2])


var _jgrid := {}                 # Rasterzelle (16 m) -> Kreuzungspunkte


func _near_junction(x: float, z: float, rad: float) -> bool:
	## Raster statt Schleife über alle Kreuzungen (vorher ~80 Mio. Vergleiche je Kachel, 4–5 s)
	if _jgrid.is_empty() and not junctions.is_empty():
		for j in junctions.values():
			var k := Vector2i(floori(j.x / 16.0), floori(j.y / 16.0))
			if not _jgrid.has(k):
				_jgrid[k] = []
			_jgrid[k].append(j)
	var p := Vector2(x, z)
	var r := int(ceil(rad / 16.0))
	var cx := floori(x / 16.0)
	var cz := floori(z / 16.0)
	for ix in range(cx - r, cx + r + 1):
		for iz in range(cz - r, cz + r + 1):
			var lst = _jgrid.get(Vector2i(ix, iz))
			if lst == null:
				continue
			for j in lst:
				if p.distance_squared_to(j) < rad * rad:
					return true
	return false


func _cell(x: float, z: float) -> Vector2i:
	return Vector2i(floori((x + 1000.0) / CELL), floori((z + 1000.0) / CELL))


func _bucket(d: Dictionary, key: Vector2i) -> Dictionary:
	if not d.has(key):
		d[key] = {"v": PackedVector3Array(), "i": PackedInt32Array()}
	return d[key]


func _quad(b: Dictionary, p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3) -> void:
	## Vier Punkte, gegen den Uhrzeigersinn von oben; Vorderseite nach oben.
	var k: int = b["v"].size()
	b["v"].append(p0)
	b["v"].append(p1)
	b["v"].append(p2)
	b["v"].append(p3)
	var n := (p1 - p0).cross(p3 - p0)
	if n.y > 0.0:
		b["i"].append_array([k, k + 2, k + 1, k, k + 3, k + 2])
	else:
		b["i"].append_array([k, k + 1, k + 2, k, k + 2, k + 3])


func _deck_mark_y(p: Vector2, t: Vector2, y: float) -> float:
	## Markierungshöhe auf einer Brücke: Profil + 5 cm. Liegt das Gelände dort auf dem Deck (kurze Brücken,
	## Widerlager – dann ist es asphaltiert und Plattenbrücken liegen 10 cm darüber), kommt die Linie darüber,
	## sonst verschwand die Mittellinie auf dem Deck. Auf den Elbbrücken gilt die Oberfläche des Modells
	var d := ElbBridges.deck_y(p, y)
	if d > -INF:
		return d + 0.008
	var g := -INF
	for off: float in [-2.5, -1.2, 0.0, 1.2, 2.5]:
		g = maxf(g, terrain.ground_at(p.x - t.y * off, p.y + t.x * off))
	var h := g + 0.15 if g > y - 0.1 and g < y + 0.65 else y + 0.05
	return maxf(h, _plates.top(p.x, p.y, y) + 0.01)         # am Rampenansatz liegt die Platte bis 7 cm über der Straßenachse


func _gy(x: float, z: float, y := NAN) -> float:
	## Fahrbahnoberfläche; den Abstand zum Gelände hält der Shader (Verschiebung zum Auge), die Farbe liegt also auf.
	## y: Höhe der Straßenachse, falls bekannt. Vor einem Widerlager liegt der Boden unter der Brückenplatte Meter tiefer
	var g := terrain.road_at(x, z)
	return maxf(g, _plates.top(x, z, g if is_nan(y) else y)) + 0.008


func _quad_uv(b: Dictionary, p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3, u0: Vector2, u1: Vector2, u2: Vector2, u3: Vector2, w: Vector2) -> void:
	## wie _quad, mit Lage im Streifen: UV = (quer, längs) in m, UV2 = Breite und Art
	if not b.has("uv"):
		b["uv"] = PackedVector2Array()
		b["uv2"] = PackedVector2Array()
	_quad(b, p0, p1, p2, p3)
	b["uv"].append(u0)
	b["uv"].append(u1)
	b["uv"].append(u2)
	b["uv"].append(u3)
	for _k in 4:
		b["uv2"].append(w)


func _line_strip(bucket_map: Dictionary, pts: Array, offset: float, width: float, dash_on: float, dash_off: float, skip_junction: float, on_deck: bool = false, step: float = 1.0, kind: float = 0.0) -> void:
	## Streifen entlang einer Polylinie (seitlich versetzt), optional gestrichelt.
	var samples := PackedVector2Array()
	var tan_list := PackedVector2Array()
	var y_list := PackedFloat32Array()
	var s_list := PackedFloat32Array()
	var total := 0.0
	for i in pts.size() - 1:
		total += Vector2(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]).length()
	# kurze Brückenabschnitte (Durchlässe, 3–8 m) bekommen ihre Linie trotzdem – sonst setzte die Mittellinie
	# auf dem Deck aus
	if total < (2.0 if on_deck else 8.0):
		return
	var s0 := 0.0
	var next := 0.0
	for i in pts.size() - 1:
		var a := Vector2(pts[i][0], pts[i][1])
		var b := Vector2(pts[i + 1][0], pts[i + 1][1])
		var l := a.distance_to(b)
		if l < 0.01:
			continue
		var t := (b - a) / l
		var n := Vector2(-t.y, t.x)
		# Knick: Stützpunkt genau auf der Ecke, in Richtung der Winkelhalbierenden
		if i > 0 and not tan_list.is_empty():
			var tm := (tan_list[tan_list.size() - 1] + t).normalized()
			samples.append(a + Vector2(-tm.y, tm.x) * offset)
			tan_list.append(tm)
			y_list.append(float(pts[i][2]))
			s_list.append(s0)
			next = maxf(next, s0 + step * 0.35)
		while next < s0 + l:
			var d := next - s0
			samples.append(a + t * d + n * offset)
			tan_list.append(t)
			y_list.append(lerpf(float(pts[i][2]), float(pts[i + 1][2]), d / l))
			s_list.append(next)
			next += step
		s0 += l
	if dash_off <= 0.0 and not samples.is_empty() and s0 - s_list[s_list.size() - 1] > 0.2:
		# durchgehende Streifen reichen bis ans Ende, sonst klafft an jeder Abschnittsgrenze eine Lücke
		var tl := tan_list[tan_list.size() - 1]
		var e: Array = pts[pts.size() - 1]
		samples.append(Vector2(e[0], e[1]) + Vector2(-tl.y, tl.x) * offset)
		tan_list.append(tl)
		y_list.append(float(e[2]))
		s_list.append(s0)
	if samples.size() < 3:
		return
	var period := dash_on + dash_off
	var w2 := Vector2(width, kind)
	var hw := width * 0.5
	var key := Vector2i(1 << 30, 0)
	var v: PackedVector3Array
	var ix: PackedInt32Array
	var uv: PackedVector2Array
	var uv2: PackedVector2Array
	var prev := -1                    # Knoten des vorigen Querschnitts; Nachbarstücke teilen sich ihn
	for i in samples.size() - 1:
		var p0 := samples[i]
		if (dash_off > 0.0 and fposmod(s_list[i] + 0.01, period) >= dash_on) \
				or (skip_junction > 0.0 and _near_junction(p0.x, p0.y, skip_junction)):
			prev = -1
			continue
		var ck := _cell(p0.x, p0.y)
		if ck != key:
			key = ck
			prev = -1
			var b := _bucket(bucket_map, ck)
			if not b.has("uv"):
				b["uv"] = PackedVector2Array()
				b["uv2"] = PackedVector2Array()
			v = b["v"]                    # gepackte Felder sind Verweise: Anhängen wirkt im Sammler
			ix = b["i"]
			uv = b["uv"]
			uv2 = b["uv2"]
		for j in range(i if prev < 0 else i + 1, i + 2):
			var q := samples[j]
			var nx := -tan_list[j].y * hw
			var nz := tan_list[j].x * hw
			var ya: float
			var yb: float
			if on_deck:
				ya = _deck_mark_y(q, tan_list[j], y_list[j])
				yb = ya
			else:
				ya = _gy(q.x - nx, q.y - nz, y_list[j])
				yb = _gy(q.x + nx, q.y + nz, y_list[j])
				var d := ElbBridges.deck_y(q, y_list[j])          # Rampen und Widerlager der Elbbrücken liegen über dem Gelände
				if d > -INF:
					ya = d + 0.008
					yb = ya
			var k := v.size()
			v.append(Vector3(q.x - nx, ya, q.y - nz))
			v.append(Vector3(q.x + nx, yb, q.y + nz))
			uv.append(Vector2(0.0, s_list[j]))
			uv.append(Vector2(width, s_list[j]))
			uv2.append(w2)
			uv2.append(w2)
			if prev >= 0:
				ix.append_array([prev, k, k + 1, prev, k + 1, prev + 1])
			prev = k


const SIDE_STREET := ["residential", "living_street", "unclassified", "service"]
const HALT_KEEP := 18.0          # so weit vor einer Haltlinie bleibt die Trennung der Richtungen stehen, sofern Autos fahren dürfen
var _halts: Array = []           # Haltlinien an Ampeln: [Punkt auf der Achse, Straße]


func _find_halts() -> void:
	for h in city.get("signal_heads", []):
		if int(h[4]) < 0:                    # Mast im Inneren großer Plätze, dort hält niemand (SignalCtl.BLINK)
			continue
		var hit := index.nearest(float(h[0]), float(h[1]), 14.0)
		if not hit.is_empty() and no_centre_line(hit["road"]):
			_halts.append([Vector2(hit["px"], hit["pz"]), hit["road"]])


static func no_centre_line(r: Dictionary) -> bool:
	## Straßen ohne Linie zwischen den Richtungen. Auf allen Klassen: für Kfz gesperrt (Augustusbrücke) oder höchstens Tempo 20.
	## Nur auf Nebenstraßen: höchstens Tempo 30 (in Tempo-30-Zonen sind Leitlinien nicht vorgesehen, StVO § 45 Abs. 1c), ein
	## Streifen oder gepflastert. Vier und mehr Streifen bleiben, außer bei Sperrung.
	if int(r["oneway"]) != 0:
		return false
	if bool(r.get("nomv", false)):
		return true
	var lanes := int(r.get("lanes", 2))
	if lanes >= 4:
		return false
	var speed := float(r.get("speed", 50.0))
	if speed <= 20.0:
		return true
	return String(r["cls"]) in SIDE_STREET and (speed <= 30.0 or lanes <= 1 or String(r.get("surf", "")) != "")


func _halt_parts(r: Dictionary) -> Array:
	## Stücke der Achse im Umkreis der Haltlinien dieser Straße. Eine Straße besteht aus mehreren Einträgen, deshalb zählt auch
	## die Haltlinie des gleichnamigen Nachbarstücks
	var pts: Array = r["pts"]
	var ivs: Array = []
	for h in _halts:
		var o: Dictionary = h[1]
		if not is_same(o, r) and (String(r.get("name", "")) == "" or o.get("name", "") != r["name"]):
			continue
		var best := HALT_KEEP
		var at := 0.0
		var s := 0.0
		for i in pts.size() - 1:
			var a := Vector2(pts[i][0], pts[i][1])
			var b := Vector2(pts[i + 1][0], pts[i + 1][1])
			var q := Geometry2D.get_closest_point_to_segment(h[0], a, b)
			var e := q.distance_to(h[0])
			if e < best:
				best = e
				at = s + a.distance_to(q)
			s += a.distance_to(b)
		if best < HALT_KEEP:
			ivs.append(Vector2(at - HALT_KEEP + best, at + HALT_KEEP - best))
	ivs.sort_custom(func(a: Vector2, b: Vector2) -> bool: return a.x < b.x)
	var res: Array = []
	for k in ivs.size():
		var iv: Vector2 = ivs[k]
		if k > 0 and iv.x <= ivs[k - 1].y:           # überlappende Bereiche zusammenfassen
			ivs[k] = Vector2(ivs[k - 1].x, maxf(iv.y, ivs[k - 1].y))
			res.pop_back()
			iv = ivs[k]
		var teil: Array = []
		var s := 0.0
		for i in pts.size() - 1:
			var a := Vector3(pts[i][0], pts[i][1], pts[i][2])
			var b := Vector3(pts[i + 1][0], pts[i + 1][1], pts[i + 1][2])
			var l := Vector2(a.x, a.y).distance_to(Vector2(b.x, b.y))
			var f0 := clampf((iv.x - s) / maxf(l, 0.001), 0.0, 1.0)
			var f1 := clampf((iv.y - s) / maxf(l, 0.001), 0.0, 1.0)
			if f1 > f0:
				var p := a.lerp(b, f0)
				var q := a.lerp(b, f1)
				if teil.is_empty():
					teil.append([p.x, p.y, p.z])
				teil.append([q.x, q.y, q.z])
			s += l
		res.append(teil)
	return res


func _markings(r: Dictionary) -> void:
	## Fahrstreifen nach StVO-Markierung: Leitlinien (3 m Strich / 6 m Lücke, Autobahn 6/12) zwischen gleichgerichteten
	## Streifen, Mittellinie zwischen den Richtungen (ab 4 Streifen durchgezogen), Randlinien nur an schnellen Straßen ohne Bord.
	## Fahrbahnband ohne Parkstreifen (pl/pr). Die Aufteilung kommt aus LaneLayout, dieselbe nutzt der Verkehr.
	## Gleise in der Fahrbahn (tracks, siehe LaneLayout.lay_tracks) bekommen keine Linie neben sich: In den Luftbildern von Schäferstraße, Königsbrücker
	## Landstraße, Reicker und Blasewitzer Straße trennt dort nur der Belag. Striche liegen zwischen den beiden Gleisen.
	var cls: String = r["cls"]
	var w: float = r["width"]
	var pts: Array = r["pts"]
	var deck: bool = bool(r["bridge"])
	if r.has("ab"):
		return                                          # Autobahn und Rampen: autobahn.gd
	_wear(r, deck)
	if BridgeMasonry.unmarked(r):                       # Augustusbrücke: Pflaster ohne Markierung
		return
	if cls in ["service", "living_street"] or w < 5.0:
		return
	var a := -w * 0.5 + float(r.get("pl", 0.0))         # linker Rand des Fahrbands (Versatz rechts positiv)
	var b := w * 0.5 - float(r.get("pr", 0.0))
	var dw := b - a
	var lanes := maxi(int(r.get("lanes", 1)), 1)
	var two_way := int(r["oneway"]) == 0
	var mw := cls in ["motorway", "trunk"]
	var dash_on := 6.0 if mw else 3.0
	var dash_off := 12.0 if mw else 6.0
	var skip := w * 0.5 + 3.0
	var mwl := Traffic.mw_layout(r)
	if mwl.y > 0.0:
		# Autobahn-Richtungsfahrbahn: Fahrstreifen 3,75 m, Leitlinie 6/12 m, Breitstriche (0,30 m) als Fahrbahn-
		# begrenzung; rechts davon der Standstreifen
		var l0 := a + mwl.x
		for k in range(1, lanes):
			_line_strip(_mk, pts, l0 + mwl.y * float(k), 0.15, 6.0, 12.0, skip, deck)
		_line_strip(_mk, pts, l0 - 0.15, 0.3, 0.0, 0.0, w * 0.5 + 2.5, deck)
		_line_strip(_mk, pts, l0 + mwl.y * float(lanes) + 0.15, 0.3, 0.0, 0.0, w * 0.5 + 2.5, deck)
		_motorway_furniture(r, a, b)
		return
	if mw and not two_way:
		_motorway_furniture(r, a, b)
	if two_way:
		var m := LaneLayout.axis(r, 1)
		var middle := LaneLayout.middle_free(r)         # nicht auf eine Schiene oder ein einzelnes Gleis
		var rails := false                              # Gleise beiderseits der Trennung oder dicht daneben, nicht am Fahrbahnrand
		for q: float in r.get("tracks", PackedFloat32Array()):
			rails = rails or absf(q - m) < 2.5
		var split := true
		if dw < 5.4:
			pass                                        # zu schmal für Mittellinie
		elif no_centre_line(r):
			split = false
			for teil: Array in _halt_parts(r) if middle and not bool(r.get("nomv", false)) else []:
				_line_strip(_mk, teil, m, 0.12, dash_on, dash_off, skip, deck)
		elif rails or not middle:
			if middle:
				_line_strip(_mk, pts, m, 0.12, dash_on, dash_off, skip, deck)
		elif lanes >= 4:
			_line_strip(_mk, pts, m - 0.1, 0.12, 0.0, 0.0, skip, deck)     # doppelte durchgezogene Mittellinie
			_line_strip(_mk, pts, m + 0.1, 0.12, 0.0, 0.0, skip, deck)
		else:
			_line_strip(_mk, pts, m, 0.12, dash_on, dash_off, skip, deck)
		for dir: int in [1, -1] if split else []:
			for x in LaneLayout.lines(r, dir):
				_line_strip(_mk, pts, x * dir, 0.12, dash_on, dash_off, skip, deck)
	else:
		for x in LaneLayout.lines(r, 1):
			_line_strip(_mk, pts, x, 0.12, dash_on, dash_off, skip, deck)
	# Städtisches Luftbild vom März 2026: Am Bordstein liegt keine Randlinie (Flügelwegbrücke, Bautzner, Magdeburger, Schlüter-, Dohnaer und
	# St. Petersburger Straße, Zellescher Weg, Käthe-Kollwitz-Ufer). Die Innsbrucker Straße mit 70 km/h und ohne Bord hat eine
	var edge := (cls in ["trunk", "motorway", "motorway_link", "trunk_link"] or (cls in ["primary", "secondary", "tertiary"] and float(r["speed"]) >= 70.0)) and dw >= 6.5
	if edge:
		_line_strip(_mk, pts, b - 0.3, 0.13 if not mw else 0.2, 0.0, 0.0, w * 0.5 + 2.5, deck)
		_line_strip(_mk, pts, a + 0.3, 0.13 if not mw else 0.2, 0.0, 0.0, w * 0.5 + 2.5, deck)


func _wear(r: Dictionary, deck: bool) -> void:
	## Fahrspuren je Fahrstreifen: zwei blank gefahrene, dunklere Rollspuren und der Ölstreifen dazwischen. Sie liegen dort, wo
	## der Verkehr fährt (LaneLayout)
	var cls: String = r["cls"]
	var w: float = r["width"]
	if deck or cls in ["service", "living_street", "pedestrian"] or w < 3.4 or String(r.get("surf", "")) != "":
		return
	var pts: Array = r["pts"]
	var a := -w * 0.5 + float(r.get("pl", 0.0))
	var b := w * 0.5 - float(r.get("pr", 0.0))
	var dw := b - a
	var offs: Array[float] = []
	if int(r["oneway"]) == 0 and dw < 5.2:
		offs.append((a + b) * 0.5)                      # beide Richtungen fahren in derselben Spur
	else:
		for o in LaneLayout.centers(r, 1):
			offs.append(o)
		if int(r["oneway"]) == 0:
			for o in LaneLayout.centers(r, -1):
				offs.append(-o)
	var amt := 1.0 if cls in ["primary", "secondary", "motorway", "trunk"] else (0.8 if cls == "tertiary" else 0.5)
	for o in offs:
		_line_strip(_wr, pts, o, 2.7, 0.0, 0.0, 0.0, false, 3.0, amt)


func _stop_lines() -> void:
	## Haltlinien (Zeichen 294, 0,50 m) an den Ampeln: je Mast quer über die Streifen seiner Zufahrt
	for h in city.get("signal_heads", []):
		if int(h[4]) < 0: continue                 # VERKEHR: Mast ohne Haltelinie (SignalCtl.BLINK, SignalCtl.OWN)
		var q := Vector2(float(h[0]), float(h[1]))
		var hit := index.nearest(q.x, q.y, 14.0)
		if hit.is_empty():
			continue
		var r: Dictionary = hit["road"]
		if bool(r["bridge"]) or String(r["cls"]) in ["service", "living_street"]:
			continue
		var w := float(r["width"])
		var t := Vector2(hit["tx"], hit["tz"]).normalized()
		var ctr := Vector2(hit["px"], hit["pz"])
		var right := Vector2(-t.y, t.x)
		var a := -w * 0.5 + float(r.get("pl", 0.0))
		var b := w * 0.5 - float(r.get("pr", 0.0))
		var side := (q - ctr).dot(right)
		if absf(side) > w * 0.5 + 4.0:
			continue
		var o0 := a
		var o1 := b
		var dir := 1.0
		if int(r["oneway"]) == 0:
			dir = 1.0 if side > 0.0 else -1.0
			if dir > 0.0:
				o0 = (a + b) * 0.5
			else:
				o1 = (a + b) * 0.5
		else:
			dir = float(int(r["oneway"]))
		o0 += 0.15
		o1 -= 0.25
		if o1 - o0 < 1.5:
			continue
		var c := ctr - t * dir * 1.0
		var mc := c + right * ((o0 + o1) * 0.5)
		if terrain.mask_at(mc.x, mc.y).r < 0.6:
			continue
		var k := maxi(1, int(ceil((o1 - o0) / 1.5)))
		for i in k:
			_mark_rect(c + right * lerpf(o0, o1, (float(i) + 0.5) / float(k)), right, (o1 - o0) / float(k), 0.5, lerpf(o0, o1, float(i) / float(k)))


func _mark_rect(c: Vector2, along: Vector2, length: float, width: float, u0: float = 0.0) -> void:
	## Markierungsrechteck: length in Richtung along, width quer dazu
	var hl := along * length * 0.5
	var hw := Vector2(-along.y, along.x) * width * 0.5
	var p: Array[Vector2] = [c - hl - hw, c + hl - hw, c + hl + hw, c - hl + hw]
	var v: Array[Vector3] = []
	for q in p:
		v.append(Vector3(q.x, _gy(q.x, q.y), q.y))
	_quad_uv(_bucket(_mk, _cell(c.x, c.y)), v[0], v[1], v[2], v[3], Vector2(0, u0), Vector2(0, u0 + length),
		Vector2(width, u0 + length), Vector2(width, u0), Vector2(width, 0.0))


var _gr := {}        # Schutzplanken (Zellen)
var _gp := {}        # Leitpfosten


func _motorway_furniture(r: Dictionary, a: float, b: float) -> void:
	## Schutzplanken beidseits der Richtungsfahrbahn (Mittelstreifen und Außenrand) und Leitpfosten alle 50 m.
	## Nicht auf Brücken (dort stehen Geländer/Kappen) und nicht, wo eine andere Fahrbahn anschließt
	## (Ein-/Ausfädelstreifen, Rampen).
	if bool(r["bridge"]):
		return
	var pts: Array = r["pts"]
	var rid := int(r["id"])
	var s_tot := 0.0
	for side in [-1.0, 1.0]:
		var off: float = (a - 0.8) if side < 0.0 else (b + 0.8)
		var prev = null
		var s_run := 0.0
		var next_post := 25.0
		for i in pts.size() - 1:
			var p0 := Vector2(pts[i][0], pts[i][1])
			var p1 := Vector2(pts[i + 1][0], pts[i + 1][1])
			var l := p0.distance_to(p1)
			if l < 0.01:
				continue
			var t := (p1 - p0) / l
			var n := Vector2(-t.y, t.x)
			var steps := maxi(1, int(ceil(l / 4.0)))
			for k in steps + 1:
				var f := float(k) / float(steps)
				var q := p0 + t * (l * f) + n * off
				var y := lerpf(float(pts[i][2]), float(pts[i + 1][2]), f)
				var free := true
				var hit := index.nearest(q.x, q.y, 4.5)
				if not hit.is_empty():
					var hr: Dictionary = hit["road"]
					var hw := float(hr["width"]) * 0.5 + 0.5
					if int(hr["id"]) != rid and float(hit["d"]) < hw and absf(float(hit["py"]) - y) < 2.0 \
							and not (String(hr["cls"]) in ["footway", "path", "cycleway", "steps", "track"]):
						free = false
				var cur := Vector3(q.x, y, q.y)
				if free and prev != null and k > 0:
					_guard_seg(prev, cur, Vector3(n.x, 0, n.y) * side)
				if free and k > 0:
					s_run += l / float(steps)
					if s_run >= next_post:
						next_post += 50.0
						_post(cur + Vector3(n.x, 0, n.y) * side * 0.5, Vector3(t.x, 0, t.y))
				prev = cur if free else null
		s_tot += s_run


func _guard_seg(p0: Vector3, p1: Vector3, out: Vector3) -> void:
	## Stahlschutzplanke: Holm 0,31 m hoch (Oberkante 0,75 m), Pfosten alle 4 m
	var bk := _bucket(_gr, _cell(p0.x, p0.z))
	var th := out * 0.04
	var y0 := Vector3(0, 0.44, 0)
	var y1 := Vector3(0, 0.75, 0)
	var ym := Vector3(0, 0.595, 0)
	var dent := out * 0.035                                  # Mittelsicke des W-Profils
	# Fahrbahnseite: zwei Wulste mit Sicke
	_quad(bk, p0 - th + y0, p1 - th + y0, p1 - th + dent + ym, p0 - th + dent + ym)
	_quad(bk, p0 - th + dent + ym, p1 - th + dent + ym, p1 - th + y1, p0 - th + y1)
	# Rückseite und Oberkante
	_quad(bk, p1 + th + y0, p0 + th + y0, p0 + th + y1, p1 + th + y1)
	_quad(bk, p0 - th + y1, p1 - th + y1, p1 + th + y1, p0 + th + y1)
	# Pfosten am Segmentanfang
	var t := (p1 - p0).normalized() * 0.05
	var po := p0 + out * 0.09
	_quad(bk, po - t - out * 0.05, po + t - out * 0.05, po + t - out * 0.05 + y1, po - t - out * 0.05 + y1)
	_quad(bk, po + t + out * 0.05, po - t + out * 0.05, po - t + out * 0.05 + y1, po + t + out * 0.05 + y1)
	_quad(bk, po - t + out * 0.05, po - t - out * 0.05, po - t - out * 0.05 + y1, po - t + out * 0.05 + y1)
	_quad(bk, po + t - out * 0.05, po + t + out * 0.05, po + t + out * 0.05 + y1, po + t - out * 0.05 + y1)


func _post(p: Vector3, t: Vector3) -> void:
	## Leitpfosten (Zeichen 620): weiß, 1,0 m über Grund, mit schwarzem Band
	var bk := _bucket(_gp, _cell(p.x, p.z))
	var n := Vector3(-t.z, 0, t.x) * 0.06
	var tt := t * 0.04
	var up := Vector3(0, 1.0, 0)
	_quad(bk, p - n - tt, p + n - tt, p + n - tt + up, p - n - tt + up)
	_quad(bk, p + n + tt, p - n + tt, p - n + tt + up, p + n + tt + up)
	_quad(bk, p - n + tt, p - n - tt, p - n - tt + up, p - n + tt + up)
	_quad(bk, p + n - tt, p + n + tt, p + n + tt + up, p + n - tt + up)


func _crossings() -> void:
	## Fußgängerüberwege als Zebrastreifen (0,50 m Strich und Lücke, 4 m breit); an Ampeln stattdessen die Furt aus zwei
	## unterbrochenen Schmalstrichen
	var sig := {}
	for h in city.get("signal_heads", []):
		sig[Vector2i(floori(float(h[0]) / 24.0), floori(float(h[1]) / 24.0))] = true
	for c in city["crossings"]:
		var hit := index.nearest(c[0], c[1], 2.0)
		if hit.is_empty():
			continue
		var r: Dictionary = hit["road"]
		if r["cls"] == "service" and r["width"] < 4.0:
			continue
		var w: float = r["width"]
		var t := Vector2(hit["tx"], hit["tz"])
		var n := Vector2(-t.y, t.x)
		var ctr := Vector2(hit["px"], hit["pz"])
		var signalled := false
		var k := Vector2i(floori(ctr.x / 24.0), floori(ctr.y / 24.0))
		for dz in range(-1, 2):
			for dx in range(-1, 2):
				signalled = signalled or sig.has(k + Vector2i(dx, dz))
		if signalled:
			for side: float in [-2.0, 2.0]:
				var s1 := -w * 0.5 + 0.35
				while s1 < w * 0.5 - 0.3:
					_mark_rect(ctr + n * (s1 + 0.25) + t * side, n, 0.5, 0.12, s1)
					s1 += 0.7
			continue
		var s := -w * 0.5 + 0.5
		while s < w * 0.5 - 0.3:
			for half: float in [-1.0, 1.0]:
				_mark_rect(ctr + n * s + t * half, t, 2.0, 0.5, half + 1.0)
			s += 1.0


func _rail(rl: Dictionary) -> void:
	## Schienen, Spurweite 1435 mm. Im Straßenraum Rillenschienen bündig im Belag (Kopf, Rille, Leitlippe im Shader),
	## auf eigenem Bahnkörper Vignolschienen auf Betonschwellen im Schotter. Auf Brücken in Deckhöhe.
	var pts: Array = rl["pts"]
	var deck := bool(rl["bridge"])
	var tram := String(rl.get("kind", "")) == "tram"
	if pts.size() < 2:
		return
	if tram:
		pts = _gerundet(pts)
	# Abtastung alle 1,5 m; Belagsart je Punkt aus der Bodenmaske
	var P := PackedVector2Array()
	var T := PackedVector2Array()
	var Y := PackedFloat32Array()
	var S := PackedFloat32Array()
	var s0 := 0.0
	for i in pts.size() - 1:
		var a := Vector2(pts[i][0], pts[i][1])
		var b := Vector2(pts[i + 1][0], pts[i + 1][1])
		var l := a.distance_to(b)
		if l < 0.01:
			continue
		var t := (b - a) / l
		if not T.is_empty():
			T[T.size() - 1] = (T[T.size() - 1] + t).normalized()
		var k := maxi(1, int(ceil(l / 1.5)))
		for j in range(0 if P.is_empty() else 1, k + 1):
			var f := float(j) / float(k)
			P.append(a.lerp(b, f))
			T.append(t)
			Y.append(lerpf(float(pts[i][2]), float(pts[i + 1][2]), f))
			S.append(s0 + l * f)
		s0 += l
	var platte := _rail_plates(P, T, Y) if tram else PackedVector2Array()
	if deck and tram and platte.has(LOSE):
		# Deck eines Modells: die Höhe steht nur im Gleis selbst
		_line_strip(_rl, pts, -0.72, 0.14, 0.0, 0.0, 0.0, true, 1.0, 1.0)
		_line_strip(_rl, pts, 0.72, 0.14, 0.0, 0.0, 0.0, true, 1.0, 0.0)
		return
	var eben := PackedVector2Array()
	if tram:
		eben = _rail_level(P, T, Y, platte)
	else:
		eben.resize(P.size())
		eben.fill(Vector2(-INF, -INF))
	var next_sl := 0.3
	# Oberkante über Gelände/Deck: Straßenbahnwagen stehen 6 cm über dem Profil, die Eisenbahn liegt höher
	var up := 0.055 if tram else 0.17
	var sl_up := 0.012 if tram else 0.03
	# Aufeinanderfolgende Stücke teilen sich den Querschnitt dazwischen. Neu gesetzt wird er nur, wenn die Bauart
	# (1 Rillenschiene, 2 aus dem Profil, 3 auf dem Gelände) oder die Zelle wechselt.
	var last_mode := 0
	var last_key := Vector2i(1 << 30, 0)
	var q0 := 0                              # erster Punkt des letzten Querschnitts
	var bk := {}
	var ix := PackedInt32Array()
	var sl_key := Vector2i(1 << 30, 0)
	var sl: Array = []
	var arten := PackedInt32Array()
	for i in P.size() - 1:
		var m := (P[i] + P[i + 1]) * 0.5
		var c := terrain.mask_at(m.x, m.y)
		# Gleis deutlich über dem Gelände (Dammstück, Widerlager ohne Brückenkennung): Höhe aus dem Profil
		var high := deck or (Y[i] + Y[i + 1]) * 0.5 > terrain.road_at(m.x, m.y) + 0.9
		var art := 2 if high else (1 if c.r > 0.5 or c.g > 0.5 or c.b > 0.5 else 3)
		if tram and (deck or platte[i] != LOSE and platte[i + 1] != LOSE):
			art = 1                          # Belag der Brückenplatte, auch wo sie vor dem Widerlager über der Böschung liegt
		arten.append(art)
	if tram:
		_luecken(arten, P, T, S)
	for i in P.size() - 1:
		var mode := arten[i]
		var key := _cell(P[i].x, P[i].y)
		if mode != last_mode or key != last_key:
			bk = _bucket(_rl, key)
			if not bk.has("uv"):
				bk["uv"] = PackedVector2Array()
				bk["uv2"] = PackedVector2Array()
			ix = bk["i"]
			last_mode = mode
			last_key = key
			q0 = _rail_section(bk, mode, P[i], T[i], Y[i], S[i], up, eben[i])
		var q1 := _rail_section(bk, mode, P[i + 1], T[i + 1], Y[i + 1], S[i + 1], up, eben[i + 1])
		var v: PackedVector3Array = bk["v"]
		var w := 2 if mode == 1 else 6           # Punkte je Schiene
		for sd in 2:
			var a := q0 + sd * w
			var b := q1 + sd * w
			var ab := v[b] - v[a]
			var ac := v[a + 1] - v[a]
			if ab.z * ac.x - ab.x * ac.z > 0.0:       # Vorderseite nach oben, wie _quad
				ix.append_array([a, b + 1, b, a, a + 1, b + 1])
			else:
				ix.append_array([a, b, b + 1, a, b + 1, a + 1])
			if mode != 1:
				ix.append_array([a + 2, b + 2, b + 3, a + 2, b + 3, a + 3, b + 4, a + 4, a + 5, b + 4, a + 5, b + 5])
		if mode != 1:
			var y0 := v[q0].y - up + sl_up
			var y1 := v[q1].y - up + sl_up
			var turn := Basis(Vector3.UP, atan2(-T[i].y, T[i].x))
			var sl_len := maxf(S[i + 1] - S[i], 0.01)
			while next_sl < S[i + 1]:
				if next_sl >= S[i]:
					var f := (next_sl - S[i]) / sl_len
					var q := P[i].lerp(P[i + 1], f)
					var k2 := _cell2(q.x, q.y)
					if k2 != sl_key:
						sl_key = k2
						if not _sleepers.has(k2):
							_sleepers[k2] = []
						sl = _sleepers[k2]
					sl.append(Transform3D(turn, Vector3(q.x, lerpf(y0, y1, f), q.y)))
				next_sl += 0.6
		q0 = q1


const BAUCH := 0.15


static func _gerundet(pts: Array) -> Array:
	## Enge Bögen sind in den Daten Vielecke mit Knicken bis 30 Grad. Dazwischen läuft eine Kurve durch dieselben Punkte, höchstens
	## BAUCH neben der Sehne. An jedem Punkt zählt die Richtung des längeren Stücks mehr: Eine Gerade bleibt gerade, der Bogen schließt an
	var n := pts.size()
	var q := PackedVector2Array()
	for p: Array in pts:
		q.append(Vector2(p[0], p[1]))
	var knick := PackedFloat32Array()
	var richt := PackedVector2Array()
	knick.resize(n)
	richt.resize(n)
	for i in range(1, n - 1):
		var a := q[i] - q[i - 1]
		var b := q[i + 1] - q[i]
		if a.length() < 0.05 or b.length() < 0.05:
			continue
		var w := absf(a.angle_to(b))
		if w > deg_to_rad(3.0) and w < deg_to_rad(60.0):
			knick[i] = w
			richt[i] = (a + b).normalized()
	var aus: Array = [pts[0]]
	for i in n - 1:
		var d := q[i + 1] - q[i]
		var l := d.length()
		var teile := clampi(ceili(maxf(knick[i], knick[i + 1]) / deg_to_rad(2.5)), 1, maxi(1, int(l / 0.5)))
		if teile > 1:
			# Abweichung quer zur Sehne an beiden Enden, als Steigung der Kurve
			var quer := d.orthogonal() / l
			var s0 := richt[i].dot(quer) / richt[i].dot(d / l) if knick[i] > 0.0 else 0.0
			var s1 := richt[i + 1].dot(quer) / richt[i + 1].dot(d / l) if knick[i + 1] > 0.0 else 0.0
			var bauch := l * (absf(s0) + absf(s1)) * 4.0 / 27.0
			var mass := l * minf(1.0, BAUCH / maxf(bauch, 0.001))
			for k in range(1, teile):
				var f := float(k) / float(teile)
				var r := q[i] + d * f + quer * mass * (s0 * f * (1.0 - f) * (1.0 - f) - s1 * f * f * (1.0 - f))
				aus.append([r.x, r.y, lerpf(float(pts[i][2]), float(pts[i + 1][2]), f)])
		aus.append(pts[i + 1])
	return aus


const LUECKE := 6.0


func _luecken(arten: PackedInt32Array, P: PackedVector2Array, T: PackedVector2Array, S: PackedFloat32Array) -> void:
	## Kurze Lücken der Bodenmaske im Pflaster: Die Rillenschiene läuft durch, sonst ragte mitten auf der Straße ein Stück
	## Schottergleis mit Schwellen heraus. Am Ende des Gleises entscheidet der Belag 2 m weiter in seiner Richtung
	var n := arten.size()
	var i := 0
	while i < n:
		if arten[i] != 3:
			i += 1
			continue
		var j := i
		while j < n and arten[j] == 3:
			j += 1
		if S[j] - S[i] <= LUECKE:
			var links := arten[i - 1] == 1 if i > 0 else _gepflastert(P[0] - T[0] * 2.0)
			var rechts := arten[j] == 1 if j < n else _gepflastert(P[n] + T[n] * 2.0)
			if links and rechts:
				for k in range(i, j):
					arten[k] = 1
		i = j


func _gepflastert(p: Vector2) -> bool:
	var c := terrain.mask_at(p.x, p.y)
	return c.r > 0.5 or c.g > 0.5 or c.b > 0.5


const SCHWEBE := 0.01
const ABSTURZ := 0.5


const LOSE := Vector2(-INF, -INF)


func _rail_plates(P: PackedVector2Array, T: PackedVector2Array, Y: PackedFloat32Array) -> PackedVector2Array:
	## Oberkante der Brückenplatte unter der linken und rechten Schiene, LOSE neben der Platte
	var m := P.size()
	var top := PackedVector2Array()
	top.resize(m)
	for i in m:
		var n := Vector2(-T[i].y, T[i].x) * 0.72
		var v := Vector2(_plates.top(P[i].x - n.x, P[i].y - n.y, Y[i]), _plates.top(P[i].x + n.x, P[i].y + n.y, Y[i]))
		top[i] = v if is_finite(v.x) and is_finite(v.y) else LOSE
	# Der nächste Querschnitt hinter der Plattenkante behält ihre Höhe, sonst tauchte die Schiene schon davor unter den Belag
	var res := top.duplicate()
	for i in m:
		if top[i] != LOSE:
			continue
		for j: int in [i - 1, i + 1]:
			if j >= 0 and j < m and top[j] != LOSE:
				res[i] = res[i].max(top[j] + Vector2.ONE * (Y[i] - Y[j]))
	return res


func _rail_level(P: PackedVector2Array, T: PackedVector2Array, Y: PackedFloat32Array, platte: PackedVector2Array) -> PackedVector2Array:
	## Höhe der linken und rechten Schiene auf dem sichtbaren Belag (Gelände, Gehwegstreifen, Brückenplatte). Mulden bis 6 m Länge
	## überbrückt sie nur um SCHWEBE: Eine Schiene, die aus dem Pflaster ragt, fällt mehr auf als eine leicht versenkte.
	var m := P.size()
	var g := PackedVector2Array()
	g.resize(m)
	for i in m:
		var n := Vector2(-T[i].y, T[i].x) * 0.72
		g[i] = platte[i].max(Vector2(terrain.height_at(P[i].x - n.x, P[i].y - n.y), terrain.height_at(P[i].x + n.x, P[i].y + n.y)))
	# An Widerlagern und Stützmauern greift eine Schiene über die Kante, das Gelände daneben liegt Meter tiefer. Dort gilt die
	# Gleishöhe der Karte, verschoben um ihren Abstand zum Belag am letzten Punkt vor der Kante
	for s in 2:
		var off := 0.0
		var lose := PackedInt32Array()
		var fest := false
		for i in m:
			if g[i][s] > Y[i] - ABSTURZ:
				off = g[i][s] - Y[i]
				if not fest:
					for j in lose:
						g[j][s] = Y[j] + off
				fest = true
			elif fest:
				g[i][s] = Y[i] + off
			else:
				lose.append(i)
	var hoch := PackedVector2Array()
	hoch.resize(m)
	for i in m:
		var v := g[i]
		for j in range(maxi(i - 2, 0), mini(i + 3, m)):
			v = v.max(g[j])
		hoch[i] = v
	for i in m:
		var v := hoch[i]
		for j in range(maxi(i - 2, 0), mini(i + 3, m)):
			v = v.min(hoch[j])
		g[i] = v.min(g[i] + Vector2(SCHWEBE, SCHWEBE))
	return g


func _rail_section(b: Dictionary, mode: int, p: Vector2, t: Vector2, y: float, s: float, up: float, eben: Vector2) -> int:
	## Querschnitt beider Schienen. Rillenschiene: innen, außen. Vignolschiene: Kopf innen/außen, Innenflanke oben/unten,
	## Außenflanke oben/unten (Vorderseite bestimmt der Shader: beidseitig gezeichnet).
	var v: PackedVector3Array = b["v"]
	var uv: PackedVector2Array = b["uv"]
	var uv2: PackedVector2Array = b["uv2"]
	var k := v.size()
	var n := Vector2(-t.y, t.x)
	if mode == 1:
		for sd: float in [-1.0, 1.0]:
			var a := p + n * sd * 0.65
			var o := p + n * sd * 0.79
			var g := (eben.x if sd < 0.0 else eben.y) + 0.008
			if g < -1e6:                         # Bahngleis im Übergang
				g = _gy(p.x + n.x * sd * 0.72, p.y + n.y * sd * 0.72)
			v.append(Vector3(a.x, g, a.y))
			v.append(Vector3(o.x, g, o.y))
			uv.append(Vector2(0, s))
			uv.append(Vector2(0.14, s))
			uv2.append(Vector2(0.14, 0.0))
			uv2.append(Vector2(0.14, 0.0))
		return k
	var top := (y if mode == 2 else terrain.road_at(p.x, p.y)) + up
	var dn := Vector3(0, -0.15, 0)
	for sd: float in [-1.0, 1.0]:
		var a := p + n * sd * 0.7175
		var o := p + n * sd * 0.7875
		var va := Vector3(a.x, top, a.y)
		var vo := Vector3(o.x, top, o.y)
		v.append(va)
		v.append(vo)
		v.append(va)
		v.append(va + dn)
		v.append(vo)
		v.append(vo + dn)
		uv.append(Vector2(0, s))
		uv.append(Vector2(0.07, s))
		uv.append(Vector2(0, s))
		uv.append(Vector2(0.15, s))
		uv.append(Vector2(0, s))
		uv.append(Vector2(0.15, s))
		uv2.append(Vector2(0.07, 2.0))
		uv2.append(Vector2(0.07, 2.0))
		for _q in 4:
			uv2.append(Vector2(0.15, 3.0))
	return k


func _cell2(x: float, z: float) -> Vector2i:
	return Vector2i(floori(x / 125.0), floori(z / 125.0))


static var _sleeper_mesh: BoxMesh


func _flush_sleepers() -> void:
	if _sleeper_mesh == null:
		var bm := BoxMesh.new()
		bm.size = Vector3(0.26, 0.2, 2.6)            # Betonschwelle B 70: Oberkante liegt im Ursprung
		_sleeper_mesh = bm
	for key in _sleepers:
		var xfs: Array = _sleepers[key]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = _sleeper_mesh
		RenderUtil.fill_multimesh(mm, xfs, Transform3D(Basis(), Vector3(0, -0.1, 0)))
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.material_override = _sleeper_mat()
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		mi.visibility_range_end = RenderUtil.cell_range(170.0, RenderUtil.half_extent(xfs))
		mi.visibility_range_end_margin = 25.0
		mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
		add_child(mi)
	_sleepers.clear()


static func _sleeper_mat() -> Material:
	if not _rail_mats.has("sleeper"):
		_rail_mats["sleeper"] = TexLib.tri_material("concrete", 0.72)
	return _rail_mats["sleeper"]


func _flush(buckets: Dictionary, mat: Material, range_end: float) -> void:
	for key in buckets:
		var b: Dictionary = buckets[key]
		if b["v"].is_empty():
			continue
		var norms := PackedVector3Array()
		norms.resize(b["v"].size())
		norms.fill(Vector3.UP)
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = b["v"]
		arr[Mesh.ARRAY_NORMAL] = norms
		arr[Mesh.ARRAY_INDEX] = b["i"]
		if b.has("uv"):
			arr[Mesh.ARRAY_TEX_UV] = b["uv"]
			arr[Mesh.ARRAY_TEX_UV2] = b["uv2"]
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		Ladetakt.netz(arr)
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		mi.material_override = mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.visibility_range_end = RenderUtil.cell_range(range_end, RenderUtil.mesh_half(mesh))
		mi.visibility_range_end_margin = 30.0
		mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
		add_child(mi)


func _flush3d(buckets: Dictionary, mat: Material, range_end: float, solid: bool) -> void:
	## wie _flush, aber mit Flächennormalen (aufrechte Bauteile) und wahlweise Kollision
	var faces := PackedVector3Array()
	for key in buckets:
		var b: Dictionary = buckets[key]
		if b["v"].is_empty():
			continue
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var vv: PackedVector3Array = b["v"]
		for idx in b["i"]:
			st.add_vertex(vv[idx])
			if solid:
				faces.append(vv[idx])
		st.generate_normals()
		var mesh := st.commit()
		Ladetakt.menge(Ladetakt.NETZ * 2)
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		mi.material_override = mat
		mi.visibility_range_end = RenderUtil.cell_range(range_end, RenderUtil.mesh_half(mesh))
		mi.visibility_range_end_margin = 30.0
		mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
		add_child(mi)
	if solid:
		_static_faces(faces, "guard")


func _tris_to_surface(flat: Array, uv_mode: int) -> Dictionary:
	## flat: [x,y,z,...] je 3 Punkte = Dreieck. uv_mode 0: Draufsicht, 1: Seitenansicht.
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var uv := PackedVector2Array()
	var faces := PackedVector3Array()
	var cnt := flat.size() / 9
	for t in cnt:
		var a := Vector3(flat[t * 9], flat[t * 9 + 1], flat[t * 9 + 2])
		var b := Vector3(flat[t * 9 + 3], flat[t * 9 + 4], flat[t * 9 + 5])
		var c := Vector3(flat[t * 9 + 6], flat[t * 9 + 7], flat[t * 9 + 8])
		var fn := -(b - a).cross(c - a)
		if fn.length_squared() < 1e-10:
			continue
		fn = fn.normalized()
		for p in [a, b, c]:
			v.append(p)
			n.append(fn)
			faces.append(p)
			if uv_mode == 0:
				uv.append(Vector2(p.x, p.z) * 0.25)
			else:
				uv.append(Vector2(p.x + p.z, p.y) * 0.4)
	return {"v": v, "n": n, "uv": uv, "faces": faces}


static var _walk: Material
static var _ballast: Material
static var _kappe: Material


static func _walk_mat() -> Material:
	## Gehwegplatten auf Brücken (wie Gehwege der Stadt)
	if _walk == null:
		_walk = TexLib.tri_material("sidewalk", 0.84)
	return _walk


static func _ballast_mat() -> Material:
	## Schotterbett der Eisenbahnbrücken
	if _ballast == null:
		_ballast = TexLib.tri_material("gravel", 0.7)
	return _ballast


static func _kappe_mat() -> Material:
	## Betonkappe / Bordstein
	if _kappe == null:
		_kappe = TexLib.tri_material("concrete", 1.15)
	return _kappe


static func masonry_mat() -> Material:
	## patinierter Elbsandstein für Netze ohne Bauteilkoordinaten (scripts/bridge_masonry.gd)
	return BridgeMasonry.material(true)


const AUGUSTUS_DECK := ["DESNATPU100015tJ", "DESNATP1gB0001DD"]      # Granitpflaster und Granitplatten statt Asphalt
const STREET_DECK := ["DESNATPU10001ukh"]      # Löbtauer Straße über die Weißeritz: Asphalt und Gehwegplatten wie auf der Straße davor


const PATH_DECK := {"DESNATPU10003eof": ["mud_bank", 0.8], "DESNATPU10003zJV": ["cobble", 0.9]}      # Kuhschwanzbrücke: Sandweg, Grundmühle: Pflaster


func _lod2_bridge(bm: Dictionary, stone := false) -> void:
	var mesh := ArrayMesh.new()
	var all_faces := PackedVector3Array()
	var mats := {"top": deck_mat, "top_walk": _walk_mat(), "top_ballast": _ballast_mat()}
	mats.merge(ElbBridges.deck_mats(bm), true)         # Elbbrücken: Belag wie auf der Straße davor (elb_bridges.gd)
	if STREET_DECK.has(String(bm.get("id", ""))) and bm.has("eb_yaw"):
		var lane := _ground_mat("res://shaders/eb_belag.gdshader")
		lane.set_shader_parameter("detail", Terrain._detail)         # Regenringe nur auf den hohen Grafikstufen
		mats["top"] = lane
		var walk := _ground_mat("res://shaders/eb_belag.gdshader")
		walk.set_shader_parameter("detail", Terrain._detail)
		walk.set_shader_parameter("stone", 10)                       # Betonplatten, längs zur Brücke
		walk.set_shader_parameter("stone_m", 2.0)
		walk.set_shader_parameter("stone_dir", Vector2(cos(float(bm["eb_yaw"])), -sin(float(bm["eb_yaw"]))))
		mats["top_walk"] = walk
	var path: Array = PATH_DECK.get(String(bm.get("id", "")), [])
	if not path.is_empty():
		mats["top"] = TexLib.tri_material(path[0], path[1])
	var fill_deck := String(bm.get("id", "")).begins_with("fill:")
	var wonder := String(bm.get("id", "")) == BridgeParts.WONDER_ID
	var street: bool = bm.get("street", false)      # kurze Brücke: Fahrbahn, Gehweg und Bordstein kommen vom Straßenkörper (short_decks.gd)
	# Deckaufbau (tools/bridge_decks.py): Asphalt nur in Fahrbahnbreite, Gehweg +15 cm, Schotterbett, Betonkappe
	for key: String in ["top", "side", "bot", "top_walk", "top_ballast", "top_conc", "curb"]:
		var flat: Array = bm.get(key, [])
		if flat.size() < 9 or (street and (key in ["top", "top_walk", "curb"] or (fill_deck and key == "top_conc"))):
			continue
		# ergänzte Deckfläche unter einer Fahrbahn ohne LoD2-Deck (bridge_decks.py "fill:"): das ist die Fahrbahn
		# selbst – als Betonfläche fehlten dort Asphalt und Fahrstreifen (A 17, zweite Richtungsfahrbahn)
		var visible_here := mats.has(key) or (fill_deck and key == "top_conc")
		var sf := _tris_to_surface(flat, 1 if key in ["side", "bot", "curb"] else 0)
		if (sf["v"] as PackedVector3Array).is_empty():
			continue
		all_faces.append_array(sf["faces"])
		if not visible_here:
			continue
		var mat: Material = mats.get(key, deck_mat)
		if wonder and key == "top_walk":
			sf = _tris_to_surface(BridgeParts.outside_wonder(flat, 6.7), 0)
			if (sf["v"] as PackedVector3Array).is_empty():
				continue
			mat = deck_mat                                       # Rand bis zur Bohlenschranke: Asphalt wie die Fahrbahn
		elif AUGUSTUS_DECK.has(String(bm.get("id", ""))) and key in ["top", "top_walk"]:
			mat = load("res://assets/materials/bridge_paving_%s.tres" % ("setts" if key == "top" else "slabs"))
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = sf["v"]
		arr[Mesh.ARRAY_NORMAL] = sf["n"]
		arr[Mesh.ARRAY_TEX_UV] = sf["uv"]
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		Ladetakt.netz(arr)
		mesh.surface_set_material(mesh.get_surface_count() - 1, mat)
	if all_faces.is_empty():
		return
	# Stirn, Untersicht, Kappe und Bordstein mit Bauteilkoordinaten (Schalbretter bzw. Quaderlagen laufen längs)
	var conc := {}
	if wonder:
		# Blaues Wunder: Randträger, Bohlenbelag und Untersicht bringt das Modell mit, die Platte bliebe davor stehen
		for part: Array in [["side", BridgeParts.C_SIDE, 0.0], ["bot", BridgeParts.C_SOFFIT, 0.0], ["curb", BridgeParts.C_CURB, 6.7], ["top_conc", BridgeParts.C_KAPPE, 0.0]]:
			BridgeParts.soup(conc, BridgeParts.outside_wonder(bm.get(part[0], []), part[2]), part[1])
		bm = {"id": bm["id"]}
		BridgeParts.wonder_fill(self)
	if not street:
		BridgeParts.soup(conc, bm.get("curb", []), BridgeParts.C_CURB)
	if stone:
		var ms := {}
		BridgeMasonry.soup(ms, bm.get("side", []))
		BridgeMasonry.soup(ms, bm.get("bot", []))
		BridgeMasonry.soup(ms, bm.get("top_conc", []))
		BridgePen.flush(ms, self, BridgeMasonry.material(), 0.0)
	else:
		BridgeParts.soup(conc, bm.get("side", []), BridgeParts.C_SIDE)
		BridgeParts.soup(conc, bm.get("bot", []), BridgeParts.C_SOFFIT)
		if not fill_deck:
			BridgeParts.soup(conc, bm.get("top_conc", []), BridgeParts.C_KAPPE)
	BridgePen.flush(conc, self, BridgeParts.concrete(), 0.0)
	if mesh.get_surface_count() > 0:
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		add_child(mi)
	_static_faces(all_faces, "lod2:" + String(bm.get("id", "")))


const BridgeCache := preload("res://scripts/bridge_cache.gd")
const BridgePlates := preload("res://scripts/bridge_plates.gd")


func _fit_inputs() -> Array:
	## alles, was _fit_rails aus den Kacheldaten liest (Schlüssel des Zwischenspeichers)
	var res: Array = [city.get("bridge_rails", []), (city.get("bridge_arches", {}) as Dictionary).get("tris", [])]
	for bm: Dictionary in city.get("bridge_meshes", []):
		for key in ["top", "top_walk", "top_conc", "top_ballast", "curb"]:
			res.append(bm.get(key, []))
	return res


func _fit_rails(rails: Array) -> Array:
	## Die Kartendaten speichern je Geländerstück nur eine Höhe. Auf geneigten Rampen schwebten deshalb bis zu 90 m
	## lange Stücke mehr als zwei Meter über dem Deck (Albert-, Augustus-, Flügelwegbrücke). Solche Stücke werden
	## geteilt und auf den Deckrand gesetzt, alle übrigen bleiben unverändert.
	const CELL := 0.8
	var tops := {}
	# Albert- und Augustusbrücke: nur der Gehweg zählt. Die Pfeilerköpfe der Kartendaten ragen auf den Rampen darüber hinaus,
	# und auf den Rampen steckten Geländer und Brüstung bis zu 1,1 m tief im Gehweg
	var walks := {}
	var on_walk := func(r: Array) -> bool: return BridgeParts._is_alb(r) or BridgeMasonry.style_at(Vector3(r[0], 0, r[1])) == BridgeMasonry.ST_AUGUSTUS
	var has_alb := rails.any(on_walk)
	var soups: Array = []
	for bm in city.get("bridge_meshes", []):
		for key in ["top", "top_walk", "top_conc", "top_ballast", "curb"]:
			soups.append([bm.get(key, []), tops])
		if has_alb:
			soups.append([bm.get("top_walk", []), walks])
	soups.append([(city.get("bridge_arches", {}) as Dictionary).get("tris", []), tops])
	for sp: Array in soups:
		var flat: Array = sp[0]
		var into: Dictionary = sp[1]
		for i in flat.size() / 9:
			var o := i * 9
			var p: Array[Vector3] = [Vector3(flat[o], flat[o + 1], flat[o + 2]), Vector3(flat[o + 3], flat[o + 4], flat[o + 5]), Vector3(flat[o + 6], flat[o + 7], flat[o + 8])]
			for k in 3:
				var a := p[k]
				var b := p[(k + 1) % 3]
				var n := mini(int(Vector2(b.x - a.x, b.z - a.z).length() / 0.7) + 1, 60)
				for j in n:
					var q := a.lerp(b, float(j) / float(n))
					var c := Vector2i(floori(q.x / CELL), floori(q.z / CELL))
					if not into.has(c):
						into[c] = PackedFloat32Array()
					var l: PackedFloat32Array = into[c]
					if l.is_empty() or absf(l[-1] - q.y) > 0.02:
						l.append(q.y)
						into[c] = l
	var out: Array = []
	for r in rails:
		var a := Vector2(r[0], r[1])
		var b := Vector2(r[2], r[3])
		var y: float = r[4]
		var n := maxi(1, int(ceil(a.distance_to(b) / 3.0)))
		var ys := PackedFloat32Array()
		var worst := 0.0
		var alb: bool = has_alb and on_walk.call(r)
		for k in n:
			var m := a.lerp(b, (float(k) + 0.5) / float(n))
			var c := Vector2i(floori(m.x / CELL), floori(m.y / CELL))
			var best := -1e9
			for dx in range(-1, 2):
				for dz in range(-1, 2):
					for h: float in (walks if alb else tops).get(c + Vector2i(dx, dz), PackedFloat32Array()):
						if h < y + (1.3 if alb else 0.4) and h > y - 4.0:
							best = maxf(best, h)
			ys.append(best)
			if best > -1e8:
				worst = maxf(worst, absf(y - best) if alb else y - best)
		if worst < 0.35:
			out.append(r)
			continue
		for k in n:
			if ys[k] < -1e8:                      # keine Deckkante gefunden: Höhe des Nachbarstücks
				ys[k] = ys[k - 1] if k > 0 else _first_height(ys, y)
			var e := (r as Array).duplicate()
			var p0 := a.lerp(b, float(k) / float(n))
			var p1 := a.lerp(b, float(k + 1) / float(n))
			e[0] = p0.x
			e[1] = p0.y
			e[2] = p1.x
			e[3] = p1.y
			e[4] = ys[k]
			out.append(e)
	return out


static func _first_height(ys: PackedFloat32Array, fallback: float) -> float:
	for h in ys:
		if h > -1e8:
			return h
	return fallback


func _bridge_rails(rails: Array) -> void:
	## Brückengeländer entlang der Deckkanten, Bauart je Brücke (Pipeline tools/bridge_styles.py, Recherche
	## data/research/bruecken.json): [ax, az, bx, bz, y, art, farbe, höhe]
	##   stone = Sandsteinbrüstung (1,05 m), concrete = Betonschutzwand (0,9 m),
	##   steel = Kappe + Stahl- bzw. Gussgeländer in der Farbe der Brücke, glass = Schutzwand mit Glasfeldern.
	if rails.is_empty():
		return
	var stone: Array = []
	var conc: Array = []
	var steel: Array = []
	for r in rails:
		var art := String(r[5]) if r.size() > 5 else "stone"
		if art == "steel" or art == "glass":
			steel.append(r)
		elif art == "concrete":
			conc.append(r)
		else:
			stone.append(r)
	var faces := PackedVector3Array()
	if not stone.is_empty():
		stone = BridgeMasonry.aug_rails(stone, (city.get("bridge_arches", {}) as Dictionary).get("kanzeln", []))
		for r: Array in stone:
			_wall_faces([r], BridgeMasonry.parapet_height(r), faces)
		BridgeMasonry.parapets(self, stone, 1.05)
	if not conc.is_empty():
		_wall_faces(conc, 0.9, faces)
		BridgeParts.barriers(self, conc, 0.9)
	if not steel.is_empty():
		BridgeParts.railings(self, steel, faces)
	_static_faces(faces, "rail")


static func _wall_faces(rails: Array, h: float, faces: PackedVector3Array) -> void:
	## Kollision der massiven Brüstungen: 0,36 m starke Wand
	for r in rails:
		var p0 := Vector3(r[0], r[4], r[1])
		var p1 := Vector3(r[2], r[8] if r.size() > 8 else r[4], r[3])
		if p0.distance_to(p1) < 0.5:
			continue
		var t := (p1 - p0).normalized()
		var o := Vector3(-t.z, 0, t.x) * 0.18
		var up := Vector3(0, h, 0)
		for q in [[p0 + o, p1 + o, p1 + o + up, p0 + o + up], [p1 - o, p0 - o, p0 - o + up, p1 - o + up], [p0 - o + up, p1 - o + up, p1 + o + up, p0 + o + up]]:
			faces.append_array([q[0], q[1], q[2], q[0], q[2], q[3]])


static var _rail_mats := {}       # Bordsteine (_curbs)


func _bridge(b: Dictionary) -> void:
	## OSM-Brücke ohne LoD2-Deck: Platte 0,9 m mit Betonstirn; Straßenbrücke: Asphalt in Fahrbahnbreite, beidseits
	## 1 m Kappe/Gehweg (+15 cm, Bordstein), Stahlgeländer; Fußgängerbrücke: Gehwegplatten, Stahlgeländer.
	var pts0: Array = b["pts"]
	if pts0.size() < 2:
		return
	# alle 2,5 m ein Querschnitt, damit das Deck dem aufliegenden Gelände folgen kann (s. u.)
	var pts: Array = []
	for i0 in pts0.size() - 1:
		var qa := Vector3(pts0[i0][0], pts0[i0][1], pts0[i0][2])
		var qb := Vector3(pts0[i0 + 1][0], pts0[i0 + 1][1], pts0[i0 + 1][2])
		var nseg := maxi(1, int(ceil(Vector2(qb.x - qa.x, qb.y - qa.y).length() / 2.5)))
		for k0 in nseg:
			var qq := qa.lerp(qb, float(k0) / float(nseg))
			pts.append([qq.x, qq.y, qq.z])
	pts.append(pts0[pts0.size() - 1])
	var drive: bool = b["kind"] == "drive"
	var is_rail: bool = b["kind"] == "rail"       # Bahnbrücke ohne LoD2-Deck (tools/rail_slabs.py): Schotterbett
	var wc: float = max(b["width"], 2.5)
	var w := wc + (2.0 if drive else 0.0)
	var raise := 0.15 if drive else 0.0
	var tops := {"road": [PackedVector3Array(), PackedVector3Array(), PackedVector2Array(), PackedInt32Array()],
		"walk": [PackedVector3Array(), PackedVector3Array(), PackedVector2Array(), PackedInt32Array()],
		"ballast": [PackedVector3Array(), PackedVector3Array(), PackedVector2Array(), PackedInt32Array()]}
	var sv := PackedVector3Array()
	var sn := PackedVector3Array()
	var si := PackedInt32Array()
	var faces := PackedVector3Array()
	var thick := 0.9
	var prev := []
	for i in pts.size():
		var p := Vector3(pts[i][0], pts[i][2], pts[i][1])
		var t2: Vector2
		if i == 0:
			t2 = Vector2(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1])
		elif i == pts.size() - 1:
			t2 = Vector2(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])
		else:
			t2 = Vector2(pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1])
		t2 = t2.normalized()
		var n3 := Vector3(-t2.y, 0, t2.x)
		# Kurze Brücken über Gräben liegen im Geländemodell auf Straßenhöhe: Das Gelände (Gehwegpflaster) deckte
		# dort die Platte zu, die Fahrbahn auf der Brücke war nicht zu sehen. Liegt es bis 0,65 m über dem Deck,
		# kommt die Deckoberseite 5 cm darüber.
		var g_top := -INF
		for off: float in [-0.5, -0.25, 0.0, 0.25, 0.5]:
			g_top = maxf(g_top, terrain.height_at(p.x + n3.x * w * off, p.z + n3.z * w * off))
		if g_top > p.y - 0.1 and g_top < p.y + 0.65:
			p.y = g_top + 0.1
		# Querschnitt: Außenkante links, Bord links, Bord rechts, Außenkante rechts
		var cur := [p + n3 * (w * 0.5), p + n3 * (wc * 0.5), p - n3 * (wc * 0.5), p - n3 * (w * 0.5)]
		if i > 0:
			var up := Vector3(0, raise, 0)
			var d := Vector3(0, -thick, 0)
			if drive:
				var tw: Array = tops["walk"]
				var tr: Array = tops["road"]
				# Liegt direkt daneben eine zweite Fahrbahnplatte (getrennte Richtungsfahrbahnen einer Zufahrt), bleibt
				# die Seite dorthin Fahrbahn – sonst lag ein Kappenstreifen mitten zwischen den beiden Fahrbahnen
				var nb_l := _near_other_bridge((prev[0] + cur[0]) * 0.5, b, true)
				var nb_r := _near_other_bridge((prev[3] + cur[3]) * 0.5, b, true)
				if nb_l:
					_strip_quad(tr[0], tr[1], tr[2], tr[3], faces, prev[0], prev[1], cur[1], cur[0], Vector3.UP)
				else:
					_strip_quad(tw[0], tw[1], tw[2], tw[3], faces, prev[0] + up, prev[1] + up, cur[1] + up, cur[0] + up, Vector3.UP)
					_side_quad(sv, sn, si, faces, prev[1], cur[1], cur[1] + up, prev[1] + up, (prev[2] - prev[1]).normalized())
				_strip_quad(tr[0], tr[1], tr[2], tr[3], faces, prev[1], prev[2], cur[2], cur[1], Vector3.UP)
				if nb_r:
					_strip_quad(tr[0], tr[1], tr[2], tr[3], faces, prev[2], prev[3], cur[3], cur[2], Vector3.UP)
				else:
					_strip_quad(tw[0], tw[1], tw[2], tw[3], faces, prev[2] + up, prev[3] + up, cur[3] + up, cur[2] + up, Vector3.UP)
					_side_quad(sv, sn, si, faces, prev[2], cur[2], cur[2] + up, prev[2] + up, (prev[1] - prev[2]).normalized())
			else:
				var tw2: Array = tops["ballast" if is_rail else "walk"]
				_strip_quad(tw2[0], tw2[1], tw2[2], tw2[3], faces, prev[0], prev[3], cur[3], cur[0], Vector3.UP)
			# Unterseite
			_side_quad(sv, sn, si, faces, prev[3] + d, prev[0] + d, cur[0] + d, cur[3] + d, Vector3.DOWN)
			# Stirnseiten (Beton) bis Deckoberkante; Geländer darauf, außer wo eine Nachbarbrücke anschließt
			var ml: Vector3 = (prev[0] + cur[0]) * 0.5
			var mr: Vector3 = (prev[3] + cur[3]) * 0.5
			_side_quad(sv, sn, si, faces, prev[0] + d, cur[0] + d, cur[0] + up, prev[0] + up, (prev[0] - prev[3]).normalized())
			_side_quad(sv, sn, si, faces, prev[3] + up, cur[3] + up, cur[3] + d, prev[3] + d, (prev[3] - prev[0]).normalized())
			var inl: Vector3 = (prev[3] - prev[0]).normalized() * 0.15
			var upv := Vector3(0, raise, 0)
			if not _near_other_bridge(ml, b) and not _rail_on_road(ml + upv) and not _rail_on_road(prev[0] + upv) \
					and not _rail_on_road(cur[0] + upv):
				_slab_rails.append([prev[0].x + inl.x, prev[0].z + inl.z, cur[0].x + inl.x, cur[0].z + inl.z,
					(prev[0].y + cur[0].y) * 0.5 + raise, "steel", "#8c9294" if drive else "#7a7f84", 1.1])
			if not _near_other_bridge(mr, b) and not _rail_on_road(mr + upv) and not _rail_on_road(prev[3] + upv) \
					and not _rail_on_road(cur[3] + upv):
				_slab_rails.append([prev[3].x - inl.x, prev[3].z - inl.z, cur[3].x - inl.x, cur[3].z - inl.z,
					(prev[3].y + cur[3].y) * 0.5 + raise, "steel", "#8c9294" if drive else "#7a7f84", 1.1])
		prev = cur
	var mesh := ArrayMesh.new()
	for key in ["road", "walk", "ballast"]:
		var arrs: Array = tops[key]
		if (arrs[0] as PackedVector3Array).is_empty():
			continue
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = arrs[0]
		arr[Mesh.ARRAY_NORMAL] = arrs[1]
		arr[Mesh.ARRAY_TEX_UV] = arrs[2]
		arr[Mesh.ARRAY_INDEX] = arrs[3]
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		Ladetakt.netz(arr)
		mesh.surface_set_material(mesh.get_surface_count() - 1,
			deck_mat if key == "road" else (_ballast_mat() if key == "ballast" else _walk_mat()))
	if not sv.is_empty():
		var sides := {}
		BridgeParts.slab_sides(sides, sv, sn)
		BridgePen.flush(sides, self, BridgeParts.concrete(), 0.0)
	if mesh.get_surface_count() == 0:
		return
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	add_child(mi)
	var body := StaticBody3D.new()
	body.collision_layer = 1
	body.set_meta("kind", "slab:%d" % int(b["id"]))
	var cs := CollisionShape3D.new()
	var sh := ConcavePolygonShape3D.new()
	sh.backface_collision = true
	sh.set_faces(faces)
	cs.shape = sh
	body.add_child(cs)
	mi.add_child(body)
	if _gen_piers and not city.get("bridge_arches", {}).has("gpiers"):
		_piers(pts, w, thick, "slab:%d" % int(b["id"]))


func _rail_on_road(p: Vector3) -> bool:
	## Geländer einer Plattenbrücke stünde in einer Fahrbahn auf gleicher Höhe (Fußgängersteg neben/auf der Straße,
	## Seitenstraße an der Brücke) -> weglassen
	if index == null:
		return false
	var hit: Dictionary = index.nearest(p.x, p.z, 12.0)
	if hit.is_empty() or bool(hit.get("bridge", false)):
		return false
	var rd: Dictionary = hit["road"]
	var d := Vector2(float(hit["px"]) - p.x, float(hit["pz"]) - p.z).length()
	return d < float(rd.get("width", 4.0)) * 0.5 - 0.1 and absf(float(hit["py"]) - p.y) < 1.5


func _near_other_bridge(p: Vector3, self_b: Dictionary, only_drive := false) -> bool:
	## Brüstung weglassen, wo eine andere Brücke (Nachbarfahrbahn, Gehweg) direkt anschließt.
	for ob in city["bridges"]:
		if ob == self_b or (only_drive and String(ob.get("kind", "")) != "drive"):
			continue
		var op: Array = ob["pts"]
		var hw: float = maxf(float(ob["width"]), 2.5) * 0.5 + 0.8
		for i in op.size() - 1:
			var ax: float = op[i][0]
			var az: float = op[i][1]
			var dx: float = op[i + 1][0] - ax
			var dz: float = op[i + 1][1] - az
			var l2 := dx * dx + dz * dz
			if l2 < 0.01:
				continue
			var t := clampf(((p.x - ax) * dx + (p.z - az) * dz) / l2, 0.0, 1.0)
			var qx := ax + dx * t
			var qz := az + dz * t
			if (p.x - qx) * (p.x - qx) + (p.z - qz) * (p.z - qz) < hw * hw:
				var qy: float = lerpf(float(op[i][2]), float(op[i + 1][2]), t)
				if absf(qy - p.y) < 3.0:
					return true
	return false


func _piers(pts: Array, w: float, thick: float, src := "") -> void:
	## Pfeiler alle ~30 m, wenn die Fahrbahn deutlich über dem Boden liegt (nur alte Daten ohne "gpiers").
	var total := 0.0
	for i in pts.size() - 1:
		total += Vector2(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]).length()
	if total < 40.0:
		return
	var n := int(total / 30.0)
	var spacing := total / float(n + 1)
	var list: Array = []
	for k in range(1, n + 1):
		var target := spacing * k
		var acc := 0.0
		for i in pts.size() - 1:
			var a := Vector3(pts[i][0], pts[i][2], pts[i][1])
			var b := Vector3(pts[i + 1][0], pts[i + 1][2], pts[i + 1][1])
			var l := Vector2(b.x - a.x, b.z - a.z).length()
			if acc + l >= target:
				var p := a.lerp(b, (target - acc) / maxf(l, 0.001))
				var gy := terrain.height_at(p.x, p.z)
				if p.y - thick - gy >= 1.5:
					list.append([p.x, p.z, atan2(b.x - a.x, b.z - a.z), w * 0.55, p.y - thick, gy - 2.5, 2.4])
				break
			acc += l
	if not list.is_empty():
		_static_faces(BridgeParts.piers(self, list, true, terrain), "pier:" + src)


func _strip_quad(verts: PackedVector3Array, norms: PackedVector3Array, uvs: PackedVector2Array, idx: PackedInt32Array, faces: PackedVector3Array, a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3) -> void:
	var k := verts.size()
	for p in [a, b, c, d]:
		verts.append(p)
		norms.append(n)
		uvs.append(Vector2(p.x, p.z) * 0.25)
	_two_tris(verts, idx, faces, k, n)


func _side_quad(sv: PackedVector3Array, sn: PackedVector3Array, si: PackedInt32Array, faces: PackedVector3Array, a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3) -> void:
	var k := sv.size()
	for p in [a, b, c, d]:
		sv.append(p)
		sn.append(n)
	_two_tris(sv, si, faces, k, n)


static func _two_tris(verts: PackedVector3Array, idx: PackedInt32Array, faces: PackedVector3Array, k: int, n: Vector3) -> void:
	## Viereck aus den vier Punkten ab k. Jedes Dreieck wird für sich ausgerichtet: An engen Knicken von Stegen überschlägt
	## sich der Querschnitt, dann liegt nur eines der beiden verkehrt und zöge das andere mit.
	for t: Array in [[k, k + 1, k + 2], [k, k + 2, k + 3]]:
		if (verts[t[1]] - verts[t[0]]).cross(verts[t[2]] - verts[t[0]]).dot(n) > 0.0:
			t = [t[0], t[2], t[1]]
		idx.append_array(t)
		for i: int in t:
			faces.append(verts[i])


func _street_bed(curbs: Array, cells: Dictionary) -> void:
	## Bordstein, Rinne, angehobener Gehwegstreifen und Asphaltflicken, gezeichnet mit dem Geländematerial
	## (shaders/terrain.gdshader: COLOR.b = Bauteil, UV = längs/quer zur Straße), damit Belag, Schmutz und Nässe
	## durchlaufen. Je 125-m-Zelle ein Netz.
	_curbs(curbs, cells)
	for r in city["roads"]:
		_patches(r, cells)
	for st: Dictionary in terrain.stairs:
		_grand_stairs(st, cells)


func _flush_bed(cells: Dictionary) -> void:
	for key: Vector2i in cells:
		var b: Dictionary = cells[key]
		if (b["i"] as PackedInt32Array).is_empty():
			continue                      # Linie endet genau hinter der Zellgrenze: nur ein einzelner Querschnitt
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = b["v"]
		arr[Mesh.ARRAY_NORMAL] = b["n"]
		arr[Mesh.ARRAY_COLOR] = b["c"]
		arr[Mesh.ARRAY_TEX_UV] = b["uv"]
		arr[Mesh.ARRAY_TEX_UV2] = b["uv2"]
		arr[Mesh.ARRAY_INDEX] = b["i"]
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		Ladetakt.netz(arr)
		mesh.surface_set_material(0, terrain.material)
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		mi.visibility_range_end = RenderUtil.cell_range(260.0, RenderUtil.mesh_half(mesh))
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		add_child(mi)


func _bed_cell(cells: Dictionary, x: float, z: float) -> Dictionary:
	var key := _cell2(x, z)
	if not cells.has(key):
		cells[key] = {"v": PackedVector3Array(), "n": PackedVector3Array(), "c": PackedColorArray(),
			"uv": PackedVector2Array(), "uv2": PackedVector2Array(), "i": PackedInt32Array()}
	return cells[key]


func _grand_stairs(st: Dictionary, cells: Dictionary) -> void:
	## Freitreppe in voller Breite aus Granitblockstufen (Bauteil Bordstein: Stoßfugen, abgestoßene Kanten).
	## walls.gd baut dieselbe Treppe höchstens 8 m breit: Die Linie wird dort zur Schleife (Anfang = Ende), damit
	## überspringt es sie wegen fehlenden Höhenunterschieds, kennt aber weiterhin beide Endpunkte.
	var a: Vector2 = st["a"]
	var t: Vector2 = st["t"]
	var L: float = st["l"]
	var y0: float = st["y0"]
	var dy := float(st["y1"]) - y0
	if dy < 0.0:
		a += t * L                          # immer von unten nach oben bauen
		t = -t
		y0 += dy
		dy = -dy
	for s0 in city.get("steps", []):
		var sp: Array = s0["pts"]
		if sp.size() == 2 and (Vector2(sp[0][0], sp[0][1]).distance_to(a) < 0.1 or Vector2(sp[1][0], sp[1][1]).distance_to(a) < 0.1):
			sp.append(sp[0])
	var n := clampi(int(round(dy / 0.155)), 2, 90)
	var rise := dy / float(n)
	var run := L / float(n)
	var rt := Vector2(-t.y, t.x)
	var hw: float = st["hw"]
	var nv := maxi(1, int(ceil(hw * 2.0 / 4.0)))
	var ang := atan2(rt.y, rt.x)
	var back := Vector3(-t.x, 0.0, -t.y)
	var b := _bed_cell(cells, a.x + t.x * L * 0.5, a.y + t.y * L * 0.5)
	for i in n:
		var top := y0 + rise * float(i + 1)
		var q0 := a + t * (run * float(i))
		var q1 := a + t * (run * float(i + 1) + 0.02)
		# [Lage, Höhe, Normale, v, Höhe in der Ansichtsfläche]: Setzstufe, gefaste Kante, Auftritt
		var rows := [[q0, top - rise - 0.02, back, -0.02, 0.15], [q0, top - 0.012, back, rise - 0.012, 0.9],
			[q0 + t * 0.012, top, (back + Vector3.UP * 1.4).normalized(), rise, 1.0],
			[q0 + t * 0.05, top, Vector3.UP, rise + 0.04, 1.0], [q1, top, Vector3.UP, rise + run, 0.55]]
		var k: int = b["v"].size()
		for j in nv + 1:
			var o := lerpf(-hw, hw, float(j) / float(nv))
			for rw: Array in rows:
				var q: Vector2 = rw[0]
				b["v"].append(Vector3(q.x + rt.x * o, rw[1], q.y + rt.y * o))
				b["n"].append(rw[2])
				b["c"].append(Color(0.0, 1.0, 1.0, 0.72))
				b["uv"].append(Vector2((o + hw) / 1.6 + float(i % 3) * 0.37, float(rw[3])))    # Blöcke 1,6 m, versetzt
				b["uv2"].append(Vector2(ang, float(rw[4])))
		for j in nv:
			for m: int in [0, 1, 2, 3]:
				var p0 := k + j * 5 + m
				var p1 := p0 + 5
				b["i"].append_array([p0, p0 + 1, p1, p0 + 1, p1 + 1, p1])


func _patches(r: Dictionary, cells: Dictionary) -> void:
	## Aufbrüche: rechteckige Flicken, Leitungsgräben längs und quer, Arbeitsnaht nahe der Mitte. Echte Rechtecke in
	## Straßenrichtung statt der Kleckse aus der Bodenmaske; Verteilung fest je Straße (Zufall aus der OSM-Nummer).
	var cls := String(r["cls"])
	var w := float(r["width"])
	if bool(r["bridge"]) or w < 3.0 or String(r.get("surf", "")) != "" or cls in ["track", "motorway", "motorway_link", "trunk"]:
		return
	var pts: Array = r["pts"]
	var P := PackedVector2Array()
	for q in pts:
		P.append(Vector2(q[0], q[1]))
	var lens := PackedFloat32Array([0.0])
	for i in range(1, P.size()):
		lens.append(lens[i - 1] + P[i].distance_to(P[i - 1]))
	var L := lens[lens.size() - 1]
	if L < 14.0:
		return
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(int(r["id"]))
	var hw := w * 0.5 - 0.35
	var s := rng.randf_range(4.0, 40.0)
	while s < L - 6.0:
		var kind := rng.randf()
		var tone := rng.randf_range(0.62, 0.92) if rng.randf() < 0.75 else rng.randf_range(1.02, 1.16)
		if kind < 0.45:
			var pw := rng.randf_range(0.9, minf(2.8, w * 0.4))
			var o := rng.randf_range(-hw, hw - pw)
			_ribbon(cells, P, lens, s, minf(s + rng.randf_range(1.0, 5.0), L - 1.0), o, o + pw, tone)
		elif kind < 0.72:
			# Leitungsgraben quer: von Bord zu Bord oder bis zur Mitte
			var full := rng.randf() < 0.6
			_ribbon(cells, P, lens, s, s + rng.randf_range(0.6, 1.1), -hw, hw if full else 0.0, tone)
		else:
			var pw := rng.randf_range(0.7, 1.2)
			var o := rng.randf_range(-hw, hw - pw)
			_ribbon(cells, P, lens, s, minf(s + rng.randf_range(10.0, 34.0), L - 1.0), o, o + pw, tone)
		s += rng.randf_range(16.0, 75.0)
	if w > 5.5 and rng.randf() < 0.7:
		var a := rng.randf_range(0.0, L * 0.3)
		var c := rng.randf_range(-0.35, 0.35)
		_ribbon(cells, P, lens, a, minf(a + rng.randf_range(25.0, 120.0), L - 0.5), c - 0.03, c + 0.03, 1.0)


func _ribbon(cells: Dictionary, P: PackedVector2Array, lens: PackedFloat32Array, s0: float, s1: float, o0: float, o1: float, tone: float) -> void:
	## Flicken von s0 bis s1 längs und o0 bis o1 quer zur Achse, dem Geländeraster folgend (1 m)
	var size := Vector2(s1 - s0, o1 - o0)
	if size.x < 0.4:
		return
	var nu := maxi(1, int(ceil(size.x / 1.0)))
	var nv := maxi(1, int(ceil(size.y / 1.0)))
	var b := {}
	var prev := -1
	var seg := 0
	for i in nu + 1:
		var u := size.x * float(i) / float(nu)
		while seg < P.size() - 2 and lens[seg + 1] < s0 + u:
			seg += 1
		var t := (P[seg + 1] - P[seg]).normalized()
		var q := P[seg] + t * (s0 + u - lens[seg])
		var rt := Vector2(-t.y, t.x)
		var mid := q + rt * (o0 + o1) * 0.5
		var a0 := q + rt * o0
		var a1 := q + rt * o1
		if not (terrain.asphalt_at(mid.x, mid.y) and terrain.asphalt_at(a0.x, a0.y) and terrain.asphalt_at(a1.x, a1.y)):
			prev = -1                       # Einmündung, Insel, Gleis oder kreuzende Pflasterstraße: Flicken endet hier
			continue
		if i == 0 or prev < 0:
			b = _bed_cell(cells, q.x, q.y)
		var k: int = b["v"].size()
		for j in nv + 1:
			var v := size.y * float(j) / float(nv)
			var x := q + rt * (o0 + v)
			b["v"].append(Vector3(x.x, terrain.road_at(x.x, x.y) + 0.006, x.y))
			b["n"].append(Vector3.UP)
			b["c"].append(Color(0.0, 1.0, 0.25, tone))
			b["uv"].append(Vector2(u, v))
			b["uv2"].append(size)
		if prev >= 0:
			for j in nv:
				b["i"].append_array([prev + j, k + j, prev + j + 1, prev + j + 1, k + j, k + j + 1])
		prev = k


func _curbs(curbs: Array, cells: Dictionary) -> void:
	## Bordstein, Rinne und Gehwegstreifen aus den Linien von CurbLines. Querschnitt von der Fahrbahn aus: Rinne 30 cm,
	## Ansichtsfläche mit Anlauf und gebrochener Kante, Oberseite 16 cm, Gehwegstreifen bis 3 m auf Geländehöhe auslaufend.
	for c in curbs:
		var p: PackedVector2Array = c["p"]
		var n: PackedVector2Array = c["n"]
		var y: PackedFloat32Array = c["y"]
		var h: PackedFloat32Array = c["h"]
		var d: PackedFloat32Array = c["d"]
		var e: PackedFloat32Array = c["e"]
		var isl: PackedByteArray = c["isl"]
		var m := p.size()
		var u := 0.0
		var ang := 0.0
		var prev := -1                    # erster Knotenindex des vorigen Querschnitts in der aktuellen Zelle
		var last_key := Vector2i(1 << 30, 0)
		var b := {}
		for i in m:
			var t := Vector2(-n[i].y, n[i].x)          # Laufrichtung: Gehweg liegt links
			var a1 := atan2(t.y, t.x)
			ang = a1 if i == 0 else ang + wrapf(a1 - ang, -PI, PI)
			if i > 0:
				u += p[i].distance_to(p[i - 1])
			var key := _cell2(p[i].x, p[i].y)
			if key != last_key:
				if prev >= 0:
					# Querschnitt noch in die alte Zelle, damit an der Zellgrenze keine Lücke bleibt
					_curb_section(b, prev, p[i], n[i], y[i], h[i], d[i], e[i], isl[i] > 0, u, ang)
				b = _bed_cell(cells, p[i].x, p[i].y)
				last_key = key
				prev = -1
			prev = _curb_section(b, prev, p[i], n[i], y[i], h[i], d[i], e[i], isl[i] > 0, u, ang)


const SEC := 11                # Knoten je Querschnitt
# Bauteil je Knoten (COLOR.b: 0,5 Rinne, 1 Bordstein, 0 Gehwegstreifen), für alle Querschnitte gleich
static var _sec_col := PackedColorArray([Color(0, 1, 0.5, 0.5), Color(0, 1, 0.5, 0.5), Color(0, 1, 1, 0.5), Color(0, 1, 1, 0.5),
	Color(0, 1, 1, 0.5), Color(0, 1, 1, 0.5), Color(0, 1, 1, 0.5), Color(0, 1, 0, 1), Color(0, 1, 0, 1), Color(0, 1, 0, 1), Color(0, 1, 0, 1)])


func _curb_section(b: Dictionary, prev: int, p: Vector2, n: Vector2, y: float, h: float, d: float, e: float, isl: bool, u: float, ang: float) -> int:
	var v: PackedVector3Array = b["v"]
	var k := v.size()
	var nx := n.x
	var nz := n.y
	var px := p.x
	var pz := p.y
	var up := Vector3.UP
	var out := Vector3(-nx, 0.0, -nz)
	var top := y + h
	var bev := minf(0.018, h * 0.4)
	# quer ab Bordsteinkante: Rinne (−0,30 und 0), Ansichtsfläche mit Anlauf, gebrochene Kante, Oberseite bis 16 cm
	# Die Rinne liegt knapp 2 cm über der Bordlinie: Das Gelände daneben kennt nur Rasterpunkte je Meter und kommt der Quer-
	# neigung wegen am Bord bis zu 1 cm höher heraus, mit 6 mm Abstand fehlten auf Straßen mit Gefälle ganze Steinreihen
	v.append(Vector3(px - nx * 0.30, y + 0.018, pz - nz * 0.30))
	v.append(Vector3(px, y + 0.017, pz))
	v.append(Vector3(px, y - 0.03, pz))
	v.append(Vector3(px + nx * 0.008, top - bev, pz + nz * 0.008))
	v.append(Vector3(px + nx * (0.008 + bev), top, pz + nz * (0.008 + bev)))
	v.append(Vector3(px + nx * 0.05, top, pz + nz * 0.05))
	v.append(Vector3(px + nx * 0.16, top, pz + nz * 0.16))
	var q := terrain.apron_profile(p, n, top, d, e, isl)
	var o1 := q[1]
	var o2 := q[2]
	var dd := q[3]
	v.append(Vector3(px + nx * 0.16, q[4], pz + nz * 0.16))
	v.append(Vector3(px + nx * o1, q[5], pz + nz * o1))
	v.append(Vector3(px + nx * o2, q[6], pz + nz * o2))
	v.append(Vector3(px + nx * dd, q[7], pz + nz * dd))
	b["n"].append_array(PackedVector3Array([up, up, out, out, Vector3(-nx, 1.2, -nz).normalized(), up, up, up, up, up, up]))
	b["c"].append_array(_sec_col)
	b["uv"].append_array(PackedVector2Array([Vector2(u, -0.30), Vector2(u, 0.0), Vector2(u, -0.03), Vector2(u, h - bev), Vector2(u, h),
		Vector2(u, h + 0.03), Vector2(u, h + 0.14), Vector2(u, 0.16), Vector2(u, o1), Vector2(u, o2), Vector2(u, dd)]))
	var a0 := Vector2(ang, 0.0)
	var a1 := Vector2(ang, 1.0)
	b["uv2"].append_array(PackedVector2Array([a0, a0, a0, Vector2(ang, 0.9), a1, a1, a1, a0, a0, a0, a0]))
	if prev >= 0:
		var ix: PackedInt32Array = b["i"]
		for s: int in [0, 2, 3, 4, 5, 7, 8, 9]:
			var a := prev + s
			var c := k + s
			ix.append_array([a, a + 1, c, c, a + 1, c + 1])
	return k


func _bridge_arches(data: Dictionary) -> void:
	## Bögen historischer Brücken, Pfeiler und Stahltragwerke (tools/bridge_arches.py). Die Kollision entsteht aus
	## den Pipelinedaten, das Sichtbare bauen BridgeMasonry (Sandstein) und BridgeParts (Beton, Stahl) daraus neu auf.
	# piers: recherchierte Feldgrenzen; gpiers: Standardpfeiler. [x, z, yaw, breite, oben, unten, (dicke)]
	# Breite = sichtbare Breite (Pipeline spart Verkehrsbänder darunter aus; alte Daten: volle Brückenbreite × 0,85)
	var list: Array = data.get("piers", []) + data.get("gpiers", [])
	var rim := BridgeMasonry.rail_rim(city.get("bridge_meshes", []))
	if not list.is_empty():
		var rail := BridgeMasonry.rail_piers(self, list, rim)
		if not rail.is_empty():
			_static_faces(rail, "arch_pier_stone")
		_static_faces(BridgeParts.piers(self, list, data.has("gpiers"), terrain), "arch_pier")
	for gr in data.get("groups", []):
		# Blechträger/Gussstützen (Stahl, Farbe je Brücke) und Betonstirn erneuerter Überbauten
		if (gr.get("tris", []) as Array).size() < 9:
			continue
		gr = BridgeMasonry.rail_girder(self, gr, rim)
		BridgeParts.group(self, gr, terrain)
		_static_faces(_faces_of(gr["tris"]), "girder")
	var steel: Dictionary = data.get("steel", {})
	if (steel.get("tris", []) as Array).size() >= 9:
		BridgeParts.steel_group(self, steel)
		_static_faces(_faces_of(steel["tris"]), "steel")
	var t: Array = data.get("tris", [])
	if t.size() >= 9:
		BridgeMasonry.build(self, data, terrain.data_dir.trim_suffix("/").get_file())
		_static_faces(BridgeMasonry.fit_faces(_faces_of(t)) + _faces_of(data.get("kz_tris", [])) + BridgeMasonry.aug_floor(data), "arch")
	_static_faces(BridgeMasts.build(self, city) + BridgeMasts.catenary(self, city), "mast")


const BODY_FACES := 3000                   # Dreiecke je Kollisionskörper


static func _faces_of(t: Array) -> PackedVector3Array:
	var f := PackedVector3Array()
	f.resize(t.size() / 3)
	for i in f.size():
		f[i] = Vector3(t[i * 3], t[i * 3 + 1], t[i * 3 + 2])
	return f


func _static_faces(faces: PackedVector3Array, kind: String) -> void:
	## Kollision für Brückenbauteile, die bisher nur sichtbar waren (Bögen, Pfeiler, Stahlüberbau)
	## Die Physik baut das Netz eines Körpers erst beim Einhängen im Hauptfaden: Ein einzelner Körper der Kachel 410_5656 hielt
	## ein Bild 25 ms auf. In Stücken verteilt World._attach die Arbeit auf mehrere Bilder.
	for at in range(0, faces.size() - 2, BODY_FACES * 3):
		var body := StaticBody3D.new()
		body.collision_layer = 1
		body.set_meta("kind", kind)
		var cs := CollisionShape3D.new()
		var sh := ConcavePolygonShape3D.new()
		sh.backface_collision = true
		sh.set_faces(faces if faces.size() <= BODY_FACES * 3 else faces.slice(at, at + BODY_FACES * 3))
		cs.shape = sh
		body.add_child(cs)
		add_child(body)
