class_name Buildings
extends Node3D
## Gebäude: Wände (Fassaden-Shader mit Stilen), Dächer, Gesims/Sockel, Gauben, Kollision.
## Zusammengefasst in 250-m-Zellen.

const CELL := 250.0
const DECO_CELL := 125.0

var facade_mat: ShaderMaterial
var roof_mat: ShaderMaterial
var trim_mat: ShaderMaterial
var world_half := 1000.0
var count := 0
var terrain: Node                 # optional vor build() setzen; sonst wird das Höhenraster aus der Kacheldatei gelesen
var passages: Array = []          # city["passages"]: Durchfahrten durch Gebäude (vor build() setzen)
var _pass_by_b := {}             # Bauteil-id -> Durchfahrten, die seine Wände queren (Öffnungen)
var _tun_by_b := {}              # Bauteil-id -> Durchfahrten, deren Tunnel es zeichnet
var roads: Array = []             # city["roads"] (vor build() setzen): Haustüren zeigen dann zur Straße statt an die längste Wand
var _road_grid := {}              # Rasterzelle (32 m) -> [[a, b], ...] befahrene Straßen ohne Zufahrten
var shops: Array = []             # city["life"]["shops"] (vor build() setzen)
var _shops_by_b := {}
var _signs := {}                  # Zelle -> FacadeSigns.Net (Schilder, Markisen, Praxisschilder)
var _plates := {}                 # gid -> Namen der Praxen und Kanzleien im Haus, sie bekommen kein Schaufenster
var _shop_dirs := {}           # gid -> Außenrichtungen der Wände mit eingetragenen Läden
var _deco := {}                   # [Modell, Zelle] -> Array[Transform3D] (Balkone, Loggien, Portale)
var haustueren: Array = []        # [Kennung des Hauses, Fußpunkt, Wandnormale]: Vorgärten legen Weg und Pforte danach, liest und leert der Aufrufer
var _relief := {}                 # [Modell, Zelle] -> [Array[Transform3D], Array[Color]] (FacadeRelief)
var _bays: Array = []             # Erker, Türme, Zwerchhäuser des laufenden Gebäudes: [Plan, CUSTOM2, CUSTOM3, Wandstück, Angaben] (FacadeBays)
var _zwerch: Array = []           # gebaute Zwerchhäuser: [Mitte, Wandrichtung, halbe Breite], dort keine Gauben
const SHOP_CATS := ["food", "super", "fashion", "service", "home", "gastro", "bank", "health", "culture", "hotel", "other", "vacant"]
const NO_WMIN := -1000.0
const DECO_GROUP := "fassadendeko"
static var detail := 1.0          # Faktor auf die Sichtweite der Bauteile, siehe set_quality

var tile_key := ""           # Kachel (für Fotofassaden: dort keine Balkone/Türen davorsetzen)
var _gnd: BuildingFix.Ground


static func _imported(path: String) -> bool:
	## Ist das Bild wirklich importiert? ResourceLoader.exists reicht nicht, es meldet schon bei einer einzelnen .import-Datei true.
	var cfg := ConfigFile.new()
	if cfg.load(path + ".import") != OK or not cfg.has_section("remap"):
		return false
	for k in cfg.get_section_keys("remap"):
		if k.begins_with("path") and FileAccess.file_exists(str(cfg.get_value("remap", k))):
			return true
	return false


func build(blds: Array, noise: ImageTexture) -> void:
	# Materialien sind für alle Kacheln gleich -> einmal bauen, dann geteilt (TexLib-Cache)
	facade_mat = TexLib.get_shared("bld_facade") as ShaderMaterial
	if facade_mat == null:
		var fm := ShaderMaterial.new()
		fm.shader = load("res://shaders/facade.gdshader")
		fm.set_shader_parameter("wall_alb", load("res://assets/textures/facade/walls_alb.jpg"))
		fm.set_shader_parameter("wall_nrh", load("res://assets/textures/facade/walls_nrh.jpg"))
		fm.set_shader_parameter("room_tex", load("res://assets/textures/facade/rooms.jpg"))
		# Ohne Möbelbild bleiben die Räume leer (Standardwert im Shader: Alpha 1 = nichts)
		if _imported("res://assets/textures/facade/rooms_fg.png") and _imported("res://assets/textures/facade/rooms_depth.png"):
			fm.set_shader_parameter("room_fg", load("res://assets/textures/facade/rooms_fg.png"))
			fm.set_shader_parameter("room_dep", load("res://assets/textures/facade/rooms_depth.png"))
		fm.set_shader_parameter("noise_tex", noise)
		if ResourceLoader.exists("res://assets/textures/street/graffiti.png"):
			fm.set_shader_parameter("graffiti_atlas", load("res://assets/textures/street/graffiti.png"))
			fm.set_shader_parameter("has_graffiti", true)
		facade_mat = TexLib.shared_material("bld_facade", fm) as ShaderMaterial

	roof_mat = TexLib.get_shared("bld_roof") as ShaderMaterial
	if roof_mat == null:
		var rm := ShaderMaterial.new()
		rm.shader = load("res://shaders/roof.gdshader")
		rm.set_shader_parameter("roof_alb", load("res://assets/textures/facade/roofs_alb.jpg"))
		rm.set_shader_parameter("roof_nrh", load("res://assets/textures/facade/roofs_nrh.jpg"))
		rm.set_shader_parameter("noise_tex", noise)
		roof_mat = TexLib.shared_material("bld_roof", rm) as ShaderMaterial

	# Gesims/Sockel/Tunnel: gleiche Oberflächen wie die Wand, Farbe und Oberfläche über Vertexfarbe
	trim_mat = FacadeRelief.trim_material()

	_gnd = BuildingFix.load_ground(tile_key, terrain)
	StadtteilProfil.apply(blds, tile_key)      # Aussehen je Stadtteil (tools/stadtteile), muss vor BuildingFix stehen
	BuildingFix.run(blds, _gnd, tile_key)
	_index_roads()
	_index_heights(blds)

	_pass_by_b.clear()
	_tun_by_b.clear()
	for ps in passages:
		var owner: String = str(ps["b"])
		if not _tun_by_b.has(owner):
			_tun_by_b[owner] = []
		_tun_by_b[owner].append(ps)
		var ids: Array = ps.get("bs", [ps["b"]])
		for bid in ids:
			var k: String = str(bid)
			if not _pass_by_b.has(k):
				_pass_by_b[k] = []
			_pass_by_b[k].append(ps)
	_passage_heights(blds)
	_passage_ends(blds)
	_shops_by_b.clear()
	_shop_dirs.clear()
	_plates.clear()
	for sh in shops:
		var bid: String = str(sh[0])
		var sign_text := FacadeSigns.sign_text(sh)
		if FacadeSigns.is_practice(sign_text, String(sh[9])):
			var home := bid.rsplit("_", true, 1)[0]
			if not _plates.has(home):
				_plates[home] = []
			if not (_plates[home] as Array).has(sign_text):       # drei Zahnärzte im Haus: ein Schild
				(_plates[home] as Array).append(sign_text)
			continue
		if not _shops_by_b.has(bid):
			_shops_by_b[bid] = []
		var gid := bid.rsplit("_", true, 1)[0]
		if not _shop_dirs.has(gid):
			_shop_dirs[gid] = []
		(_shop_dirs[gid] as Array).append(Vector2(sh[5], sh[6]))
		_shops_by_b[bid].append([Vector2(sh[1], sh[2]), Vector2(sh[3], sh[4]), float(SHOP_CATS.find(String(sh[9])) + 1), sign_text, int(sh[10]) == 1])
	_deco.clear()
	_relief.clear()
	var cells := {}
	for b in blds:
		var p: Array = b["pos"]
		var key := Vector2i(floori((p[0] + world_half) / CELL), floori((p[1] + world_half) / CELL))
		if not cells.has(key):
			cells[key] = []
		cells[key].append(b)
	for key in cells:
		_build_cell(key, cells[key])
	_flush_deco()
	count = blds.size()
	_gnd = null                    # Höhenraster (16 MB) nicht festhalten
	_hgrid = PackedFloat32Array()
	if not _label_specs.is_empty():
		Nahtexte.an(self, _label_specs, _schrift)


static func _front_normal(a: Vector3, b: Vector3, c: Vector3) -> Vector3:
	# Godot: Vorderseite = im Uhrzeigersinn; Rechte-Hand-Normale zeigt von der Vorderseite weg.
	return -(b - a).cross(c - a)


## Sammler für einen Mesh-Abschnitt
class Surf:
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var c := PackedColorArray()
	var uv := PackedVector2Array()
	var uv2 := PackedVector2Array()
	var t := PackedFloat32Array()
	var i := PackedInt32Array()
	var faces := PackedVector3Array()
	var collide := false
	# Fassadenplan je Vertex (CUSTOM0..3, Belegung siehe shaders/facade.gdshader); für alle Ecken eines Stücks gleich
	var cu0 := PackedFloat32Array()
	var cu1 := PackedFloat32Array()
	var cu2 := PackedFloat32Array()
	var cu3 := PackedFloat32Array()
	var cur0 := Vector4.ZERO
	var cur1 := Vector4.ZERO
	var cur2 := Vector4.ZERO
	var cur3 := Vector4.ZERO
	var plan := false
	var opp := 1.0             # Häuserzeile gegenüber für das Spiegelbild der Scheiben (Buildings._opposite), 1 = unbekannt

	func _custom(cnt: int) -> void:
		var q0 := PackedFloat32Array([cur0.x, cur0.y, cur0.z, cur0.w])
		var q1 := PackedFloat32Array([cur1.x, cur1.y, cur1.z, cur1.w])
		var q2 := PackedFloat32Array([cur2.x, cur2.y, cur2.z, cur2.w])
		var q3 := PackedFloat32Array([cur3.x, cur3.y, cur3.z, cur3.w])
		for _j in cnt:
			cu0.append_array(q0)
			cu1.append_array(q1)
			cu2.append_array(q2)
			cu3.append_array(q3)

	func tri(p0: Vector3, p1: Vector3, p2: Vector3, nrm: Vector3, col: Color, uvs: Array, uv2v: Vector2, tang: Vector3) -> void:
		var k := v.size()
		if plan:
			col.a = opp
		var pts := [p0, p1, p2]
		for q in 3:
			v.append(pts[q])
			n.append(nrm)
			c.append(col)
			uv.append(uvs[q])
			uv2.append(uv2v)
			t.append_array([tang.x, tang.y, tang.z, -1.0])
		if plan:
			_custom(3)
		var o := [0, 1, 2]
		if Buildings._front_normal(p0, p1, p2).dot(nrm) < 0.0:
			o = [0, 2, 1]
		for a in o:
			i.append(k + a)
			if collide:
				faces.append(pts[a])

	func fade(f0: float, f1: float, f2: float, f3: float) -> void:
		## Helligkeit je Ecke des zuletzt gesetzten Vierecks
		var k := c.size() - 4
		var f := [f0, f1, f2, f3]
		for q in 4:
			var x := c[k + q]
			c[k + q] = Color(x.r * f[q], x.g * f[q], x.b * f[q], x.a)

	func quad(p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3, nrm: Vector3, col: Color, uvs: Array, uv2v: Vector2, tang: Vector3) -> void:
		var k := v.size()
		if plan:
			col.a = opp
		var pts := [p0, p1, p2, p3]
		for q in 4:
			v.append(pts[q])
			n.append(nrm)
			c.append(col)
			uv.append(uvs[q])
			uv2.append(uv2v)
			t.append_array([tang.x, tang.y, tang.z, -1.0])
		if plan:
			_custom(4)
		var tri1 := [0, 1, 2]
		var tri2 := [0, 2, 3]
		if Buildings._front_normal(p0, p1, p2).dot(nrm) < 0.0:
			tri1 = [0, 2, 1]
			tri2 = [0, 3, 2]
		for a in tri1 + tri2:
			i.append(k + a)
			if collide:
				faces.append(pts[a])


static func _pack(c: Color) -> float:
	## Farbe (sRGB, 8 Bit je Kanal) in eine Gleitkommazahl: 24 Bit bleiben exakt
	return float(c.r8 + c.g8 * 256 + c.b8 * 65536)


func _runs(b: Dictionary, p: Dictionary, ri: int, grounded: bool) -> Array:
	## Zerlegt einen Ring in Wandzüge (gerade oder schwach gekrümmt, gleiche Nachbarschaft) und passt je Zug das
	## Fensterraster ein: ganze Zahl von Achsen, gleiche Randabstände, kein Fenster wird von der Hausecke angeschnitten.
	var ring: Array = b["rings"][ri]
	var n := ring.size()
	var pts := PackedVector2Array()
	for q in ring:
		pts.append(Vector2(q[0], q[1]))
	var area := 0.0
	for i in n:
		area += pts[i].cross(pts[(i + 1) % n])
	var rev := (area > 0.0) != (ri == 0)
	var edm: Dictionary = (p["ed"] as Dictionary).get(ri, {})
	var low: Dictionary = b.get("_low", {})
	var own: Dictionary = b.get("_own", {})
	var slope: Dictionary = b.get("_ends", {})
	var base := float(b["base"])
	var gref: float = p["gref"]
	var segs: Array = []
	for j in n:
		var i := (n - 1 - j) if rev else j
		var a := pts[(i + 1) % n] if rev else pts[i]
		var c := pts[i] if rev else pts[(i + 1) % n]
		var ln := a.distance_to(c)
		if ln < 0.05:
			continue
		var e := (c - a) / ln
		var nrm := Vector3(e.y, 0.0, -e.x)
		var party := _is_party(b, a, c)
		var over := _over_low(b, p, (a + c) * 0.5, Vector2(nrm.x, nrm.z)) if party and b.has("_pl") else -INF
		var iv: Array = edm.get(i, [])
		if iv.is_empty():
			iv = [[0.0, 1.0, base, -INF, false]]
		elif rev:
			var m: Array = []
			for k in range(iv.size() - 1, -1, -1):
				m.append([1.0 - float(iv[k][1]), 1.0 - float(iv[k][0]), iv[k][2], iv[k][3], iv[k][4]])
			iv = m
		var en: Vector2 = slope.get(ri * 1000 + i, Vector2.ZERO) / ln
		var es := 1.0 - (en.x if rev else en.y)
		if rev:
			en.x = en.y
		if en.x > 0.0 or es < 1.0:
			# An den Ecken fällt das Dach unter die Traufe: eigene Wandstücke bis zur alten Traufe, darüber stehen die Giebeldreiecke
			var m: Array = []
			for q: Array in iv:
				var at := [q[0], clampf(en.x, q[0], q[1]), clampf(es, q[0], q[1]), q[1]]
				for k in 3:
					if float(at[k + 1]) - float(at[k]) > 0.001:
						m.append([at[k], at[k + 1], q[2], q[3], q[4], k != 1, q[0], q[1]])
			iv = m
		for q in iv:
			var sa := a.lerp(c, q[0])
			var sc := a.lerp(c, q[1])
			var photo := Landmarks.on_photo_wall((sa + sc) * 0.5)
			var bot: float = q[2]
			var ga := _gnd.at(sa.x + nrm.x * 0.6, sa.y + nrm.z * 0.6)
			var gb := _gnd.at(sc.x + nrm.x * 0.6, sc.y + nrm.z * 0.6)
			if is_nan(ga) or not grounded and bot > minf(ga, gb) + 0.1:
				ga = maxf(bot, float(b["ref"])) if is_nan(ga) else bot
				gb = ga
			segs.append({"a": sa, "b": sc, "ln": sa.distance_to(sc), "e": e, "nrm": nrm, "bot": bot, "wmin": maxf(q[3], over), "hid": q[4], "photo": photo, "party": party,
				"nowin": q[4] or photo or (int(p["flags"]) & BuildingFix.F_NOWIN) != 0 or (party and maxf(q[3], over) == -INF and float(q[6 if q.size() > 6 else 0]) <= 0.5 and float(q[7 if q.size() > 6 else 1]) >= 0.5),
				"ga": ga - gref, "gb": gb - gref, "acc": 0.0, "first": false, "last": false})
			var tail: bool = q.size() > 6 and q[5]
			if tail or low.has(ri * 1000 + i):
				if tail:
					segs[-1]["tail"] = true
				if tail or not own.has(ri * 1000 + i):
					segs[-1]["on"] = true                                  # die Wand geht nach oben weiter: kein Gesims
				segs[-1]["top"] = float(b["ref"]) + float(b["_old"] if tail else low[ri * 1000 + i])      # hier reicht das Dach tiefer herab (FacadeGables.lift)
				# Oberhalb von wmax passt kein ganzes Fenster mehr unter das Dach. Der Shader malt den Schatten der Fensterbank bis weit unter sie,
				# deshalb liegt die Grenze mitten zwischen Sturz und nächster Bank
				var room := float(segs[-1]["top"]) - gref - float(p["y0"]) - float(p["wy"]) - float(p["wh"]) - 0.12
				segs[-1]["wmax"] = gref + float(p["y0"]) + float(p["wy"]) - clampf((float(p["fh"]) - float(p["wh"])) * 0.5, 0.12, 0.7) + maxf(0.0, floorf(room / float(p["fh"])) + 1.0) * float(p["fh"])
	var cnt := segs.size()
	var runs: Array = []
	if cnt == 0:
		return runs
	var start := 0
	for k in cnt:
		if _breaks(segs[(k + cnt - 1) % cnt], segs[k]):
			start = k
			break
	var ww: float = p["ww"]
	var pitch: float = p["pitch"]
	var cur: Dictionary = {}
	for k in cnt:
		var s: Dictionary = segs[(start + k) % cnt]
		if cur.is_empty() or _breaks((cur["segs"] as Array)[-1], s):
			cur = {"segs": [], "len": 0.0, "n": 0, "pitch": pitch, "door": -1.0, "id": 0}
			runs.append(cur)
		s["acc"] = cur["len"]
		cur["len"] = float(cur["len"]) + float(s["ln"])
		(cur["segs"] as Array).append(s)
	if p.get("lots", false) and ri == 0:
		runs = _split_lots(p, runs)
	var longest := 0.0
	for r: Dictionary in runs:
		longest = maxf(longest, r["len"])
	var seed: float = p["seed"]
	var style: int = p["style"]
	var era: int = p["era"]
	if ri == 0 and ((p["vor"] as Dictionary).has("achsen") or (p["vor"] as Dictionary).has("wand")):
		FacadeVorgaben.axes(p, runs)
	for k in runs.size():
		var r: Dictionary = runs[k]
		if r.has("pl"):
			pitch = r["pl"]["pitch"]
			ww = r["pl"]["ww"]
		var rs: Array = r["segs"]
		var L: float = r["len"]
		# Eckquader, Eckpilaster und Sockelverlängerung nur an echten Hausecken, nicht wo die Flucht hinter einem Anbau weiterläuft
		var pe: Vector2 = ((runs[k - 1]["segs"] as Array)[-1] as Dictionary)["e"]
		var ne: Vector2 = ((runs[(k + 1) % runs.size()]["segs"] as Array)[0] as Dictionary)["e"]
		rs[0]["first"] = pe.cross(rs[0]["e"]) > 0.3 or pe.dot(rs[0]["e"]) < -0.5
		rs[-1]["last"] = (rs[-1]["e"] as Vector2).cross(ne) > 0.3 or ne.dot(rs[-1]["e"]) < -0.5
		r["id"] = (k * 5 + int(seed * 61.0) + ri * 17) % 64
		var c := 0
		if not rs[0]["nowin"] and L >= ww + 0.7 and int(p["rows"]) > 0:
			c = maxi(1, roundi(L / pitch)) if not r.has("want") else int(r["want"])
			while c > 1 and L / float(c) < ww + (0.05 if style == 4 or style == 5 else 0.34):
				c -= 1
			# Giebelseiten von Zeilenbauten und Platten sind meist fensterlos
			# Ein Giebel endet an zwei freien Hausecken. Zurückliegende Verbindungsstücke und Wände, die in ein Nachbarhaus übergehen, sind keine
			var ends: bool = rs[0]["first"] and rs[-1]["last"] and not _joins((runs[k - 1]["segs"] as Array)[-1]) \
				and not _joins((runs[(k + 1) % runs.size()]["segs"] as Array)[0])
			if ri == 0 and ends and not r.has("want") and (style in [2, 3] or era in [8, 9, 10, 11]) and L < longest * 0.55 and L > 5.0 and L < 16.0 \
					and _h11(seed * 47.0 + float(k)) < (0.75 if style == 2 else 0.45):
				# Direkt an der Straße hatten Häuser bis in die 1950er auch am Giebel Fenster, Platten eine einzelne Achse in der Mitte
				var mid: Vector2 = ((rs[0]["a"] as Vector2) + (rs[-1]["b"] as Vector2)) * 0.5
				if _street_side(mid, Vector2(rs[0]["nrm"].x, rs[0]["nrm"].z)) < 0.4:
					c = 0
				elif (style == 2 or era > 10) and style != 4 and style != 5:
					c = 1
					r["gable"] = true
		r["n"] = c
		if c > 0:
			r["pitch"] = L / float(c)
		else:
			for s: Dictionary in rs:
				s["nowin"] = true
	return runs


static func _joins(s: Dictionary) -> bool:
	## Liegt an diesem Wandstück ein anderes Haus oder ein anderer Teil desselben Hauses?
	return s["hid"] or s["party"]


func _split_lots(p: Dictionary, runs: Array) -> Array:
	## Teilt die Straßenseiten eines Blocks in Hausparzellen von etwa 9 bis 20 m mit eigenem Fassadenplan (BuildingFix.lot).
	## An den Blockecken läuft dasselbe Haus um die Ecke; kurze Rücksprünge gehören zum Haus davor.
	var res: Array = []
	var seed: float = p["seed"]
	var num := 0
	var tone := int(seed * 97.0)
	var cur := BuildingFix.lot(p, num, tone)
	var first := cur
	var since := 0.0                                           # Länge des laufenden Hauses an einer gebogenen Front
	for k in runs.size():
		var r: Dictionary = runs[k]
		var L: float = r["len"]
		var rs: Array = r["segs"]
		var bent := false
		if k > 0 and L < 18.0:
			# Gebogene Front aus vielen kurzen Wandzügen: Hausgrenze dort, wo das laufende Haus breit genug ist
			var e0: Vector2 = (runs[k - 1]["segs"] as Array)[-1]["e"]
			bent = e0.dot(rs[0]["e"]) > 0.92 and not rs[0]["hid"] and since > lerpf(9.0, 15.0, _h11(seed * 211.0 + float(num) * 5.1))
			if bent:
				num += 1
				tone += 1 + int(_h11(seed * 57.0 + float(num) * 3.3) * float(BuildingFix.LOT_TONES.size() - 3))
				cur = first if k == runs.size() - 1 else BuildingFix.lot(p, num, tone)
				since = 0.0
				if not res.is_empty():
					((res[-1] as Dictionary)["segs"] as Array)[-1]["lot1"] = true
		var cuts: Array = [0.0]
		if L >= 18.0 and not rs[0]["hid"]:
			var n := maxi(2, roundi(L / 14.0))
			var w: Array = []
			var sum := 0.0
			for j in n:
				w.append(lerpf(0.7, 1.35, _h11(seed * 311.0 + float(num + j) * 7.7)))
				sum += w[j]
			var at := 0.0
			for j in n - 1:
				at += float(w[j]) / sum * L
				cuts.append(at)
		cuts.append(L)
		for j in cuts.size() - 1:
			if j > 0:
				num += 1
				tone += 1 + int(_h11(seed * 57.0 + float(num) * 3.3) * float(BuildingFix.LOT_TONES.size() - 3))
				cur = BuildingFix.lot(p, num, tone)
				if k == runs.size() - 1 and j == cuts.size() - 2:
					cur = first
			var c0: float = cuts[j]
			var c1: float = cuts[j + 1]
			var part := {"segs": [], "len": c1 - c0, "n": 0, "pitch": cur["pitch"], "door": -1.0, "id": 0, "pl": cur}
			for s: Dictionary in rs:
				var s0: float = s["acc"]
				var ln: float = s["ln"]
				var t0 := clampf((c0 - s0) / ln, 0.0, 1.0)
				var t1 := clampf((c1 - s0) / ln, 0.0, 1.0)
				if (t1 - t0) * ln < 0.02:
					continue
				var q := s.duplicate()
				q["a"] = (s["a"] as Vector2).lerp(s["b"], t0)
				q["b"] = (s["a"] as Vector2).lerp(s["b"], t1)
				q["ln"] = (t1 - t0) * ln
				q["ga"] = lerpf(s["ga"], s["gb"], t0)
				q["gb"] = lerpf(s["ga"], s["gb"], t1)
				q["acc"] = s0 + t0 * ln - c0
				(part["segs"] as Array).append(q)
			if (part["segs"] as Array).is_empty():
				continue
			(part["segs"] as Array)[0]["lot0"] = j > 0 or bent
			since = since + L if cuts.size() == 2 else c1 - c0
			(part["segs"] as Array)[-1]["lot1"] = j < cuts.size() - 2
			res.append(part)
	return res


static func _breaks(s0: Dictionary, s1: Dictionary) -> bool:
	## Endet zwischen den beiden Wandstücken ein Wandzug?
	if s0["hid"] != s1["hid"] or s0["nowin"] != s1["nowin"] or s0.has("top") != s1.has("top"):
		return true
	var w0: float = s0["wmin"]
	var w1: float = s1["wmin"]
	if w0 != w1 and absf(w0 - w1) > 0.5:
		return true
	if absf(float(s0["bot"]) - float(s1["bot"])) > 1.0:
		return true
	var lim := 0.93 if float(s0["ln"]) > 0.35 and float(s1["ln"]) > 0.35 else 0.5
	return (s0["e"] as Vector2).dot(s1["e"]) < lim


func _keys(p: Dictionary) -> Array:
	## Fassadenplan in Vertexdaten: [Wandfarbe, Gliederungsfarbe mit Oberfläche, CUSTOM2, CUSTOM3]
	var col: Color = p["wall"]
	col.a = 1.0
	var tc: Color = p["trim"]
	var flags: int = p["flags"]
	var style: int = p["style"]
	tc.a = (((7.5 if (flags & BuildingFix.F_STONE) != 0 else 1.5) if style != 4 and style != 5 else 5.5)
		+ (0.35 if int(p["era"]) >= 16 and (flags & BuildingFix.F_CLEAN) != 0 else 0.0)) / 8.0
	return [col, tc, Vector4(p["fh"], p["y0"], float(flags + int(p["layer"]) * BuildingFix.LAYER + int(p["rows"]) * BuildingFix.ROWS), _pack(p["trim"])),
		Vector4(p["ww"], p["wh"], p["wy"], float(p["shape"]))]


func _loggia_axes(p: Dictionary, run: Dictionary, grounded: bool) -> void:
	## Loggien der Großplatten liegen hinter der Wandebene; der Shader rechnet sie an denselben Achsen (gleiche Hashfunktion).
	var rs: Array = run["segs"]
	if not grounded or p["mono"] or p["plain"] or int(p["rows"]) < 3 or int(run["n"]) < 2 or float(run["pitch"]) < 2.5 or rs.size() != 1 \
			or float(rs[0]["wmin"]) > float(p["gref"]) - 0.2 or rs[0]["nowin"] or rs[0]["hid"]:
		return
	rs[0]["loggia"] = true


var _towers := {}                         # schon gebaute Hochhausfassaden und ihre Bezugshöhe (FacadeTowers)


func _build_cell(key: Vector2i, items: Array) -> void:
	var walls := Surf.new()
	walls.collide = true
	walls.plan = true
	var trim := Trim.new()
	var tun := Surf.new()
	tun.collide = true
	var rv := PackedVector3Array()
	var rn := PackedVector3Array()
	var rc := PackedColorArray()
	var ri := PackedInt32Array()

	for b in items:
		var p: Dictionary = b["_p"]
		var ref: float = b["ref"]
		var gref: float = p["gref"]
		var y_top: float = ref + float(b["eave"])
		var style: int = p["style"]
		var era: int = p["era"]
		var seed01: float = p["seed"]
		var keys := _keys(p)
		var col: Color = keys[0]
		var trim_col: Color = keys[1]
		var k2: Vector4 = keys[2]
		var k3: Vector4 = keys[3]
		var plan_z := k2.z
		var grounded: bool = not b.get("stacked", false) and not b.get("elev", false)
		var rf_b = b.get("roof")
		# Auch vermessene Flachdächer haben eine Dachliste: ohne Neigung gibt es Attika und Dachbahn statt Rinne und Ziegel
		var pitched: bool = rf_b != null and (rf_b as Array).size() >= 9 and not FacadeRoofs.level(rf_b, float(b["eave"]))

		var rings: Array = b["rings"]
		var front: Array = []                      # Wandzüge des Außenrings, für die Giebelfenster
		var higher := false                        # ein Teil des Hauses ragt über die niedrigste Traufe hinaus
		_bays.clear()
		_zwerch.clear()
		for ri_idx in rings.size():
			if (rings[ri_idx] as Array).size() < 3:
				continue
			var runs := _runs(b, p, ri_idx, grounded)
			if ri_idx == 0 and not (p["vor"] as Dictionary).is_empty():
				FacadeVorgaben.resolve(p, runs)
				FacadeVorgaben.sides(p, runs)
			FacadeTowers.mark(b, p, runs)
			var up = b.get("gables")
			if ri_idx == 0 and up is Array and (up as Array).size() >= 22:
				higher = FacadeGables.mark(runs, up, ref, gref, y_top)
			var door_run: Dictionary = {}
			if ri_idx == 0 and grounded:
				FacadeGates.split(b, p, runs)
				if p.get("lots", false):
					var numbered := true
					for run: Dictionary in runs:              # jede Parzelle hat ihren eigenen Eingang
						if not _door(b, run["pl"], [run], numbered).is_empty():
							numbered = false
				else:
					door_run = _door(b, p, runs)
			if style == 2:
				for run: Dictionary in runs:
					_loggia_axes(p, run, grounded)
			for run: Dictionary in runs:
				var rp: Dictionary = run.get("pl", p)
				var rk := keys
				if run.has("pl"):
					rk = _keys(rp)
					run["keys"] = rk
				var r3: Vector4 = rk[3]
				if style == 4:
					r3.x = float(run["pitch"]) - 0.07                  # Glasfassade: Pfosten in jeder Achse
				for s: Dictionary in run["segs"]:
					s["tc"] = rk[1]
					var pz := _zone_plan(rp, s)
					if s.has("side"):
						# Seite ohne Klinker (FacadeVorgaben.sides)
						pz = pz.duplicate()
						pz["wall"] = p["side"]["wall"]
						pz["layer"] = p["side"]["layer"]
						var sk := _keys(pz)
						s["p"] = pz
						s["keys"] = sk
						_wall(walls, trim, b, pz, run, s, y_top, sk[0], sk[1], sk[2], sk[3], ri_idx == 0)
					elif is_same(pz, rp):
						_wall(walls, trim, b, rp, run, s, y_top, rk[0], rk[1], rk[2], r3, ri_idx == 0)
					else:
						s["p"] = pz
						var zk := _keys(pz)
						_wall(walls, trim, b, pz, run, s, y_top, rk[0], rk[1], zk[2], zk[3], false)
				if run.has("gate"):
					FacadeGates.build(self, walls, rp, rk, run)
				if rp.has("cellar") and ri_idx == 0 and grounded:
					FacadeGates.cellar(self, walls, rp, rk, run)
			_cornice(trim, runs, p, y_top, trim_col, float(b.get("_a", 100.0)), not pitched)
			if ri_idx == 0:
				front = runs
				_ornaments(walls, col, k2, k3, b, p, runs, door_run, pitched, grounded)

		FacadeGates.top(self, b, p)
		FacadeTowers.build(self, walls, b, p, keys)
		# Durchfahrt: Seitenwände und Decke (Putz, mit Kollision)
		for ps in _tun_by_b.get(str(b["id"]), []):
			_tunnel(tun, ps, col, trim_col)
			FacadeGates.leaves(self, p, ps)

		# Giebelflächen oberhalb der Traufe (LoD2): gleiche Oberfläche wie die Wand, ohne Fenster
		var gb = b.get("gables")
		var wedges: Array = []                     # Giebeldreiecke im Dachwerkstoff, nur an Häusern mit dem Merkmal dachkeil
		if b.has("dachkeil") and pitched and gb is Array and (gb as Array).size() >= 11 and not b.get("elev", false):
			var split := _split_wedges(walls, p, front, gb, ref, col, k2, k3)
			gb = split[0]
			wedges = split[1]
			b["dachkeil"] = wedges.size() / 11
		if gb != null and gb.size() >= 11:
			var g: Array = gb
			walls.cur0 = Vector4(0.0, float(style + 8 * era), seed01, 100.0)
			walls.cur1 = Vector4(-50.0, 0.0, NO_WMIN, -1.0)
			walls.cur2 = Vector4(k2.x, k2.y, float(int(plan_z) | BuildingFix.F_NOWIN), k2.w)
			walls.cur3 = k3
			var brand := FacadeGables.has_brand(p, front)
			var sk: Array = _keys(p["side"]) if p.has("side") else []
			for q in range(0, g.size() - 10, 11):
				var gn := Vector3(g[q], 0.0, g[q + 1])
				var a3 := Vector3(g[q + 2], ref + g[q + 3], g[q + 4])
				var b3 := Vector3(g[q + 5], ref + g[q + 6], g[q + 7])
				var c3 := Vector3(g[q + 8], ref + g[q + 9], g[q + 10])
				if brand:
					walls.cur1.w = FacadeGables.BRAND if FacadeGables.is_brand(front, gn, (a3 + b3 + c3) / 3.0) else -1.0
				var tg := Vector3(-gn.z, 0.0, gn.x)
				var gcol := col
				if not sk.is_empty():
					var is_side := not FacadeVorgaben.is_front(p, gn)
					gcol = sk[0] if is_side else col
					walls.cur2.z = float(int((sk[2] as Vector4).z if is_side else plan_z) | BuildingFix.F_NOWIN)
				if p.get("lots", false):
					# Giebel über einer Parzelle trägt deren Farbe
					var gm := (a3 + b3 + c3) / 3.0
					var gd := 3.0
					for run: Dictionary in front:
						for s: Dictionary in run["segs"]:
							var g2 := Vector2(gm.x, gm.z)
							var dd := Geometry2D.get_closest_point_to_segment(g2, s["a"], s["b"]).distance_to(g2)
							if dd < gd:
								gd = dd
								gcol = run["keys"][0]
				walls.tri(a3, b3, c3, gn, gcol,
					[Vector2(a3.dot(tg), a3.y - gref), Vector2(b3.dot(tg), b3.y - gref), Vector2(c3.dot(tg), c3.y - gref)], Vector2(3.0, float(p["h"]) + 40.0), tg)
			if style <= 1 and era in [1, 2, 3, 10, 19] and float(p["h"]) > 6.0 and g.size() < 900:
				_gable_coping(trim, g, ref, trim_col, 0.30 if era != 19 else 0.42)
			elif brand and g.size() < 900 and not b.has("_strip"):
				_gable_coping(trim, g, ref, Color(0.42, 0.44, 0.45, 5.5 / 8.0), 0.12)      # Mauerkrone mit Blech
			if higher and g.size() < 4000 and not b.has("_strip"):
				_gable_coping(trim, g, ref, Color(0.42, 0.44, 0.45, 5.5 / 8.0), 0.14, true)      # Dachrandblech
			_gable_returns(walls, g, ref, gref, float(p["h"]), col)
			if not b.get("elev", false) and not (b.has("dachkeil") and pitched):      # dort hat _split_wedges die Fenster schon gesetzt
				FacadeGables.windows(self, walls, p, front, g, ref, col, k2, k3)

		# --- Dach ---
		var rcol := _roof_tone(b, pitched)
		var roof = b["roof"]
		if not pitched and rcol.s > 0.22 and (rcol.h < 0.11 or rcol.h > 0.95):
			rcol = rcol.lerp(Color(0.40, 0.39, 0.38), 0.75)      # Ziegelrot aus dem Luftbild gibt auf Dachbahn und Kies grelles Orange
		rcol.a = _roof_code(b, p, rcol, pitched)
		if not _bays.is_empty():
			_build_bays(walls, trim, rv, rn, rc, ri, rf_b if pitched else [], ref, y_top, rcol)
		if roof != null and roof.size() >= 9:
			var rf: Array = roof
			var centroid := Vector3.ZERO
			var nv := rf.size() / 3
			for q in nv:
				centroid += Vector3(rf[q * 3], ref + rf[q * 3 + 1], rf[q * 3 + 2])
			centroid /= nv
			var ref_pt := centroid - Vector3(0, 1.5, 0)
			var level := FacadeRoofs.tilt(FacadeRoofs.axis(rings[0]))
			for q: Array in FacadeRoofs.flats(rf, ref):
				FacadeRoofs.furnish(self, p, FacadeRoofs.axis(rings[0]), q[0], q[2], [], q[1], col)
				if float(q[2]) > 0.85 * float(b.get("_a", 1e9)) and int(rcol.a * 16.0) != 4:
					FacadeRoofs.gravel(rings, q[0], 0.31 if not pitched and (style in [2, 4, 5] or era in [11, 12, 15]) else 0.05, rcol, rv, rn, rc, ri)
			if grounded and (not p["mono"] or era in [1, 19]):
				FacadeRelief.chimneys(_relief, _cell_of, rf, ref, seed01, era, style)
			for t in range(0, nv, 3):
				var a := Vector3(rf[t * 3], ref + rf[t * 3 + 1], rf[t * 3 + 2])
				var bb := Vector3(rf[t * 3 + 3], ref + rf[t * 3 + 4], rf[t * 3 + 5])
				var c := Vector3(rf[t * 3 + 6], ref + rf[t * 3 + 7], rf[t * 3 + 8])
				var fn := _front_normal(a, bb, c)
				var tc := (a + bb + c) / 3.0
				if not b.has("lod2") and fn.dot(tc - ref_pt) < 0.0:
					var tmp := bb
					bb = c
					c = tmp
				var n := _front_normal(a, bb, c).normalized()
				if n.y > 0.998:
					n = level                                      # ebene Stücke: Richtung der Bahnen
				var k := rv.size()
				rv.append(a)
				rv.append(bb)
				rv.append(c)
				for q in 3:
					rn.append(n)
					rc.append(rcol)
				ri.append_array([k, k + 1, k + 2])
			for q in range(0, wedges.size() - 10, 11):
				_roof_tri(rv, rn, rc, ri, Vector3(wedges[q + 2], ref + wedges[q + 3], wedges[q + 4]), Vector3(wedges[q + 5], ref + wedges[q + 6], wedges[q + 7]),
					Vector3(wedges[q + 8], ref + wedges[q + 9], wedges[q + 10]), rcol, Vector3(wedges[q], 0.0, wedges[q + 1]))
			# Gauben auf Altbau-/Barock-/Zeilenbau-Dächern
			var rinfo = b.get("rinfo")
			if grounded and (p.get("lots", false) or p.has("mansard") or FacadeVorgaben.on(p, "gauben")
					or rinfo == null and (era == 10 or era <= 3 and style == 0) and float(p["h"]) > 8.0):
				_roof_dormers(walls, rv, rn, rc, ri, rf, ref, y_top, front, rcol, p)
			elif rinfo != null and not (p["vor"] as Dictionary).has("gauben") and era < 16 and style in [0, 1, 3, 6] and float(rinfo["rh"]) >= 2.0 and float(rinfo["L"]) >= 9.0:
				_dormers(walls, rv, rn, rc, ri, rinfo, ref, float(b["eave"]), rcol, p, FacadeBays.roof_tris(rf, ref))
		else:
			var top: Array = b["top"]
			if top.size() >= 3:
				var base_k := rv.size()
				var along := FacadeRoofs.axis(rings[0])
				var level := FacadeRoofs.tilt(along)
				for r in rings:
					for pt in r:
						rv.append(Vector3(pt[0], y_top, pt[1]))
						rn.append(level)
						rc.append(rcol)
				var space := float(b.get("_a", 0.0))
				if space >= FacadeRoofs.MIN_AREA and not b.get("elev", false):
					FacadeRoofs.furnish(self, p, along, y_top, space, rings, [], col)
					if int(rcol.a * 16.0) in [5, 6]:
						FacadeRoofs.gravel(rings, y_top, 0.31 if style in [2, 4, 5] or era in [11, 12, 15] else 0.05, rcol, rv, rn, rc, ri)
				for t in range(0, top.size(), 3):
					var i0: int = base_k + top[t]
					var i1: int = base_k + top[t + 1]
					var i2: int = base_k + top[t + 2]
					if _front_normal(rv[i0], rv[i1], rv[i2]).y < 0.0:
						var tmp := i1
						i1 = i2
						i2 = tmp
					ri.append_array([i0, i1, i2])

	if walls.v.is_empty():
		return
	var mesh := ArrayMesh.new()
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = walls.v
	arr[Mesh.ARRAY_NORMAL] = walls.n
	arr[Mesh.ARRAY_COLOR] = walls.c
	arr[Mesh.ARRAY_TEX_UV] = walls.uv
	arr[Mesh.ARRAY_TEX_UV2] = walls.uv2
	arr[Mesh.ARRAY_TANGENT] = walls.t
	arr[Mesh.ARRAY_INDEX] = walls.i
	arr[Mesh.ARRAY_CUSTOM0] = walls.cu0
	arr[Mesh.ARRAY_CUSTOM1] = walls.cu1
	arr[Mesh.ARRAY_CUSTOM2] = walls.cu2
	arr[Mesh.ARRAY_CUSTOM3] = walls.cu3
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr, [], {},
		(Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) | (Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT)
		| (Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM2_SHIFT) | (Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM3_SHIFT))
	Ladetakt.netz(arr)
	mesh.surface_set_material(0, facade_mat)
	if not rv.is_empty():
		var arr2 := []
		arr2.resize(Mesh.ARRAY_MAX)
		arr2[Mesh.ARRAY_VERTEX] = rv
		arr2[Mesh.ARRAY_NORMAL] = rn
		arr2[Mesh.ARRAY_COLOR] = rc
		arr2[Mesh.ARRAY_INDEX] = ri
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr2)
		Ladetakt.netz(arr2)
		mesh.surface_set_material(mesh.get_surface_count() - 1, roof_mat)
	if not tun.v.is_empty():
		var arr4 := []
		arr4.resize(Mesh.ARRAY_MAX)
		arr4[Mesh.ARRAY_VERTEX] = tun.v
		arr4[Mesh.ARRAY_NORMAL] = tun.n
		arr4[Mesh.ARRAY_COLOR] = tun.c
		arr4[Mesh.ARRAY_INDEX] = tun.i
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr4)
		Ladetakt.netz(arr4)
		mesh.surface_set_material(mesh.get_surface_count() - 1, trim_mat)
	if not trim.v.is_empty():
		var arr3 := []
		arr3.resize(Mesh.ARRAY_MAX)
		arr3[Mesh.ARRAY_VERTEX] = trim.v
		arr3[Mesh.ARRAY_NORMAL] = trim.n
		arr3[Mesh.ARRAY_COLOR] = trim.c
		arr3[Mesh.ARRAY_INDEX] = trim.i
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr3, [], {0.12: trim.lo} if not trim.lo.is_empty() else {})
		Ladetakt.netz(arr3)
		mesh.surface_set_material(mesh.get_surface_count() - 1, trim_mat)

	var mi := MeshInstance3D.new()
	mi.name = "Cell_%d_%d" % [key.x, key.y]
	mi.mesh = mesh
	mi.visibility_range_end = 1500.0
	add_child(mi)

	var body := StaticBody3D.new()
	body.collision_layer = 1
	var cs := CollisionShape3D.new()
	var shape := ConcavePolygonShape3D.new()
	shape.backface_collision = true
	var all_faces := walls.faces
	all_faces.append_array(tun.faces)
	shape.set_faces(all_faces)
	cs.shape = shape
	body.add_child(cs)
	mi.add_child(body)


func _is_shopfront(b: Dictionary, p: Dictionary, run: Dictionary, s: Dictionary) -> bool:
	## Durchgehende Ladenzone der 1950er-Bauten: an allen Seiten, die wie eine Wand mit eingetragenen Läden ausgerichtet sind
	if not p.get("shopfront", false) or s["hid"] or s["nowin"] or float(run["len"]) < 7.0 or float(s["wmin"]) > float(p["gref"]) - 0.2:
		return false
	var dirs: Array = _shop_dirs.get(str(b.get("gid", b["id"])), [])
	if dirs.is_empty():
		return true
	var nrm: Vector3 = s["nrm"]
	for d: Vector2 in dirs:
		if d.x * nrm.x + d.y * nrm.z > 0.8:
			return true
	return false


func _fill_shops(iv: Array, p: Dictionary, run: Dictionary, s: Dictionary) -> Array:
	## Lücken zwischen den eingetragenen Läden mit Schaufenstern füllen, nur die Achse mit dem Hauseingang bleibt frei
	const CATS := [1.0, 3.0, 5.0, 7.0, 4.0, 9.0, 1.0, 10.0]
	var ln: float = s["ln"]
	var acc: float = s["acc"]
	var pitch: float = run["pitch"]
	var res: Array = []
	for c in int(run["n"]):
		var x0 := float(c) * pitch
		if float(run["door"]) >= x0 and float(run["door"]) < x0 + pitch:
			continue
		var t0 := clampf((x0 - acc) / ln, 0.0, 1.0)
		var t1 := clampf((x0 + pitch - acc) / ln, 0.0, 1.0)
		if (t1 - t0) * ln < 0.05:
			continue
		var cat: float = CATS[int(_h11(float(p["seed"]) * 77.0 + floorf(float(c) / 3.0) + float(run["id"]) * 1.7) * 7.999)]
		for q in iv:
			if (t0 + t1) * 0.5 > float(q[0]) and (t0 + t1) * 0.5 < float(q[1]):
				cat = q[2]
		if not res.is_empty() and is_equal_approx(float(res[-1][2]), cat) and absf(float(res[-1][1]) - t0) < 0.002:
			res[-1][1] = t1
		else:
			res.append([t0, t1, cat])
	return res


func _shop_intervals(b: Dictionary, p0: Vector2, p1: Vector2, ln: float) -> Array:
	## Ladenfronten (aus city["life"]) auf dieser Wandkante: [[t0, t1, kategorie], ...] sortiert.
	var res: Array = []
	var lst: Array = _shops_by_b.get(str(b["id"]), [])
	if lst.is_empty():
		return res
	var e := (p1 - p0) / ln
	var nrm2 := Vector2(-e.y, e.x)
	for sh in lst:
		var a: Vector2 = sh[0]
		var c: Vector2 = sh[1]
		if absf((a - p0).dot(nrm2)) > 0.35 or absf((c - p0).dot(nrm2)) > 0.35:
			continue
		var ta := (a - p0).dot(e) / ln
		var tc := (c - p0).dot(e) / ln
		var t0 := clampf(minf(ta, tc), 0.0, 1.0)
		var t1 := clampf(maxf(ta, tc), 0.0, 1.0)
		if (t1 - t0) * ln > 1.0:
			res.append([t0, t1, sh[2], sh])
	res.sort_custom(func(x, y): return x[0] < y[0])
	return res


# --- Fassadenteile (Balkone, Loggien, Portale) ---------------------------------
static func _fract(x: float) -> float:
	return x - floorf(x)


static func _h11(p: float) -> float:
	## identisch zu hash11() im Fassaden-Shader
	p = _fract(p * 0.1031)
	p *= p + 33.33
	p *= p + p
	return _fract(p)


static func _h21(px: float, py: float) -> float:
	## identisch zu hash21() im Fassaden-Shader
	var p3 := Vector3(_fract(px * 0.1031), _fract(py * 0.1031), _fract(px * 0.1031))
	var dd := p3.dot(Vector3(p3.y, p3.z, p3.x) + Vector3(33.33, 33.33, 33.33))
	p3 += Vector3(dd, dd, dd)
	return _fract((p3.x + p3.y) * p3.z)


func _is_party(b: Dictionary, p0: Vector2, p1: Vector2) -> bool:
	## Brandwand (Kante grenzt an Nachbarhaus/-teil): Kantenmitten aus build_city ("pw").
	var pw: Array = b.get("pw", [])
	if pw.is_empty():
		return false
	var m := (p0 + p1) * 0.5
	for q in pw:
		if absf(float(q[0]) - m.x) < 0.08 and absf(float(q[1]) - m.y) < 0.08:
			return true
	return false


func _over_low(b: Dictionary, p: Dictionary, mid: Vector2, nrm: Vector2) -> float:
	## Wand über einem fremden Flachbau: Oberkante des Flachbaus, wenn sie zur Straße zeigt und Fenster bekommt, sonst -INF.
	## Altbauten behalten ihre Brandwand, solange die Straße nicht unmittelbar davor liegt. Am Neumarkt gibt es keine.
	var era: int = p["era"]
	var reach := 45.0 if era >= 11 and era <= 15 else 21.0
	for q: Array in b["_pl"]:
		if (q[0] as Vector2).distance_to(mid) < 0.12:
			return float(q[1]) if BuildingFix._in_neumarkt(mid.x, mid.y) or _street_side(mid, nrm, reach) > 0.0 else -INF
	return -INF


func _window_quad(walls: Surf, col: Color, p: Dictionary, k2: Vector4, k3: Vector4, s: Dictionary, along: float, yb: float, ww: float, wh: float,
		below: float, room: int, off := 0.012) -> void:
	## Einzelnes Fenster als Rechteck vor der Wand (Giebel, Balkontür), off = Abstand. yb = Unterkante der Öffnung (absolut), below = Rand darunter.
	var era: int = p["era"]
	var mg := 0.15 if era <= 7 or era == 13 or era >= 18 else 0.03
	var w := ww + 2.0 * mg
	var h := wh + mg + below
	var bits := int(k2.z) & (BuildingFix.ROWS - 1 | BuildingFix.F_DARK)
	bits = (bits & ~(BuildingFix.F_ASHLAR | BuildingFix.F_RUST | BuildingFix.F_SGRAF | BuildingFix.F_NOWIN)) + BuildingFix.ROWS
	walls.cur0 = Vector4(16.0 * float(room % 64), float(int(p["style"]) + 8 * era), p["seed"], w)
	walls.cur1 = Vector4(-50.0 - (yb - below - float(p["gref"])), 0.0, NO_WMIN, -1.0)      # UV zählt ab der Unterkante: Höhe für das Spiegelbild
	walls.opp = s.get("opp", 1.0)
	walls.cur2 = Vector4(maxf(p["fh"], h), 0.0, float(bits), k2.w)
	walls.cur3 = Vector4(ww, wh, below, float((int(k3.w) & ~255) + (int(k3.w) & 3) * 85))
	var nrm: Vector3 = s["nrm"]
	var tang := Vector3((s["e"] as Vector2).x, 0.0, (s["e"] as Vector2).y)
	var o := Vector3((s["a"] as Vector2).x, yb - below, (s["a"] as Vector2).y) + tang * (along - w * 0.5) + nrm * off
	var dx := tang * w
	var dy := Vector3(0.0, h, 0.0)
	walls.quad(o, o + dx, o + dx + dy, o + dy, nrm, col, [Vector2(0, 0), Vector2(w, 0), Vector2(w, h), Vector2(0, h)], Vector2(w, 100.0), tang)


func _build_bays(walls: Surf, trim: Trim, rv: PackedVector3Array, rn: PackedVector3Array, rc: PackedColorArray, ri: PackedInt32Array, rf: Array,
		ref: float, y_top: float, roof_col: Color) -> void:
	## Vor- und Aufbauten mit eigenen Fenstern; vor den Gauben, damit die den Zwerchhäusern ausweichen
	var net := FacadeBays.Net.new()
	net.bld = self
	net.walls = walls
	net.trim = trim
	net.rv = rv
	net.rn = rn
	net.rc = rc
	net.ri = ri
	var tris: Array = []
	for q: Array in _bays:
		var p: Dictionary = q[0]
		var s: Dictionary = q[3]
		var x: Dictionary = q[4]
		walls.opp = s.get("opp", 1.0)
		match String(x["art"]):
			"erker":
				FacadeBays.erker(net, _relief, _cell_of, p, s, x, roof_col)
			"turm":
				FacadeBays.turret(net, _relief, _cell_of, p, x)
			"band":
				# Treppenhausfenster über mehrere Geschosse, feine Industrieverglasung
				var k2: Vector4 = q[1]
				var k3: Vector4 = q[2]
				_window_quad(walls, p["wall"], p, k2, Vector4(k3.x, k3.y, k3.z, 7.0 * 256.0), s,
					x["along"], x["y"], x["w"], x["h"], 0.03, x["rid"], x["off"])
				if FacadeBays.probe != null:
					(FacadeBays.probe as Array).append({"art": "band", "von": 0, "bis": 0, "wand": 0, "wand_bis": 0, "c": (s["a"] as Vector2) + (s["e"] as Vector2) * float(x["along"]),
						"y": x["y"], "net": net})
			"zwerch":
				if rf.is_empty():
					continue
				if tris.is_empty():
					tris = FacadeBays.roof_tris(rf, ref)
				var done := FacadeBays.zwerchhaus(net, _relief, _cell_of, p, s, x, tris, y_top, roof_col)
				if not done.is_empty():
					_zwerch.append(done)


func _near_zwerch(q: Vector2) -> bool:
	## Steht hier schon ein Zwerchhaus? Dann keine Gaube
	for z: Array in _zwerch:
		var d := q - (z[0] as Vector2)
		var e: Vector2 = z[1]
		if absf(d.dot(e)) < float(z[2]) + 0.95 and absf(d.cross(e)) < 5.0:
			return true
	return false


func _split_wedges(walls: Surf, p: Dictionary, runs: Array, g: Array, ref: float, col: Color, k2: Vector4, k3: Vector4) -> Array:
	## Merkmal dachkeil: Setzt die Giebelfenster und teilt die Giebeldreiecke in [Wand, Dach]. Die Vermessung schneidet Walme und Mansarden oft
	## senkrecht ab, übrig bleiben helle Putzkeile über dem Gesims. Flächen ohne Fenster kommen deshalb zum Dach. Wand bleiben Brandwände,
	## gerade Wandstücke höherer Flügel und die schmalen Füllstreifen unter der Dachkante.
	var era: int = p["era"]
	var style: int = p["style"]
	if era in [16, 17] or style == 7 or style == 5 and era >= 10 or int(p["flags"]) & BuildingFix.F_NOWIN:
		return [g, []]                                            # Kirchen, Schloss, Hallen: Dort ist die Wand ohne Fenster richtig
	var gref: float = p["gref"]
	var brand := FacadeGables.has_brand(p, runs)
	var planes := {}
	for q in range(0, g.size() - 10, 11):                         # gleiche Ebenen wie FacadeGables.faces
		var key := Vector3i(roundi(float(g[q]) * 12.0), roundi(float(g[q + 1]) * 12.0), roundi((float(g[q + 2]) * float(g[q]) + float(g[q + 4]) * float(g[q + 1])) / 0.4))
		if not planes.has(key):
			planes[key] = []
		(planes[key] as Array).append_array(g.slice(q, q + 11))
	var wall: Array = []
	var roof: Array = []
	for t: Array in planes.values():
		var before := walls.v.size()
		FacadeGables.windows(self, walls, p, runs, t, ref, col, k2, k3)
		var f: FacadeGables.Face = FacadeGables.faces(t, ref, gref)[0]
		var wide := f.hi.x - f.lo.x
		var high := f.hi.y - f.lo.y
		var keep := walls.v.size() > before or high < 0.35 or wide < 0.05
		if not keep and brand:
			keep = FacadeGables.is_brand(runs, f.n, Vector3((f.o + f.e * (f.lo.x + f.hi.x) * 0.5).x, 0.0, (f.o + f.e * (f.lo.x + f.hi.x) * 0.5).y))
		if not keep and f.area > 0.8 * wide * high:
			# Fast volles Rechteck: Wand. Nur schmale Stücke mit schräger Oberkante (Vieleck unter einem Kegeldach) gehören zum Dach
			var left := -INF
			var right := -INF
			for u: PackedVector2Array in f.tris:
				for q in u:
					if q.x < f.lo.x + 0.1:
						left = maxf(left, q.y)
					if q.x > f.hi.x - 0.1:
						right = maxf(right, q.y)
			keep = wide > 2.6 or absf(left - right) < 0.3
		(wall if keep else roof).append_array(t)
	return [wall, roof]


func _gable_returns(walls: Surf, g: Array, ref: float, gref: float, h: float, col: Color) -> void:
	## In den Vermessungsdaten fehlen an vorspringenden Giebelfeldern oft die schmalen Seitenflächen, durch die Schlitze scheint
	## der Himmel. Offene senkrechte Kanten, die weniger als 0,8 m auseinanderliegen, werden mit einem Rechteck verbunden.
	if g.size() < 44 or g.size() > 1500:
		return
	var seen := {}
	var open: Array = []
	for pass_no in 2:
		for q in range(0, g.size() - 10, 11):
			for k in 3:
				var m := (k + 1) % 3
				var a := Vector3(g[q + 2 + k * 3], g[q + 3 + k * 3], g[q + 4 + k * 3])
				var b := Vector3(g[q + 2 + m * 3], g[q + 3 + m * 3], g[q + 4 + m * 3])
				if absf(a.x - b.x) + absf(a.z - b.z) > 0.06 or absf(a.y - b.y) < 0.4:
					continue
				var id := Vector2i((Vector2(a.x, a.z) * 10.0).round())
				if pass_no == 0:
					seen[id] = int(seen.get(id, 0)) + 1
				elif int(seen[id]) == 1:
					open.append([Vector2(a.x, a.z), minf(a.y, b.y), maxf(a.y, b.y)])
	for i in open.size():
		for j in range(i + 1, open.size()):
			var p0: Vector2 = open[i][0]
			var p1: Vector2 = open[j][0]
			var d := p0.distance_to(p1)
			var y0 := maxf(open[i][1], open[j][1])
			var y1 := minf(open[i][2], open[j][2])
			if d < 0.08 or d > 0.8 or y1 - y0 < 0.4:
				continue
			var e := (p1 - p0) / d
			var n := Vector3(e.y, 0.0, -e.x)
			var v0 := Vector3(p0.x, ref + y0, p0.y)
			var v1 := Vector3(p1.x, ref + y0, p1.y)
			var up := Vector3(0.0, y1 - y0, 0.0)
			var uy := ref + y0 - gref
			for sg: float in [1.0, -1.0]:                         # beide Seiten: die Richtung nach außen ist hier nicht bekannt
				walls.quad(v0, v1, v1 + up, v0 + up, n * sg, col, [Vector2(0, uy), Vector2(d, uy), Vector2(d, uy + y1 - y0), Vector2(0, uy + y1 - y0)],
					Vector2(3.0, h + 40.0), Vector3(e.x, 0.0, e.y))


func _gable_coping(trim: Trim, g: Array, ref: float, col: Color, w: float, level := false) -> void:
	## Werksteinabdeckung auf den Schrägen der Giebel. Schräge = Dreieckskante, die kein zweites Giebeldreieck teilt.
	## level: stattdessen die waagerechten Oberkanten
	var seen := {}
	var key := func(a: Vector3, b: Vector3) -> String:
		var x := Vector3i((a * 20.0).round())
		var y := Vector3i((b * 20.0).round())
		return "%s%s" % [x, y] if x < y else "%s%s" % [y, x]
	for pass_no in 2:
		for q in range(0, g.size() - 10, 11):
			var n := Vector3(g[q], 0.0, g[q + 1])
			var v: Array = []
			for k in 3:
				v.append(Vector3(g[q + 2 + k * 3], ref + float(g[q + 3 + k * 3]), g[q + 4 + k * 3]))
			for k in 3:
				var a: Vector3 = v[k]
				var b: Vector3 = v[(k + 1) % 3]
				var id: String = key.call(a, b)
				if pass_no == 0:
					seen[id] = int(seen.get(id, 0)) + 1
					continue
				if int(seen[id]) != 1 or a.distance_to(b) < 1.2:
					continue
				var e := (b - a).normalized()
				if absf(e.y) > 0.3 if level else absf(e.y) < 0.3 or absf(e.y) > 0.96:
					continue
				# Lot zur Schräge, von der Giebelmitte weg nach oben
				var up := n.cross(e).normalized()
				if up.y < 0.0:
					up = -up
				if up.dot((v[(k + 2) % 3] as Vector3) - a) > 0.0:
					continue                                  # Unterkante, kein Dachrand
				var o := n * 0.12
				var hi := up * 0.10
				var lo := -up * w
				var k0 := trim.v.size()
				trim.quad(a + o + lo, b + o + lo, b + o + hi, a + o + hi, n, col)
				trim.far_quad(k0, k0 + 1, k0 + 2, k0 + 3, n)      # Ansicht bleibt auch in der Fernfassung stehen
				trim.quad(a + o + hi, b + o + hi, b + hi - n * 0.25, a + hi - n * 0.25, up, col)
				trim.quad(a + lo, b + lo, b + o + lo, a + o + lo, -up, col)


func _zone_plan(p: Dictionary, s: Dictionary) -> Dictionary:
	## Wandstücke oberhalb eines Nachbarteils (Zwerchhaus, Turmgeschoss, Aufbau): Passt dort keine Reihe des
	## Hausrasters hinein, bekommt die freie Zone ein eigenes, sonst bliebe sie blind.
	var wmin: float = s["wmin"]
	if s["nowin"] or wmin < float(p["gref"]) + 2.0:
		return p
	var low := wmin - float(p["gref"])
	var y0: float = p["y0"]
	var fh: float = p["fh"]
	var first := ceilf((low + 0.15 - y0 - float(p["wy"])) / fh)
	if first <= float(p["rows"]) - 1.0:
		return p
	var free := float(p["h"]) - low
	if free < 2.5:
		return p
	var n := maxf(1.0, floorf((free - 0.3) / minf(fh, 3.4)))
	var f2 := minf((free - 0.3) / n, fh)
	var g := FacadeRelief.grid(p["style"], p["era"], p["seed"], f2, p["h"])
	var q := p.duplicate()
	q["fh"] = f2
	q["y0"] = low + 0.05
	q["rows"] = int(n)
	q["ww"] = minf(g["ww"], p["ww"])
	q["wh"] = minf(g["wh"], f2 - float(g["wy"]) - 0.35)
	q["wy"] = g["wy"]
	var c: int = int(g["shape"])
	q["shape"] = (c & ~255) + (c & 3) * 85             # alle Reihen wie ein Obergeschoss, kein Erdgeschoss
	return q


func _wall(walls: Surf, trim: Trim, b: Dictionary, p: Dictionary, run: Dictionary, s: Dictionary, y_top: float, col: Color, trim_col: Color,
		k2: Vector4, k3: Vector4, outer: bool) -> void:
	## Ein Wandstück mit Durchfahrten und Ladenfronten; schreibt den Fassadenplan in die Vertexdaten.
	var a: Vector2 = s["a"]
	var c: Vector2 = s["b"]
	var ln: float = s["ln"]
	var acc: float = s["acc"]
	var gref: float = p["gref"]
	var nrm: Vector3 = s["nrm"]
	var e: Vector2 = s["e"]
	var tang := Vector3(e.x, 0.0, e.y)
	var bot: float = s["bot"]
	y_top = minf(y_top, s.get("top", y_top))
	if bot >= y_top - 0.05:
		return
	var slope := (float(s["gb"]) - float(s["ga"])) / maxf(ln, 0.1)
	var wmin: float = s["wmin"]
	walls.cur2 = k2 if not s["nowin"] else Vector4(k2.x, k2.y, float(int(k2.z) | BuildingFix.F_NOWIN), k2.w)
	if s.has("loggia"):
		walls.cur2.z = float(int(walls.cur2.z) | BuildingFix.F_SGRAF)
	walls.cur3 = k3
	s["opp"] = 1.0 if s["nowin"] else _opposite((a + c) * 0.5, Vector2(nrm.x, nrm.z), gref)
	walls.opp = s["opp"]
	var uv2 := Vector2(run["pitch"], p["h"])
	# Abschnitte: [t0, t1, Ladenkategorie, Unterkante]
	var pieces: Array = []
	var openings := _openings(b, a, c, ln)
	var shop_iv := _shop_intervals(b, a, c, ln) if outer else []
	if outer and _is_shopfront(b, p, run, s):
		shop_iv = _fill_shops(shop_iv, p, run, s)
	var t := 0.0
	# Türmodell bzw. Durchfahrt: dort lässt der Shader das Erdgeschossfenster weg (Mitte in dm * 64 + halbe Breite in dm)
	var gap := -1.0
	if float(run["door"]) >= 0.0:
		gap = floorf(float(run["door"]) * 10.0) * 64.0 + 8.0
	if not openings.is_empty():
		var o0 := acc + ln * float(openings[0][0])
		var o1 := acc + ln * float(openings[-1][1])
		if gap >= 0.0:
			# Haustür neben der Durchfahrt: eine gemeinsame Lücke, sonst schaut hinter der Tür das Fenster dieser Achse hervor.
			# Höchstens eine weitere Achse darf dafür blind werden.
			var lo := minf(o0, float(run["door"]) - 0.8)
			var hi := maxf(o1, float(run["door"]) + 0.8)
			var pw: float = run["pitch"]
			var half: float = float(p["ww"]) * 0.5
			var lost := 0
			for k in int(run["n"]):
				var xc := (float(k) + 0.5) * pw
				if xc > lo - half and xc < hi + half and not (xc > o0 - half and xc < o1 + half) and absf(xc - float(run["door"])) > 0.8 + half:
					lost += 1
			if hi - lo < 12.0 and lost <= 1:
				o0 = lo
				o1 = hi
		gap = floorf((o0 + o1) * 5.0) * 64.0 + minf(ceilf((o1 - o0) * 5.0) + 2.0, 63.0)
		# Die Bauteile lassen dieselben Fenster weg wie der Shader und bleiben aus der Öffnung heraus (FacadeRelief.edge)
		s["gap"] = Vector2(floorf((o0 + o1) * 5.0) * 0.1, minf(ceilf((o1 - o0) * 5.0) + 2.0, 63.0) * 0.1)
		s["open"] = openings.map(func(o: Array) -> Vector3: return Vector3(float(o[0]) * ln, float(o[1]) * ln, o[2]))
	openings.append_array(FacadeGates.holes(self, p, run, s))
	openings.append_array(FacadeTowers.holes(self, b, p, s))
	walls.cur1 = Vector4(float(s["ga"]) - slope * acc, slope, 900.0 if s["photo"] else (NO_WMIN if wmin == -INF else wmin - gref),
		FacadeGables.BRAND if gap < 0.0 and s["nowin"] and s.get("party", false) and p["firewall"] and int(p["era"]) <= 10 else gap)
	for iv in shop_iv:
		var sn := _snap(run, s, iv)
		var ia := maxf(sn.x, t)
		if sn.y - ia < 0.01:
			continue
		pieces.append([t, ia, 0.0, bot])
		pieces.append([ia, sn.y, iv[2], bot])
		t = sn.y
	pieces.append([t, 1.0, 0.0, bot])
	for op in openings:
		# Durchfahrt ausschneiden; was daneben von einem Laden übrig bleibt, muss für ein Schaufenster reichen
		var cut: Array = []
		for q in pieces:
			for side: Array in [[q[0], minf(q[1], op[0])], [maxf(q[0], op[1]), q[1]]]:
				var wide := (float(side[1]) - float(side[0])) * ln
				if wide > 0.02:
					cut.append([side[0], side[1], q[2] if wide > 1.6 else 0.0, q[3]])
		if float(op[2]) < y_top - 0.05:
			cut.append([op[0], op[1], 0.0, op[2]])                 # Sturz über der Durchfahrt
		if not p["mono"] and op.size() < 4:
			_reveal(trim, a, e, nrm, ln, op, minf(s["ga"], s["gb"]) + gref, trim_col)
		pieces = cut
	if outer and not s["hid"]:
		_shop_signs(p, run, s, _shop_intervals(b, a, c, ln), openings, col)
	var plan_y := float(int(p["style"]) + 8 * int(p["era"]))
	var y0: float = p["y0"]
	var eg: Dictionary = (p["vor"] as Dictionary).get("eg", {}) if outer and wmin < gref else {}
	var plinth: bool = int(p["style"]) in [0, 1, 3, 6] and y0 > 0.33 and not s["hid"] and float(p["h"]) > 3.4 and bot < gref + minf(s["ga"], s["gb"]) + 0.1 \
		and maxf(s["ga"], s["gb"]) < y0 - 0.2 and not FacadeGates.bare(p)
	for q in pieces:
		var ta: float = q[0]
		var tb: float = q[1]
		if tb - ta < 0.002:
			continue
		var qa := a.lerp(c, ta)
		var qb := a.lerp(c, tb)
		var yb: float = q[3]
		walls.cur0 = Vector4(float(q[2]) + 16.0 * float(run["id"]), plan_y, p["seed"], run["len"])
		var xa := acc + ln * ta
		var xb := acc + ln * tb
		var yt := y_top
		var cut := gref + y0 + float(p["fh"]) - 0.20             # Oberkante der Rustika im Shader
		if not eg.is_empty() and yb < cut - 0.3 and cut < y_top - 1.0:
			# Erdgeschoss aus anderem Material (Klinker über Sandstein): eigenes Viereck, Raster und Fenster laufen durch
			var ek2 := walls.cur2
			var bits := int(ek2.z)
			if eg.has("layer"):
				bits = (bits & ~(7 * BuildingFix.LAYER)) | (clampi(int(eg["layer"]), 0, 7) * BuildingFix.LAYER)
			if eg.has("rust"):
				bits = (bits | BuildingFix.F_RUST) if eg["rust"] else (bits & ~BuildingFix.F_RUST)
			walls.cur2.z = float(bits)
			walls.quad(Vector3(qa.x, yb, qa.y), Vector3(qb.x, yb, qb.y), Vector3(qb.x, cut, qb.y), Vector3(qa.x, cut, qa.y), nrm,
				Color(String(eg["wall"])) if eg.has("wall") else col,
				[Vector2(xa, yb - gref), Vector2(xb, yb - gref), Vector2(xb, cut - gref), Vector2(xa, cut - gref)], uv2, tang)
			walls.cur2 = ek2
			yb = cut
		if s.has("wmax") and not s["nowin"] and float(s["wmax"]) < y_top - 0.05 and float(s["wmax"]) > yb:
			# Angeschnittene Fensterreihe unter dem tieferen Dach: Wand ohne Fenster
			var lim: float = s["wmax"]
			var ok2 := walls.cur2
			walls.cur2.z = float(int(ok2.z) | BuildingFix.F_NOWIN)
			walls.quad(Vector3(qa.x, lim, qa.y), Vector3(qb.x, lim, qb.y), Vector3(qb.x, y_top, qb.y), Vector3(qa.x, y_top, qa.y), nrm, col,
				[Vector2(xa, lim - gref), Vector2(xb, lim - gref), Vector2(xb, y_top - gref), Vector2(xa, y_top - gref)], uv2, tang)
			walls.cur2 = ok2
			yt = lim
		walls.quad(Vector3(qa.x, yb, qa.y), Vector3(qb.x, yb, qb.y), Vector3(qb.x, yt, qb.y), Vector3(qa.x, yt, qa.y), nrm, col,
			[Vector2(xa, yb - gref), Vector2(xb, yb - gref), Vector2(xb, yt - gref), Vector2(xa, yt - gref)], uv2, tang)
		if plinth and float(q[3]) == bot and float(q[2]) < 0.5 and (tb - ta) * ln > 0.3:
			# Sockel: vorspringend, dunklerer Naturstein bzw. Glattputz; an Hausecken um die Ausladung verlängert
			var pr := 0.06
			var pa := qa - e * (pr if ta == 0.0 and s["first"] else 0.0)
			var pb := qb + e * (pr if tb == 1.0 and s["last"] else 0.0)
			var pc := trim_col.darkened(0.16)
			pc.a = trim_col.a
			var ends: Array = [pa, pb]
			var dx := float(run["door"])
			if dx > xa + 1.0 and dx < xb - 1.0:
				# an der Haustür unterbrochen, sonst steht der Sockel in den vertieften Füllungen des Türblatts
				ends = [pa, a + e * (dx - acc - 0.68), a + e * (dx - acc + 0.68), pb]
			for k in range(0, ends.size(), 2):
				_plinth(trim, ends[k], ends[k + 1], bot, gref + y0 - 0.10, pr, nrm, tang, pc)


func _snap(run: Dictionary, s: Dictionary, iv: Array) -> Vector2:
	## Ladenfront auf ganze Fensterachsen legen, sonst schneidet die Ladengrenze ein Schaufenster an
	if int(run["n"]) <= 0:
		return Vector2(iv[0], iv[1])
	var ln: float = s["ln"]
	var acc: float = s["acc"]
	var pt: float = run["pitch"]
	var ca := roundf((acc + ln * float(iv[0])) / pt)
	var cb := maxf(roundf((acc + ln * float(iv[1])) / pt), ca + 1.0)
	return Vector2(clampf((ca * pt - acc) / ln, 0.0, 1.0), clampf((cb * pt - acc) / ln, 0.0, 1.0))


func _shop_signs(p: Dictionary, run: Dictionary, s: Dictionary, ivs: Array, openings: Array, wall: Color) -> void:
	## Schild und Markise über jedem eingetragenen Laden: im Feld zwischen Schaufenster und Gurtgesims (Maße wie im Fassaden-Shader)
	var ln: float = s["ln"]
	var gref: float = p["gref"]
	var nrm: Vector3 = s["nrm"]
	for iv: Array in ivs:
		var sn := _snap(run, s, iv)
		for op in openings:
			if float(op[0]) < sn.y and float(op[1]) > sn.x:
				# größeres Reststück neben der Durchfahrt
				sn = Vector2(sn.x, op[0]) if float(op[0]) - sn.x > sn.y - float(op[1]) else Vector2(op[1], sn.y)
		var w := (sn.y - sn.x) * ln
		if w < 1.3:
			continue
		var along := (sn.x + sn.y) * 0.5
		var gy := gref + lerpf(s["ga"], s["gb"], along)
		var ledge := gref + float(p["y0"]) + float(p["fh"]) - 0.17                      # Unterkante des Gurtgesimses
		var arcade: bool = (int(p["flags"]) & BuildingFix.F_SGRAF) != 0 and int(p["era"]) == 10
		var head := minf(gy + 2.95, ledge - 0.13) if not arcade else minf(ledge - 0.38, gy + 4.7)
		var zone := maxf(ledge - head, 0.44)
		var y := minf(head + zone * 0.5, head + 0.55) if ledge - head >= 0.44 else ledge - 0.22
		var at := (s["a"] as Vector2).lerp(s["b"], along)
		var off := 0.125 if p.get("shopfront", false) else 0.0                            # vor dem Sandsteinband der Ladenzone
		var rec: Array = iv[3]
		var cat: String = SHOP_CATS[int(rec[2]) - 1] if float(rec[2]) > 0.5 else "other"
		FacadeSigns.shop(self, rec[3], cat, Vector3(at.x, y, at.y) + nrm * off, s["e"], w, zone, wall, int(p["era"]) <= 3 and int(p["style"]) <= 1,
			head - 0.02 if rec[4] and not arcade else NAN)


func _reveal(trim: Trim, a: Vector2, e: Vector2, nrm: Vector3, ln: float, op: Array, gy: float, col: Color) -> void:
	## Gewände um eine Durchfahrt: Pfosten und Sturz, 7 cm vor der Wand
	var y1: float = op[2]
	var x0 := float(op[0]) * ln
	var x1 := float(op[1]) * ln
	if x1 - x0 < 1.2 or y1 - gy < 1.8 or x0 < 0.22 or x1 > ln - 0.22:
		return
	var tang := Vector3(e.x, 0.0, e.y)
	var o := Vector3(a.x, 0.0, a.y)
	var f := nrm * 0.07
	for r: Array in [[x0 - 0.2, x0, gy - 0.2, y1 + 0.2], [x1, x1 + 0.2, gy - 0.2, y1 + 0.2], [x0, x1, y1, y1 + 0.2]]:
		var p0 := o + tang * float(r[0]) + Vector3(0.0, r[2], 0.0)
		var p1 := o + tang * float(r[1]) + Vector3(0.0, r[2], 0.0)
		var up := Vector3(0.0, float(r[3]) - float(r[2]), 0.0)
		trim.quad(p0 + f, p1 + f, p1 + up + f, p0 + up + f, nrm, col)
		trim.quad(p0, p0 + f, p0 + up + f, p0 + up, -tang, col)
		trim.quad(p1, p1 + f, p1 + up + f, p1 + up, tang, col)
		trim.quad(p0, p1, p1 + f, p0 + f, Vector3.DOWN, col)
		trim.quad(p0 + up, p1 + up, p1 + up + f, p0 + up + f, Vector3.UP, col)


func _plinth(trim: Trim, pa: Vector2, pb: Vector2, bot: float, yt: float, pr: float, nrm: Vector3, tang: Vector3, pc: Color) -> void:
	var o3 := nrm * pr
	var a0 := Vector3(pa.x, 0, pa.y)
	var c0 := Vector3(pb.x, 0, pb.y)
	var kp := trim.v.size()
	trim.quad(a0 + o3 + Vector3(0, bot, 0), c0 + o3 + Vector3(0, bot, 0), c0 + o3 + Vector3(0, yt, 0), a0 + o3 + Vector3(0, yt, 0), nrm, pc)
	trim.quad(a0 + o3 + Vector3(0, yt, 0), c0 + o3 + Vector3(0, yt, 0), c0 + Vector3(0, yt + 0.05, 0), a0 + Vector3(0, yt + 0.05, 0), (nrm * 0.6 + Vector3.UP).normalized(), pc)
	trim.far_quad(kp, kp + 1, kp + 2, kp + 3, nrm)
	for sg: float in [-1.0, 1.0]:
		var h := a0 if sg < 0.0 else c0
		trim.quad(h + Vector3(0, bot, 0), h + o3 + Vector3(0, bot, 0), h + o3 + Vector3(0, yt, 0), h + Vector3(0, yt + 0.05, 0), tang * sg, pc)


## Gesimse und Sockel: Vertexfarbe, Alpha = Oberfläche / 8 (shaders/facade_trim.gdshader)
class Trim:
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var c := PackedColorArray()
	var i := PackedInt32Array()
	var lo := PackedInt32Array()          # vereinfachte Fassung ab etwa 90 m: Gesims aus zwei Flächen, Sockel nur Ansicht

	func far_quad(a: int, b: int, c2: int, d: int, nrm: Vector3) -> void:
		## Rechteck der Fernfassung aus vorhandenen Punkten
		if (v[b] - v[a]).cross(v[c2] - v[a]).dot(nrm) > 0.0:
			lo.append_array([a, c2, b, a, d, c2])
		else:
			lo.append_array([a, b, c2, a, c2, d])

	func quad(p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3, nrm: Vector3, col: Color) -> void:
		var k := v.size()
		v.append(p0)
		v.append(p1)
		v.append(p2)
		v.append(p3)
		for _q in 4:
			n.append(nrm)
			c.append(col)
		if (p1 - p0).cross(p2 - p0).dot(nrm) > 0.0:
			i.append_array([k, k + 2, k + 1, k, k + 3, k + 2])
		else:
			i.append_array([k, k + 1, k + 2, k, k + 2, k + 3])

	func tri(p0: Vector3, p1: Vector3, p2: Vector3, nrm: Vector3, col: Color) -> void:
		var k := v.size()
		v.append(p0)
		v.append(p1)
		v.append(p2)
		for _q in 3:
			n.append(nrm)
			c.append(col)
		if (p1 - p0).cross(p2 - p0).dot(nrm) > 0.0:
			i.append_array([k, k + 2, k + 1])
		else:
			i.append_array([k, k + 1, k + 2])


# Gesimsprofile: Vector2(Ausladung, Höhe relativ zur Traufe), von unten nach oben
const PROF_MONUMENT := [Vector2(0.0, -1.0), Vector2(0.06, -1.0), Vector2(0.06, -0.76), Vector2(0.13, -0.70), Vector2(0.13, -0.46), Vector2(0.24, -0.40),
	Vector2(0.50, -0.34), Vector2(0.50, -0.17), Vector2(0.55, -0.10), Vector2(0.62, 0.02), Vector2(0.0, 0.08)]
const PROF_RICH := [Vector2(0.0, -0.70), Vector2(0.05, -0.70), Vector2(0.05, -0.42), Vector2(0.12, -0.36), Vector2(0.38, -0.29), Vector2(0.38, -0.13), Vector2(0.46, 0.0), Vector2(0.0, 0.05)]
const PROF_PLAIN := [Vector2(0.0, -0.34), Vector2(0.05, -0.34), Vector2(0.22, -0.20), Vector2(0.26, -0.06), Vector2(0.28, 0.0), Vector2(0.0, 0.04)]
const PROF_SHEET := [Vector2(0.0, -0.20), Vector2(0.06, -0.20), Vector2(0.06, 0.03), Vector2(0.0, 0.03)]
# Attika am Flachdach: Wandstück über der Dachfläche, Blechabdeckung mit Überstand, Rückseite zum Dach
const PROF_ATTIKA := [Vector2(0.0, -0.02), Vector2(0.0, 0.27), Vector2(0.05, 0.27), Vector2(0.05, 0.34), Vector2(-0.30, 0.34), Vector2(-0.30, 0.0)]


func _cornice(trim: Trim, runs: Array, p: Dictionary, y_top: float, col: Color, area: float, flat := false) -> void:
	## Kranzgesims als durchlaufendes Profil um das ganze Bauteil, an den Ecken auf Gehrung.
	var style: int = p["style"]
	var era: int = p["era"]
	var h: float = p["h"]
	if h < 2.9 or (style == 5 and h < 3.6):
		return
	var prof: Array = PROF_PLAIN
	var sc := 1.0
	var upstand := false
	if style in [2, 4, 5] or era in [11, 12, 15]:
		upstand = flat and h > 5.5 and area > 60.0
		prof = PROF_ATTIKA if upstand else PROF_SHEET
		if style != 2:
			col = Color(0.42, 0.44, 0.45, 5.5 / 8.0)             # Attikablech
	elif era >= 16:
		prof = PROF_MONUMENT
	elif (era <= 6 or era == 13) and not p.get("bare", false):
		prof = PROF_RICH
	if h < 4.2:
		sc = 0.6
	if area < 14.0:
		sc = 0.4                                                  # Türmchen, Dachhäuschen
	var segs: Array = []
	for r: Dictionary in runs:
		segs.append_array(r["segs"])
	var n := segs.size()
	var np := prof.size()
	for k in n:
		var s: Dictionary = segs[k]
		var ty := minf(y_top, s.get("top", y_top))
		if s["hid"] or s.has("on") or float(s["ln"]) < 0.05 or float(s["bot"]) > ty - 0.5:
			continue
		var nrm: Vector3 = s["nrm"]
		if style <= 1 and s.has("tc"):
			col = s["tc"]                                         # Parzellen eines Blocks haben eigene Gliederungsfarben
		var m := [nrm, nrm]
		var open := [true, true]
		for q in 2:
			var o: Dictionary = segs[(k + n - 1) % n] if q == 0 else segs[(k + 1) % n]
			if n < 2 or o["hid"] or o.has("on") or absf(minf(y_top, o.get("top", y_top)) - ty) > 0.05:
				continue
			var e0: Vector2 = o["b"] if q == 0 else o["a"]
			if e0.distance_to(s["a"] if q == 0 else s["b"]) > 0.12:
				continue
			var nn: Vector3 = o["nrm"]
			var d := nn.dot(nrm)
			if d < -0.7:
				continue
			m[q] = (nrm + nn) / (1.0 + d)
			open[q] = false
		# Für die Dachrinne: Längung je Meter Ausladung an beiden Enden, und ob beide Nachbarn anschließen (FacadeRelief.gutter)
		var along := Vector3((s["e"] as Vector2).x, 0.0, (s["e"] as Vector2).y)
		s["mitre"] = Vector3(-along.dot(m[0]), along.dot(m[1]), 0.0 if open[0] or open[1] else 1.0)
		s["sc"] = sc                                              # an Türmchen und niedrigen Häusern ist das Gesims kleiner, die Rinne rückt mit
		var a := Vector3((s["a"] as Vector2).x, ty, (s["a"] as Vector2).y)
		var c := Vector3((s["b"] as Vector2).x, ty, (s["b"] as Vector2).y)
		var k0 := trim.v.size()
		for i in np - 1:
			var q0: Vector2 = prof[i] * sc
			var q1: Vector2 = prof[i + 1] * sc
			var d2 := (q1 - q0).normalized()
			trim.quad(a + m[0] * q0.x + Vector3(0, q0.y, 0), c + m[1] * q0.x + Vector3(0, q0.y, 0),
				c + m[1] * q1.x + Vector3(0, q1.y, 0), a + m[0] * q1.x + Vector3(0, q1.y, 0), nrm * d2.y + Vector3(0, -d2.x, 0),
				_face_tone(p) if upstand and i == 0 else col)
		# Ferne: vom Ansatz des Profils zur Vorderkante, von dort zurück zur Traufe
		var last := k0 + (np - 2) * 4
		trim.far_quad(k0, k0 + 1, last + 1, last, (nrm + Vector3.DOWN * 0.4).normalized())
		trim.far_quad(last, last + 1, last + 2, last + 3, Vector3.UP)
		var tang := Vector3((s["e"] as Vector2).x, 0.0, (s["e"] as Vector2).y)
		for q in 2:
			if not open[q]:
				continue
			var h0 := a if q == 0 else c
			for i in range(1, np - 1):
				var q1: Vector2 = prof[i] * sc
				var q2: Vector2 = prof[i + 1] * sc
				var q0: Vector2 = prof[0] * sc
				trim.tri(h0 + nrm * q0.x + Vector3(0, q0.y, 0), h0 + nrm * q1.x + Vector3(0, q1.y, 0), h0 + nrm * q2.x + Vector3(0, q2.y, 0),
					tang * (-1.0 if q == 0 else 1.0), col)


static func _face_tone(p: Dictionary) -> Color:
	## Wandfarbe für angesetzte Bauteile (facade_trim: Alpha = Oberfläche / 8)
	var c: Color = p["wall"]
	c.a = (float(p["layer"]) + 0.5) / 8.0
	return c


func _ornaments(walls: Surf, col: Color, k2: Vector4, k3: Vector4, b: Dictionary, p: Dictionary, runs: Array, door_run: Dictionary, pitched: bool, grounded: bool) -> void:
	## Balkone, Loggien und plastischer Schmuck am Fensterraster
	if float(p["h"]) < 3.6:
		return
	for run: Dictionary in runs:
		var rp: Dictionary = run.get("pl", p)
		var run_k: Array = run.get("keys", [col, col, k2, k3])
		for s: Dictionary in run["segs"]:
			var rk: Array = s.get("keys", run_k)
			PhotoFacades.note_wall(tile_key, s["a"], s["b"])
			if s["hid"]:
				continue
			if pitched:
				FacadeRelief.gutter(_relief, _cell_of, s.get("p", rp), s)
			if float(s["ln"]) < 2.4 and not (float(s["ln"]) > 1.9 and run.has("v_balkon")):
				continue
			var mid := ((s["a"] as Vector2) + (s["b"] as Vector2)) * 0.5
			if Landmarks.on_photo_wall(mid) or PhotoFacades.covers(tile_key, mid):
				continue
			var shop := _is_shopfront(b, rp, run, s) or not _shop_intervals(b, s["a"], s["b"], s["ln"]).is_empty()
			var main: bool = is_same(run, door_run) or run.has("pl") and float(run["door"]) >= 0.0
			s["street"] = int(rp["era"]) in [8, 9, 10] and _street_side(mid, Vector2(s["nrm"].x, s["nrm"].z)) > 0.3
			if grounded and not s["nowin"]:
				_balconies(walls, rk[0], rk[2], rk[3], rp, run, s, main)
			FacadeRelief.edge(_relief, _cell_of, s.get("p", rp), run, s, pitched, shop, main)
			for x: Dictionary in s.get("bays", []):
				_bays.append([rp, rk[2], rk[3], s, x])
	if not grounded:
		return
	# Ecktürmchen an freien, etwa rechtwinkligen Hausecken (zwei Straßenfassaden)
	var n := runs.size()
	for i in n:
		var r0: Dictionary = runs[i]
		var r1: Dictionary = runs[(i + 1) % n]
		if n < 3 or int(r0["n"]) == 0 or int(r1["n"]) == 0 or float(r0["len"]) < 7.0 or float(r1["len"]) < 7.0:
			continue
		var s0: Dictionary = (r0["segs"] as Array)[-1]
		var s1: Dictionary = (r1["segs"] as Array)[0]
		var da: Vector2 = s0["e"]
		var db: Vector2 = s1["e"]
		var pb: Vector2 = s1["a"]
		if absf(da.dot(db)) > 0.35 or da.cross(db) <= 0.0 or (s0["b"] as Vector2).distance_to(pb) > 0.1 or PhotoFacades.covers(tile_key, pb):
			continue
		# nur an Straßenecken: beide Wände brauchen eine Straße davor, an Hofecken und Seitenflügeln steht kein Turm
		if not roads.is_empty() and (_street_side(((s0["a"] as Vector2) + (s0["b"] as Vector2)) * 0.5, Vector2(da.y, -da.x)) < 0.4
				or _street_side((pb + (s1["b"] as Vector2)) * 0.5, Vector2(db.y, -db.x)) < 0.4):
			continue
		var tw := FacadeRelief.corner(p, r0, r1, pb, (Vector2(da.y, -da.x) + Vector2(db.y, -db.x)).normalized())
		if not tw.is_empty():
			_bays.append([p, k2, k3, s0, tw])


func _balcony_kind(p: Dictionary, s: Dictionary) -> int:
	## Balkonform eines Hauses: 0 keine, 1 und 2 Sandsteinplatte auf Konsolen mit Eisengitter, 3 geschlossene Putzbrüstung, 4 Betonplatte mit Geländer,
	## 5 Gitter vor bodentiefem Fenster. Das Stadtteilprofil gibt sie vor (Feld "pf"). An Dresdner Straßenfronten der Gründerzeit ist der
	## Balkon die Ausnahme: ohne Beleg keiner. An der Rückwand ist er die Regel, dort bleibt es beim Los über die Bauform.
	var era: int = p["era"]
	var old := era < 11
	var set_by: int = p["balcony"]
	var seed: float = p["seed"]
	var lot := _h11(seed * 83.1)
	var nrm: Vector3 = s["nrm"]
	var street := roads.is_empty() or _street_side(((s["a"] as Vector2) + (s["b"] as Vector2)) * 0.5, Vector2(nrm.x, nrm.z)) > 0.3
	if not street:
		var face: Vector2 = p.get("front", Vector2.ZERO)
		if old and face != Vector2.ZERO and face.dot(Vector2(nrm.x, nrm.z)) > -0.6:
			return 0                                      # Seitenwand eines freistehenden Hauses
		return 2 if old else 4
	if set_by >= 0:
		return set_by
	if old or p.get("quiet", false) or p.get("bare", false) or _h11(seed * 29.3) < 0.30:
		return 0
	return 4 if era == 11 or lot < 0.72 else 3


func _balcony_axis(p: Dictionary, run: Dictionary, col: int, share: float) -> bool:
	## Achsen mit Balkon: an Altbauten die Mitte oder zwei Achsen im gleichen Abstand von den Hausecken, an Neubauten im ganzen Haus jede
	## zweite oder dritte Achse, von beiden Hausecken aus gezählt
	var n: int = run["n"]
	var lot := _h11(float(p["seed"]) * 47.7)
	if int(p["era"]) >= 11:
		return mini(col, n - 1 - col) % (2 if lot < 0.45 else 3) == (1 if n >= 4 else 0)
	if n >= 3 and n <= 9:
		if lot < 0.42:
			return absf(float(col) - float(n - 1) * 0.5) < 0.6
		if lot < 0.84:
			var edge := 1 if n >= 5 else 0
			return col == edge or col == n - 1 - edge
	return _h21(float(col) * 1.37 + float(run["id"]) * 3.1, float(p["seed"]) * 57.0) <= share


func _balconies(walls: Surf, wall_col: Color, k2: Vector4, k3: Vector4, p: Dictionary, run: Dictionary, s: Dictionary, main: bool) -> void:
	var style: int = p["style"]
	var era: int = p["era"]
	var rows: int = p["rows"]
	if FacadeVorgaben.listed(p, "balkon") and style != 2:
		_listed_balconies(walls, wall_col, k2, k3, p, run, s)
		return
	if s.has("top"):
		return                                                # abgesenkte Traufe: nur belegte Balkone
	if rows < 3 or p["mono"] or p.get("plain", false) or int(run["n"]) < 2 or float(s["wmin"]) > float(p["gref"]) - 0.2:
		return
	# Epoche (tools/facade_eras.py): vor 1850 und in den Siedlungsbauten keine Balkone dieser Art; Loggien der
	# 1920er und 1950er setzt der Fassaden-Baukasten (FacadeRelief)
	if era in [1, 2, 3, 8, 9, 10, 14, 15]:
		return
	if style == 2:
		if s.has("loggia"):
			FacadeRelief.loggias(_relief, _cell_of, p, run, s)
		return
	if not style in [0, 3, 6]:
		return
	var kind := _balcony_kind(p, s)
	if kind <= 0:
		return
	var pitch: float = run["pitch"]
	var need: float = BALC_NEED[kind]
	if pitch < need - 0.35:
		return
	var share := 0.4 if style == 3 else (0.22 if era < 11 else 0.34)
	var acc: float = s["acc"]
	var ln: float = s["ln"]
	var sx := minf(1.0, (pitch - 0.06) / need)
	var bays := FacadeRelief.erkers(p, run, s, main)
	for col in int(run["n"]):
		var along := (float(col) + 0.5) * pitch - acc
		if along < need * 0.5 or along > ln - need * 0.5 or not _balcony_axis(p, run, col, share):
			continue
		if bays.any(func(q: Array) -> bool: return absf(along - float(q[4])) < 1.2 + need * sx * 0.5):
			continue
		if era == 11 and float(run["door"]) >= 0.0 and col == int(float(run["door"]) / pitch):
			continue                                          # Treppenhaus über der Haustür
		_balcony_stack(walls, wall_col, k2, k3, p, run, s, col, along, kind, 1, rows - (2 if rows >= 5 and style in [0, 6] and era < 11 else 1))


const BALC_MODELS := ["", "fr_balk_gitter_i", "fr_balk_gitter_i", "fr_balk_brust_m", "balcony_modern", "balcony_rail_french"]
# Breite des Modells, Lage seines Nullpunkts unter dem Geschossboden (MANIFEST floor_y) und Unterkante der Konsolen
const BALC_NEED := [0.0, 2.1, 2.1, 2.35, 3.1, 1.32]
const BALC_FLOOR := [0.0, 0.0, 0.0, 0.0, -0.18, 0.04]
const BALC_LOW := [0.0, -0.83, -0.83, -0.83, -0.30, 0.0]


func _listed_balconies(walls: Surf, wall_col: Color, k2: Vector4, k3: Vector4, p: Dictionary, run: Dictionary, s: Dictionary) -> void:
	## Balkone, deren Achse und Geschosse bekannt sind (FacadeVorgaben)
	var given: Dictionary = run.get("v_balkon", {})
	for col: int in given:
		var q: Array = given[col]
		var along := (float(col) + 0.5) * float(run["pitch"]) - float(s["acc"])
		if col < 0 or q.size() < 4 or along < 0.7 or along > float(s["ln"]) - 0.7:
			continue
		var kind := clampi(int(q[4]), 1, 5) if q.size() > 4 else (2 if int(p["era"]) < 11 else 4)
		var r1 := mini(int(q[3]), int(p["rows"]) - 1)
		# Reicht das Dach hier tiefer herab, endet die Reihe mit den Fenstern darunter
		while r1 > 0 and float(p["gref"]) + float(p["y0"]) + float(r1) * float(p["fh"]) + float(p["wy"]) > float(s.get("wmax", INF)):
			r1 -= 1
		_balcony_stack(walls, wall_col, k2, k3, p, run, s, col, along, kind, maxi(int(q[2]), 1), r1)


func _balcony_stack(walls: Surf, wall_col: Color, k2: Vector4, k3: Vector4, p: Dictionary, run: Dictionary, s: Dictionary, col: int, along: float,
		kind: int, r0: int, r1: int) -> void:
	## Balkone einer Fensterachse in den Geschossen r0 bis r1, jeder mit Balkontür
	var model: String = BALC_MODELS[kind]
	if kind > 3 and StreetLife.parts(model).is_empty():
		return
	var need: float = BALC_NEED[kind]
	var sx := minf(1.0, (float(run["pitch"]) - 0.06) / need)
	if kind == 5:
		sx = (float(p["ww"]) + 0.10) / 1.28
	var nrm: Vector3 = s["nrm"]
	var basis := Basis(Vector3.UP.cross(-nrm).normalized(), Vector3.UP, -nrm)   # Modell -Z = nach außen
	var f0: float = float(p["gref"]) + float(p["y0"])
	var fh: float = p["fh"]
	var wp: Vector2 = (s["a"] as Vector2) + (s["e"] as Vector2) * along
	for op: Vector3 in s.get("open", []):
		# Platte und Konsolen ragten in eine hohe Durchfahrt
		if along + need * sx * 0.5 > op.x - 0.2 and along - need * sx * 0.5 < op.y + 0.2 and f0 + fh + float(BALC_LOW[kind]) < op.z:
			r0 = maxi(r0, 2)
	for r in range(r0, r1 + 1):
		var yf := f0 + float(r) * fh + 0.04
		if yf < float(s["wmin"]) + 0.5:
			continue                                          # davor steht ein Anbau
		var xf := Transform3D(basis.scaled_local(Vector3(sx, 1, 1)), Vector3(wp.x, f0 + float(r) * fh + float(BALC_FLOOR[kind]), wp.y) + nrm * 0.02)
		match kind:
			1, 2:
				_deco_part(model, wp, xf, Color.WHITE)
				_deco_part("fr_balk_platte_m", wp, xf, FacadeRelief._tones(p)["s"])
			3:
				_deco_part(model, wp, xf, _face_tone(p))
			_:
				var key := [model, _cell_of(wp)]
				if not _deco.has(key):
					_deco[key] = []
				_deco[key].append(xf)
		# Balkontür: dasselbe Fenster, bis zum Fußboden verlängert
		_window_quad(walls, wall_col, p, k2, k3, s, along, yf, k3.x, k3.z + k3.y - 0.04, 0.0, int(run["id"]) + col * 3 + r * 11)
		if not s.has("doors"):
			s["doors"] = []
		s["doors"].append(Vector2(along, yf))


func _deco_part(model: String, wp: Vector2, xf: Transform3D, col: Color) -> void:
	## Bauteil des Fassadenbaukastens mit eigener Farbe je Stück
	var key := [model, _cell_of(wp)]
	var rec: Array = _relief.get(key, [])
	if rec.is_empty():
		rec = [[], []]
		_relief[key] = rec
	(rec[0] as Array).append(xf)
	(rec[1] as Array).append(col)


func _index_roads() -> void:
	_road_grid.clear()
	for r: Dictionary in roads:
		if String(r.get("cls", "")) == "service" or r.get("bridge", false):
			continue
		var pts: Array = r["pts"]
		for i in pts.size() - 1:
			var a := Vector2(pts[i][0], pts[i][1])
			var c := Vector2(pts[i + 1][0], pts[i + 1][1])
			var steps := maxi(1, ceili(a.distance_to(c) / 32.0))
			var last := Vector2i(1 << 30, 0)
			for k in steps + 1:
				var cell := Vector2i((a.lerp(c, float(k) / steps) / 32.0).floor())
				if cell != last:
					last = cell
					if not _road_grid.has(cell):
						_road_grid[cell] = []
					(_road_grid[cell] as Array).append([a, c])


var _hgrid := PackedFloat32Array()      # Traufhöhen im 4-m-Raster, nur während build()
var _hg_o := Vector2.ZERO
var _hg_w := 0


func _index_heights(blds: Array) -> void:
	## Grundrisse zeilenweise ins Raster füllen; die Scheiben fragen es nach der Häuserzeile gegenüber (_opposite)
	var lo := Vector2(INF, INF)
	var hi := Vector2(-INF, -INF)
	for b: Dictionary in blds:
		var bb: Rect2 = b["_bb"]
		lo = lo.min(bb.position)
		hi = hi.max(bb.end)
	if blds.is_empty() or hi.x - lo.x > 6000.0 or hi.y - lo.y > 6000.0:
		return
	_hg_o = lo
	_hg_w = ceili((hi.x - lo.x) / 4.0) + 1
	_hgrid.resize(_hg_w * (ceili((hi.y - lo.y) / 4.0) + 1))
	_hgrid.fill(-INF)
	for b: Dictionary in blds:
		if float(b["eave"]) < 2.5 or b.get("elev", false):
			continue
		var top := float(b["ref"]) + float(b["eave"])
		var bb: Rect2 = b["_bb"]
		var r: PackedVector2Array = b["_poly"]
		var n := r.size()
		for iy in range(int((bb.position.y - lo.y) / 4.0), int((bb.end.y - lo.y) / 4.0) + 1):
			var y := lo.y + (float(iy) + 0.5) * 4.0
			var xs: Array = []
			for i in n:
				var a := r[i]
				var c := r[(i + 1) % n]
				if (a.y <= y) != (c.y <= y):
					xs.append(a.x + (y - a.y) / (c.y - a.y) * (c.x - a.x))
			xs.sort()
			for q in range(0, xs.size() - 1, 2):
				for ix in range(ceili((float(xs[q]) - lo.x) / 4.0 - 0.5), floori((float(xs[q + 1]) - lo.x) / 4.0 - 0.5) + 1):
					var k := iy * _hg_w + ix
					_hgrid[k] = maxf(_hgrid[k], top)


func _opposite(mid: Vector2, nrm: Vector2, gref: float) -> float:
	## Was steht gegenüber? Abstand (6 m * 1,16^i) und Traufhöhe (1 + 2 j Meter über gref) als Alpha der Vertexfarbe: i * 16 + j, j = 0
	## heißt freier Blick. Es zählt das Haus, das den Himmel am weitesten verdeckt. 1 = unbekannt, weil der Blick die Kachel verlässt.
	if _hgrid.is_empty():
		return 1.0
	var best := _look(mid, nrm, gref)
	if best.x < 0.0:
		return 1.0
	if best.y < 1.0 or best.y >= 144.0:
		# Einmündung oder Lücke gegenüber: Schräg gesehen spiegelt sich die Zeile daneben. Der Blick 35 Grad zur Seite legt 1,22 mal
		# so viel Weg bis zur selben Flucht zurück, das ist rund eine Stufe
		for side: float in [-0.7, 0.7]:
			var f := _look(mid, (nrm + Vector2(-nrm.y, nrm.x) * side).normalized(), gref)
			if f.x * 1.22 > best.x * 1.3:
				best = Vector2(f.x * 1.22, f.y - 16.0 if f.y >= 16.0 else f.y)
	return (best.y + 0.3) / 255.0


func _look(mid: Vector2, dir: Vector2, gref: float) -> Vector2:
	## Höchste Verdeckung in einer Blickrichtung: (Steigung, Abstand und Höhe wie in _opposite), x = -1: Blick verlässt die Kachel
	var home := Vector2i(floori((mid.x - 1000.0) / 2000.0), floori((mid.y - 200.0) / 2000.0))
	var d := 6.0
	var best := 0.0
	var code := 0
	for i in 16:
		var q := mid + dir * d
		if Vector2i(floori((q.x - 1000.0) / 2000.0), floori((q.y - 200.0) / 2000.0)) != home:
			return Vector2(best if code > 0 else -1.0, code)
		var ix := int((q.x - _hg_o.x) / 4.0)
		var k := int((q.y - _hg_o.y) / 4.0) * _hg_w + ix
		if q.x > _hg_o.x and q.y > _hg_o.y and ix < _hg_w and k < _hgrid.size():
			var h := _hgrid[k] - gref
			if h > 2.5 and (h - 2.0) / d > best:
				best = (h - 2.0) / d
				code = i * 16 + clampi(roundi((h - 1.0) * 0.5), 1, 14)
		d *= 1.16
	return Vector2(best, code)


func _street_side(mid: Vector2, nrm: Vector2, reach := 32.0) -> float:
	## 1 = Wand steht direkt an einer Straße und zeigt zu ihr, 0 = keine Straße davor
	var best := 0.0
	var c0 := Vector2i((mid / 32.0).floor())
	var n := ceili(reach / 32.0)
	for x in range(c0.x - n, c0.x + n + 1):
		for y in range(c0.y - n, c0.y + n + 1):
			for q: Array in _road_grid.get(Vector2i(x, y), []):
				var d := Geometry2D.get_closest_point_to_segment(mid, q[0], q[1]) - mid
				var l := d.length()
				if l < reach and l > 0.5 and d.dot(nrm) > l * 0.6:
					best = maxf(best, 1.0 - l / reach)
	return best


func _door(b: Dictionary, p: Dictionary, runs: Array, numbered := true) -> Dictionary:
	## Hauseingang auf einer Fensterachse nahe der Mitte der längsten freien Wand (Straßenseite zählt bis zum Dreifachen),
	## nicht vor einem Laden; dazu Hausnummer.
	## Merkt die Achse im Wandzug (der Shader lässt dort das Erdgeschossfenster weg) und gibt den Wandzug zurück.
	var style: int = p["style"]
	var era: int = p["era"]
	if style == 5 or float(p["h"]) < 3.0 or p.get("nodoor", false):
		return {}
	var best: Dictionary = {}
	var best_s: Dictionary = {}
	var best_x := 0.0
	var known := (p["vor"] as Dictionary).has("eingang")          # Lage bekannt: nur diese Wand und, wenn genannt, diese Achse
	var least := 2.4 if known else 4.0                            # belegte Türen stehen auch in gekappten Hausecken von knapp 3 m
	var best_score := least
	for run: Dictionary in runs:
		if int(run["n"]) == 0 or run.has("gable") or known and not run.has("v_eingang"):
			continue
		var pitch: float = run["pitch"]
		for s: Dictionary in run["segs"]:
			var ln: float = s["ln"]
			if ln <= least or s["hid"] or float(s["wmin"]) > float(p["gref"]) - 0.2 or absf(float(s["ga"]) - float(s["gb"])) > ln * (0.22 if known else 0.15):
				continue
			var a: Vector2 = s["a"]
			var c: Vector2 = s["b"]
			if ln * 3.6 <= best_score:
				continue
			var n3: Vector3 = s["nrm"]
			var score := ln if _road_grid.is_empty() else ln * (1.0 + 2.6 * _street_side((a + c) * 0.5, Vector2(n3.x, n3.z)))
			if score <= best_score or _near_passage(b, a, c) or PhotoFacades.covers(tile_key, (a + c) * 0.5):
				continue
			var shop_iv := _shop_intervals(b, a, c, ln)
			var bx := -1.0
			var bd := 1e9
			for col in int(run["n"]):
				if known and not run["v_eingang"].has(col) and not run["v_eingang"].has(-1):
					continue
				var x := (float(col) + 0.5) * pitch
				var along := x - float(s["acc"])
				if known:
					# das Portal ist 1,9 m breit: in einer schmalen Achse am Hausrand rückt es ein paar Zentimeter nach innen
					var inner := clampf(along, 1.0, ln - 1.0)
					if absf(inner - along) > 0.15:
						continue
					x += inner - along
					along = inner
				elif along < 1.1 or along > ln - 1.1:
					continue
				var taken := false
				for iv in shop_iv:
					if along > float(iv[0]) * ln - 1.1 and along < float(iv[1]) * ln + 1.1:
						taken = true
				if not taken and absf(along - ln * 0.5) < bd:
					bd = absf(along - ln * 0.5)
					bx = x
			if bx >= 0.0:
				best = run
				best_s = s
				best_x = bx
				best_score = score
	if best.is_empty():
		return {}
	var model := "door_portal" if style in [0, 1, 6] and era != 11 and era != 12 and era != 8 else "door_modern"
	if StreetLife.parts(model).is_empty():
		return best
	best["door"] = best_x
	var nrm: Vector3 = best_s["nrm"]
	p["front"] = Vector2(nrm.x, nrm.z)
	var along2 := best_x - float(best_s["acc"])
	var wp: Vector2 = (best_s["a"] as Vector2) + (best_s["e"] as Vector2) * along2
	var gy := float(p["gref"]) + lerpf(best_s["ga"], best_s["gb"], along2 / float(best_s["ln"]))
	var basis := Basis(Vector3.UP.cross(-nrm).normalized(), Vector3.UP, -nrm)
	# große Bauten bekommen ein größeres Portal; niedrige Häuser eines, das unter das Obergeschoss passt
	var sc := clampf((float(p["y0"]) + float(p["fh"]) - 0.35) / 3.32, 0.74, 1.45 if p["mono"] else 1.0)
	# Türblatt: Naturholz oder deckend gestrichen, in den gedeckten Tönen der Altbautüren
	var pick := int(_h11(float(p["seed"]) * 41.7) * 7.999)
	var painted := model == "door_portal" and pick >= DOOR_WOOD.size()
	var key := [model + "#%d%s" % [int(_h11(float(p["seed"]) * 67.3) * 97.0) % FacadeRelief.DOOR_LEAVES, "#l" if painted else ""] if model == "door_portal" else model, _cell_of(wp)]
	if not _doors.has(key):
		_doors[key] = [[], [], []]
	_doors[key][0].append(Transform3D(basis.scaled_local(Vector3(sc, sc, 1.0)), Vector3(wp.x, gy, wp.y) + nrm * 0.02))
	haustueren.append([String(b.get("gid", b["id"])), Vector3(wp.x, gy, wp.y), nrm])
	var stone: Color = p["trim"]
	stone.a = (7.5 if (int(p["flags"]) & BuildingFix.F_STONE) != 0 else 1.5) / 8.0
	_doors[key][1].append(stone)
	_doors[key][2].append(DOOR_PAINT[pick - DOOR_WOOD.size()] if painted else DOOR_WOOD[pick % DOOR_WOOD.size()])
	# Platz bis zu den Enden des Wandstücks: Neben einer Tür in einer schmalen Hausecke hingen die Schilder sonst über die Kante
	var right := along2 if (best_s["e"] as Vector2).dot(Vector2(basis.x.x, basis.x.z)) > 0.0 else float(best_s["ln"]) - along2
	var left := float(best_s["ln"]) - right
	var side := -basis.x if right >= 1.26 * sc or right >= left else basis.x          # -basis.x: vom Betrachter aus rechts
	var hn: String = b.get("hn", "")
	if hn != "" and numbered:
		# Dresdner Hausnummer: weiße Ziffern auf blauem Emailleschild, rechts neben der Tür
		var sign := Vector3(wp.x, gy + 2.45, wp.y) + side * 1.12 * sc
		var above := gy + 3.32 * sc + 0.13
		if model == "door_portal" and float(best["pitch"]) - float(p["ww"]) * 0.5 - 0.16 < 1.24 * sc and above + 0.15 < float(p["gref"]) + float(p["y0"]) + float(p["fh"]):
			sign = Vector3(wp.x, above, wp.y)          # enge Achsen: neben der Tür beginnt schon das Fenstergewände
		_hn_plates.append([sign + nrm * 0.085, basis, hn])
	var home := str(b.get("gid", b["id"]))
	if _plates.has(home):
		# Praxen und Kanzleien: Schilder rechts neben der Tür, unter der Hausnummer
		FacadeSigns.plates(self, _plates[home], Vector3(wp.x, gy + 1.92, wp.y) + side * (1.26 * sc) + nrm * 0.02, Basis(-basis.x, Vector3.UP, nrm))
		_plates.erase(home)
	if not p["mono"]:
		# Klingeltableau links neben der Tür; bei Siedlungs- und Neubauten dazu die Briefkastenanlage
		var lside := basis.x if left >= 1.2 * sc or left >= right else -basis.x
		_door_bits.append(Transform3D(basis * Basis.from_scale(Vector3(0.14, 0.32, 0.02)), Vector3(wp.x, gy + 1.38, wp.y) + lside * (1.12 * sc if model == "door_portal" else 1.02) + nrm * 0.08))
		if (style == 3 or style == 2) and maxf(left, right) > 1.9:
			_door_bits.append(Transform3D(basis * Basis.from_scale(Vector3(0.62, 0.34, 0.07)), Vector3(wp.x, gy + 1.2, wp.y) + lside * 1.55 + nrm * 0.05))
	return best


func _near_passage(b: Dictionary, p0: Vector2, p1: Vector2) -> bool:
	## keine Tür in eine Durchfahrt stellen (stand z. B. mitten im Georgentor und versperrte es)
	for ps in _pass_by_b.get(str(b.get("id", "")), []):
		var pp: Array = ps["pts"]
		var half_w := float(ps.get("w", 4.0)) * 0.5 + 2.0
		for i in pp.size() - 1:
			var a2 := Vector2(pp[i][0], pp[i][1])
			var b2 := Vector2(pp[i + 1][0], pp[i + 1][1])
			if Geometry2D.segment_intersects_segment(p0, p1, a2, b2) != null:
				return true
			if Geometry2D.get_closest_point_to_segment((p0 + p1) * 0.5, a2, b2).distance_to((p0 + p1) * 0.5) < half_w:
				return true
	return false


static var _red_roofs := {}          # Kennungen geneigter Dächer, die im Luftbild rot sind (tools/dachfarben.gd)
static var _red_lock := Mutex.new()


static func _roof_tone(b: Dictionary, pitched: bool) -> Color:
	## Die Kartendaten kennen nur sichere rote Dächer. Allen mittelgrauen Schrägdächern gaben sie per Zufall einen von drei Tönen, zwei
	## davon braun, und Braun wird hier als Ziegel gedeckt. Rot wird deshalb nur, was im Luftbild rot ist, die beiden Brauntöne (am
	## Farbverhältnis eindeutig) werden Schiefergrau.
	var c := Color.from_string(str(b["roof_col"]), Color(0.5, 0.35, 0.3))
	if not pitched or c.r <= 0.0:
		return c
	_red_lock.lock()
	if _red_roofs.is_empty():
		_red_roofs[""] = true
		var d = JSON.parse_string(FileAccess.get_file_as_string("res://assets/models/facade/rote_daecher.json"))
		if d is Dictionary:
			for k in d:
				for g in d[k]:
					_red_roofs[g] = true
	_red_lock.unlock()
	var brown := absf(c.g / c.r - 0.833) < 0.012 and absf(c.b / c.r - 0.75) < 0.012 or absf(c.g / c.r - 0.682) < 0.012 and absf(c.b / c.r - 0.545) < 0.012
	var v := c.get_luminance()
	if _red_roofs.has(str(b.get("gid", " "))) and c.r < c.g * 1.6:
		var f := 0.86 + 0.28 * _h11(float(str(b["gid"]).hash() % 9973))
		return Color(0.47 * f, 0.24 * f, 0.18 * f)
	if brown:
		v *= 0.98 if c.g / c.r > 0.8 else 0.90
		return Color(v * 0.97, v, v * 1.06)
	return c


static func _roof_code(b: Dictionary, p: Dictionary, c: Color, pitched: bool) -> float:
	## Dachdeckung aus Neigung, Luftbildfarbe und Bauzeit (Oberflächen siehe shaders/roof.gdshader), als Alpha der Vertexfarbe
	var era: int = p["era"]
	var style: int = p["style"]
	var h := _h11(float(p["seed"]) * 71.3)
	var t := 0
	if not pitched:
		t = 5 if h < 0.45 else (6 if h < 0.75 else 4)
		if float(p["h"]) < 3.6:
			t = 5
	elif c.h > 0.28 and c.h < 0.55 and c.s > 0.12:
		t = 8                                                     # Kupfer, patiniert
	elif c.s < 0.16 or (c.h > 0.5 and c.h < 0.8):
		t = 2 if era <= 7 or era >= 13 else 1
		if style in [4, 5] or c.get_luminance() > 0.62:
			t = 7
	else:
		t = (0 if h < 0.7 else 3) if era <= 7 or era in [13, 14, 16, 17, 18, 19] else (1 if h < 0.75 else 0)
		if style == 5 and h > 0.5:
			t = 6
	if bool(b.get("elev", false)) and not pitched:
		t = 7
	return (float(t) + 0.5) / 16.0


var _hn_plates: Array = []
var _door_bits: Array = []


func _flush_door_bits() -> void:
	if _door_bits.is_empty():
		return
	var mesh := BoxMesh.new()
	mesh.size = Vector3.ONE
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.62, 0.63, 0.64)
	mat.metallic = 0.8
	mat.roughness = 0.38
	mesh.material = mat
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh
	RenderUtil.fill_multimesh(mm, _door_bits)
	var inst := MultiMeshInstance3D.new()
	inst.multimesh = mm
	inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(inst)
	_door_bits = []


func _flush_numbers() -> void:
	if _hn_plates.is_empty():
		return
	var font := load("res://assets/fonts/NotoSans-CondensedBold.ttf") as FontFile
	var mesh := BoxMesh.new()
	mesh.size = Vector3(0.24, 0.18, 0.015)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.1, 0.22, 0.52)
	mat.roughness = 0.35
	mesh.material = mat
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh
	var hx: Array = []
	for e in _hn_plates:
		hx.append(Transform3D(e[1], e[0]))
	RenderUtil.fill_multimesh(mm, hx)
	for e in _hn_plates:
		var lb := {}
		lb.text = e[2]
		lb.font = font
		lb.font_size = 48
		lb.pixel_size = 0.0026
		lb.modulate = Color(0.96, 0.96, 0.96)
		lb.shaded = true
		lb.double_sided = false
		lb.visibility_range_end = 30.0
		var face: Basis = e[1]
		# Schild-Vorderseite zeigt nach außen (= -basis.z); Label3D ist von +Z lesbar -> um 180° drehen
		var fb := face * Basis(Vector3.UP, PI)
		lb.transform = Transform3D(fb, (e[0] as Vector3) - face.z * 0.01)
		_label_specs.append(lb)
	var inst := MultiMeshInstance3D.new()
	inst.multimesh = mm
	inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(inst)
	_hn_plates.clear()


func _cell_of(wp: Vector2) -> Vector2i:
	## Zelle der Bauteile: klein genug, dass Vereinfachung und Sichtweite nah an der Kamera greifen
	return Vector2i(floori((wp.x + world_half) / DECO_CELL), floori((wp.y + world_half) / DECO_CELL))


# Türblätter: Farbe wird mit der Holztextur (mittleres Orangebraun) multipliziert
# Naturholz: Faktoren auf die Maserung. Die Textur ist im Mittel kräftig orange (sRGB 0,34/0,21/0,12), Grün und Blau werden deshalb
# angehoben: Eiche, Nussbaum, dunkel gebeizt, Mokka
const DOOR_WOOD := [Color(1.30, 1.52, 1.75), Color(0.99, 1.11, 1.34), Color(0.75, 0.87, 1.15), Color(1.13, 1.38, 1.80)]
# Deckend gestrichen (Anstrich wie Fensterläden, Alpha = Oberfläche 1): Flaschengrün, Graublau, Ochsenblut, Steingrau
const DOOR_PAINT := [Color(0.17, 0.25, 0.20, 1.5 / 8.0), Color(0.29, 0.35, 0.39, 1.5 / 8.0), Color(0.31, 0.15, 0.13, 1.5 / 8.0), Color(0.45, 0.44, 0.40, 1.5 / 8.0)]
static var _door_cache := {}
static var _door_lock := Mutex.new()
var _doors := {}
var _halls: Array = []                    # Fahrzeughallen hinter offenen Toren (FacadeGates)


static func _door_parts(model: String) -> Array:
	## Türmodell nach Materialien zerlegt: [Mesh, Transform, Rolle]. Rolle 1 = Gewände (Oberfläche des Hauses), 2 = Holz, 0 = fest.
	_door_lock.lock()
	var res: Array = _door_cache.get(model, [])
	_door_lock.unlock()
	if not res.is_empty():
		return res
	var bits := model.split("#")                          # "door_portal#2#l": Blattform 2, lackiert
	for part: Dictionary in StreetLife.parts(bits[0]):
		var src: Mesh = part["mesh"]
		for i in src.get_surface_count():
			var m := src.surface_get_material(i)
			var nm := String(m.resource_name) if m != null else ""
			if bits.size() > 1 and nm.begins_with("Glass"):
				continue
			var am := ArrayMesh.new()
			am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, src.surface_get_arrays(i))
			Ladetakt.menge(Ladetakt.NETZ * 2)
			var role := 0
			if nm.begins_with("Sandstone"):
				role = 1
				m = FacadeRelief.trim_material()
			elif nm.begins_with("Wood") and m is StandardMaterial3D:
				role = 2
				var w := m.duplicate() as StandardMaterial3D
				w.vertex_color_use_as_albedo = true
				w.vertex_color_is_srgb = true
				w.normal_scale = 0.5
				w.roughness = 0.5
				m = w if bits.size() < 3 else FacadeRelief.trim_material()
				if bits.size() > 1:
					# Blätter mit vertieften Füllungen statt der fast ebenen des Modells
					am = FacadeRelief.door_leaf(int(bits[1]), false)
					var gm := FacadeRelief.door_leaf(int(bits[1]), true)
					gm.surface_set_material(0, FacadeRelief._material("gl"))
					res.append([gm, part["xf"], 0])
			am.surface_set_material(0, m)
			res.append([am, part["xf"], role])
	_door_lock.lock()
	_door_cache[model] = res
	_door_lock.unlock()
	return res


func _flush_deco() -> void:
	_flush_numbers()
	_flush_door_bits()
	FacadeSigns.flush(self)
	FacadeGates.flush(self)
	for key in _doors:
		var rd: Array = _doors[key]
		for dp: Array in _door_parts(key[0]):
			_add_instances({"mesh": dp[0], "xf": dp[1]}, rd[0], rd[dp[2]] if int(dp[2]) > 0 else [], 230.0 if int(dp[2]) == 1 else 140.0)
	_doors.clear()
	for key in _deco:
		for part in StreetLife.parts(key[0]):
			_add_instances(part, _deco[key], [], 330.0)
	for key in _relief:
		var rec: Array = _relief[key]
		for part in FacadeRelief.parts(key[0]):
			# Balkone und Dachgeräte werfen Schatten und bleiben so weit sichtbar wie die Balkonmodelle
			_add_instances(part, rec[0], rec[1] if String(key[0]).ends_with("_m") else [], 330.0 if String(key[0]).begins_with("fr_balk") or String(key[0]).begins_with("fr_dachgeraet") or String(key[0]).begins_with("fr_dachkuppel") else 200.0)
	_deco.clear()
	_relief.clear()


static func set_quality(tree: SceneTree, q: int) -> void:
	## Sichtweite der plastischen Bauteile nach Grafikstufe (0 niedrig, 1 mittel, 2 hoch, 3 ultra); darüber hinaus trägt der Shader.
	var d: float = [0.45, 0.7, 1.0, 1.4][clampi(q, 0, 3)]
	if is_equal_approx(d, detail):
		return
	detail = d
	for n in tree.get_nodes_in_group(DECO_GROUP):
		(n as GeometryInstance3D).visibility_range_end = float(n.get_meta("range")) * d


func _add_instances(part: Dictionary, xfs: Array, cols: Array, range_end: float) -> void:
	## Steht erst, wenn die Kamera herankommt (nahteile.gd): rund 12 000 solche Gruppen je Kachel
	var t := Nahteile.Teil.new()
	t.netz = part["mesh"]
	t.farben = not cols.is_empty()
	t.bis = RenderUtil.cell_range(range_end, RenderUtil.half_extent(xfs))
	t.rand = 40.0
	t.deko = true
	if range_end >= 300.0:
		t.schatten = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	Nahteile.an(self).legen(t, xfs, part["xf"], cols)


func _openings(b: Dictionary, p0: Vector2, p1: Vector2, ln: float) -> Array:
	## Öffnungen in der Wandkante p0->p1 durch Durchfahrten dieses Gebäudes: [[t0, t1, y_oben], ...] sortiert.
	var res: Array = []
	var lst: Array = _pass_by_b.get(str(b["id"]), [])
	if lst.is_empty():
		return res
	var e := (p1 - p0) / ln
	for ps in lst:
		var pts: Array = ps["pts"]
		var w: float = ps["w"]
		var h: float = ps["h"]
		var n_seg := pts.size() - 1
		for i in n_seg:
			var a := Vector2(pts[i][0], pts[i][1])
			var c := Vector2(pts[i + 1][0], pts[i + 1][1])
			# Enden verlängern: das Tunnelstück endet genau an der Fassade
			var sd := (c - a).normalized()
			if i == 0:
				a -= sd * 0.8
			if i == n_seg - 1:
				c += sd * 0.8
			var hit = Geometry2D.segment_intersects_segment(p0, p1, a, c)
			if hit == null:
				continue
			var q: Vector2 = hit
			var dvec := (c - a).normalized()
			var sin_t := absf(e.cross(dvec))
			var half := (w * 0.5) / maxf(sin_t, 0.35)
			var tc := (q - p0).dot(e) / ln
			var t0 := clampf(tc - half / ln, 0.0, 1.0)
			var t1 := clampf(tc + half / ln, 0.0, 1.0)
			var seg_t := clampf((q - a).length() / maxf((c - a).length(), 0.001), 0.0, 1.0)
			var yf := lerpf(float(pts[i][2]), float(pts[i + 1][2]), seg_t)
			res.append([t0, t1, yf + h])
	res.sort_custom(func(x, y): return x[0] < y[0])
	# Überlappungen zusammenfassen
	var merged: Array = []
	for o in res:
		if not merged.is_empty() and o[0] <= merged[-1][1]:
			merged[-1][1] = maxf(merged[-1][1], o[1])
			merged[-1][2] = maxf(merged[-1][2], o[2])
		else:
			merged.append(o)
	return merged


func _tunnel(tun: Surf, ps: Dictionary, wall: Color, trim_col: Color) -> void:
	## Seitenwände (nach innen) und Decke (nach unten) entlang einer Durchfahrt: heller Putz über einem dunkleren Sockelanstrich. Einfarbig
	## in der Gliederungsfarbe sah ein schräg angesehener Hauseingang wie ein heruntergelassener Rollladen aus.
	var pts: Array = ps["pts"]
	var n := pts.size()
	var plaster := 1.5 / 8.0
	var col := Color(0.80, 0.77, 0.70, plaster).lerp(Color(wall.r, wall.g, wall.b, plaster), 0.35)
	var skirt := trim_col.lerp(Color(0.36, 0.33, 0.29), 0.62)
	skirt.a = plaster
	var hw: float = float(ps["w"]) * 0.5
	var h: float = ps["h"]
	var dirs: Array[Vector2] = []
	var run := PackedFloat32Array([0.0])
	for i in n - 1:
		var d := Vector2(float(pts[i + 1][0]) - float(pts[i][0]), float(pts[i + 1][1]) - float(pts[i][1]))
		run.append(run[i] + d.length())
		dirs.append(d.normalized() if d.length() > 0.01 else (dirs[-1] if not dirs.is_empty() else Vector2.RIGHT))
	# Eckpunkte beider Seitenwände: an Knicken auf Gehrung, an den Enden bis in die Fassade verlängert. Bei schrägen Durchgängen
	# klaffte sonst neben dem Gewände auf einer Seite ein Spalt, auf der anderen ragte die Wand heraus
	var rim: Array[PackedVector2Array] = [PackedVector2Array(), PackedVector2Array()]
	for sd in 2:
		rim[sd].resize(n)
	for i in n:
		var at := Vector2(pts[i][0], pts[i][1])
		var d0: Vector2 = dirs[maxi(i - 1, 0)]
		var d1: Vector2 = dirs[mini(i, n - 2)]
		for sd in 2:
			var off := 1.0 if sd == 0 else -1.0
			var l0 := Vector2(-d0.y, d0.x) * off
			var l1 := Vector2(-d1.y, d1.x) * off
			var m := (l0 + l1).normalized() if (l0 + l1).length() > 0.1 else l0
			var q := at + m * hw / maxf(m.dot(l0), 0.5)
			var e: Vector2 = (ps.get("_ends", [Vector2.ZERO, Vector2.ZERO]) as Array)[0 if i == 0 else 1] if i == 0 or i == n - 1 else Vector2.ZERO
			if e != Vector2.ZERO:
				var out := -d1 if i == 0 else d0
				var on_wall: Vector2 = (ps["_at"] as Array)[0 if i == 0 else 1]
				var lim := hw * 2.5 + at.distance_to(on_wall)
				if absf(e.cross(out)) > 0.3:
					q += out * (clampf((on_wall - q).cross(e) / out.cross(e), -lim, lim) + 0.015)
			rim[sd][i] = q
	ps["_rim"] = rim
	var z0 := Vector2.ZERO
	var uvs := [z0, z0, z0, z0]
	var sk := minf(1.35, h * 0.45)
	# Tageslicht kommt nur von den Öffnungen: nach innen wird es dunkler. Ohne den Abfall sah die Seitenwand von schräg vorn wie eine
	# quer gestellte Wand gleich hinter der Öffnung aus
	var shade := func(t: float) -> float:
		return 0.24 + 0.76 * exp(-maxf(minf(t, run[n - 1] - t) - 0.3, 0.0) / (hw + 0.9))
	for i in n - 1:
		var len_i := run[i + 1] - run[i]
		if len_i < 0.05:
			continue
		var d := Vector3(dirs[i].x, 0.0, dirs[i].y)
		var left := Vector3(-d.z, 0.0, d.x)
		var y0: float = pts[i][2]
		var y1: float = pts[i + 1][2]
		var top := maxf(y0, y1) + h
		var nseg := maxi(1, int(ceil(len_i)))
		for k in nseg:
			var t0 := float(k) / float(nseg)
			var t1 := float(k + 1) / float(nseg)
			var g0 := lerpf(y0, y1, t0)
			var g1 := lerpf(y0, y1, t1)
			var f0: float = shade.call(run[i] + len_i * t0)
			var f1: float = shade.call(run[i] + len_i * t1)
			var quad: Array[Vector2] = []
			for sd in 2:
				var side: PackedVector2Array = rim[sd]
				quad.append(side[i].lerp(side[i + 1], t0))
				quad.append(side[i].lerp(side[i + 1], t1))
			# Seitenwände in Stücken; wo eine andere Durchfahrt abzweigt oder kreuzt, bleibt die Wand offen
			# (sonst ragte die Wand des Abzweigs als Vorsprung in die Hauptdurchfahrt, z. B. im Georgentor)
			for sd in 2:
				var w0: Vector2 = quad[sd * 2]
				var w1: Vector2 = quad[sd * 2 + 1]
				if _in_other_passage(ps, (w0 + w1) * 0.5):
					continue
				var nn := -left if sd == 0 else left
				tun.quad(Vector3(w0.x, g0 - 0.3, w0.y), Vector3(w1.x, g1 - 0.3, w1.y), Vector3(w1.x, g1 + sk, w1.y), Vector3(w0.x, g0 + sk, w0.y), nn, skirt, uvs, Vector2.ZERO, d)
				tun.fade(f0, f1, f1, f0)
				tun.quad(Vector3(w0.x, g0 + sk, w0.y), Vector3(w1.x, g1 + sk, w1.y), Vector3(w1.x, top, w1.y), Vector3(w0.x, top, w0.y), nn, col, uvs, Vector2.ZERO, d)
				tun.fade(f0, f1, f1, f0)
			tun.quad(Vector3(quad[0].x, top, quad[0].y), Vector3(quad[1].x, top, quad[1].y), Vector3(quad[3].x, top, quad[3].y), Vector3(quad[2].x, top, quad[2].y),
				Vector3.DOWN, col.darkened(0.08), uvs, Vector2.ZERO, d)
			tun.fade(f0, f1, f1, f0)


func _passage_heights(blds: Array) -> void:
	## Lichte Höhe der Durchfahrten an das Haus anpassen: Der Sturz bleibt unter dem Gurtgesims bzw. den Fenstern des ersten
	## Obergeschosses. Die Kartendaten nennen meist nur einen Vorgabewert, 4,2 m schnitten in niedrige Erdgeschosse ein.
	var plans := {}
	for b: Dictionary in blds:
		if _pass_by_b.has(String(b["id"])):
			plans[String(b["id"])] = b["_p"]
	for ps: Dictionary in passages:
		var ground := -INF
		for q: Array in ps["pts"]:
			ground = maxf(ground, q[2])
		var top := INF
		for id in ps.get("bs", [ps["b"]]):
			var p: Dictionary = plans.get(String(id), {})
			if p.is_empty() or p["mono"] or int(p["era"]) >= 16 or int(p["rows"]) < 2 or not (int(p["style"]) in [0, 1, 2, 3, 6]):
				continue
			var floor1 := float(p["gref"]) + float(p["y0"]) + float(p["fh"])
			if int(p["era"]) in [1, 2, 3, 4, 5, 6, 7, 10, 13]:
				# Altbau: 3,4 m reichen, darüber ist Platz für Balkonkonsolen
				top = minf(top, minf(floor1 - 0.36, maxf(ground + 3.4, floor1 - 0.85)))
			else:
				top = minf(top, floor1 + minf(float(p["wy"]) - 0.35, 0.5))
		ps["h"] = clampf(top - ground, minf(ps["h"], 2.5 if float(ps["w"]) < 3.0 else 2.9), ps["h"])


func _passage_ends(blds: Array) -> void:
	## Merkt je Durchfahrt die Laufrichtung der Hauswand an beiden Enden (ps["_ends"], Null = Ende liegt an keiner Wand) und die
	## Stelle, an der der Weg die Wand quert (ps["_at"]). Die Wege enden bis zu 0,8 m vor oder hinter der Wand.
	var parts := {}
	for b: Dictionary in blds:
		if _pass_by_b.has(String(b["id"])):
			parts[String(b["id"])] = b
	for ps: Dictionary in passages:
		var pts: Array = ps["pts"]
		var res: Array = []
		var cross_at: Array = []
		for q: Array in [[pts[0], pts[1]], [pts[-1], pts[-2]]]:
			var at := Vector2(q[0][0], q[0][1])
			var d := (Vector2(q[1][0], q[1][1]) - at).normalized()
			var best := 0.3
			var dir := Vector2.ZERO
			var near := at
			var back := at + d * minf(1.5, at.distance_to(Vector2(q[1][0], q[1][1])) * 0.6)
			var far := INF
			var far_dir := Vector2.ZERO
			var far_at := at
			for id in ps.get("bs", [ps["b"]]):
				for ring: Array in (parts.get(String(id), {}) as Dictionary).get("rings", []):
					for i in ring.size():
						var u := Vector2(ring[i][0], ring[i][1])
						var v := Vector2(ring[(i + 1) % ring.size()][0], ring[(i + 1) % ring.size()][1])
						if u.distance_to(v) < 0.4:
							continue
						var e := (v - u).normalized()
						if Geometry2D.get_closest_point_to_segment(at, u, v).distance_to(at) > 0.25:
							var hit: Variant = Geometry2D.segment_intersects_segment(u, v, at - d * 0.8, back) if absf(e.cross(d)) > 0.3 else null
							if hit != null and at.distance_to(hit) < far:
								far = at.distance_to(hit)
								far_dir = e
								far_at = hit
							continue
						# an Hausecken liegen zwei Wände gleich nah: es zählt die, durch die der Weg wirklich führt
						if absf(e.cross(d)) > best:
							best = absf(e.cross(d))
							dir = e
							near = at + d * ((u - at).cross(e) / d.cross(e))
			if dir == Vector2.ZERO:
				dir = far_dir
				near = far_at
			res.append(dir)
			cross_at.append(near)
		ps["_ends"] = res
		ps["_at"] = cross_at


func _in_other_passage(me: Dictionary, p: Vector2) -> bool:
	## Liegt der Punkt im Lichtraum einer anderen Durchfahrt?
	for ps in passages:
		if ps == me:
			continue
		var pp: Array = ps["pts"]
		var hw2 := float(ps["w"]) * 0.5 - 0.15
		for i in pp.size() - 1:
			var a2 := Vector2(pp[i][0], pp[i][1])
			var b2 := Vector2(pp[i + 1][0], pp[i + 1][1])
			if Geometry2D.get_closest_point_to_segment(p, a2, b2).distance_to(p) < hw2:
				return true
	return false


func _dormers(walls: Surf, rv: PackedVector3Array, rn: PackedVector3Array, rc: PackedColorArray, ri: PackedInt32Array, rinfo: Dictionary, ref: float, eave: float, roof_col: Color, p: Dictionary, tris: Array) -> void:
	## Gauben in gleichen Abständen auf beiden Seiten eines einfachen Sattel- oder Walmdachs. Auf flachen Dächern gibt es keine.
	var c: Array = rinfo["c"]
	var u := Vector2(rinfo["u"][0], rinfo["u"][1])
	var L: float = rinfo["L"]
	var S: float = rinfo["S"]
	var rh: float = rinfo["rh"]
	var vdir := Vector2(-u.y, u.x)
	var seed01: float = p["seed"]
	var spacing := 5.2 + 1.6 * fposmod(seed01 * 13.0, 1.0)
	var count := int((L - 4.0) / spacing)
	if count < 1:
		return
	var start := -spacing * (count - 1) * 0.5
	var post := int(p["era"]) >= 9 and int(p["era"]) <= 11
	var kind := 2 if post else int(_h11(seed01 * 29.7) * 2.999)      # wie in _roof_dormers
	var hh := 1.18 if post else 1.42
	var frac := maxf(0.62, (hh + 0.65) / rh)                         # Front so tief, dass der Gaubenfirst unter dem Dachfirst bleibt
	if frac > 0.86:
		return
	for side: float in [1.0, -1.0]:
		var out := vdir * side
		for k in count:
			var a_pos: float = start + spacing * k
			# bei Walmdach keine Gauben im Firstbereich der Stirnseiten
			if String(rinfo["shape"]) == "hipped" and absf(a_pos) > L * 0.5 - S * 0.5 - 0.8:
				continue
			var base := Vector2(c[0], c[1]) + u * a_pos + out * (S * 0.5 * frac)
			# rinfo beschreibt das umschreibende Rechteck. Bei schiefen Grundrissen lag die Gaube neben dem Haus in der Luft oder im Dach
			var y := FacadeBays.roof_at(tris, base)
			var slope := (FacadeBays.roof_at(tris, base - out * 0.6) - y) / 0.6
			if absf(y - ref - eave - rh * (1.0 - frac)) > 1.2 or slope < 0.5 or slope > 3.0 or FacadeBays.roof_at(tris, base - out * (hh / slope)) < y + hh * 0.9:
				continue
			if not _zwerch.is_empty() and _near_zwerch(base):
				continue
			_dormer(walls, rv, rn, rc, ri, Vector3(base.x, y - 0.12, base.y), Vector3(out.x, 0.0, out.y), 1.42, hh, kind, slope, roof_col, p, 1)


func _roof_dormers(walls: Surf, rv: PackedVector3Array, rn: PackedVector3Array, rc: PackedColorArray, ri: PackedInt32Array, rf: Array, ref: float,
		y_top: float, runs: Array, roof_col: Color, p: Dictionary) -> void:
	## Gauben in den Fensterachsen der Fassade darunter, auf das vermessene Dach gesetzt. Einige Parzellen bekommen dazu
	## ein Zwerchhaus über den mittleren Achsen. Geeignet ist nur eine Dachfläche, die von der Straße weg ansteigt.
	var tris := FacadeBays.roof_tris(rf, ref)
	var hit := func(q: Vector2) -> Array:
		## [Höhe, Normale] des Dachs an dieser Stelle
		for t: Array in tris:
			if Geometry2D.point_is_inside_triangle(q, t[0], t[1], t[2]):
				var a: Vector3 = t[3]
				var n: Vector3 = t[4]
				return [a.y - (n.x * (q.x - a.x) + n.z * (q.y - a.z)) / n.y, n]
		return []
	# Belegte Gauben sitzen auch über schmalen Risaliten und Fronten mit nur einer Achse
	var known: bool = (p["vor"] as Dictionary).has("gauben")
	var rim := 0.85 if known else 1.0
	for run: Dictionary in runs:
		var rp: Dictionary = run.get("pl", p)
		var cnt := int(run["n"])
		if (cnt < 2 or float(run["len"]) < 6.0) and not (known and cnt > 0 and float(run["len"]) >= 3.0):
			continue
		var sd: float = rp["seed"]
		var h1 := _h11(sd * 47.3)
		var pitch: float = run["pitch"]
		var steep: bool = p.has("mansard")
		var dip := minf(0.5, float(p["mansard"][1]) * 0.5) if steep else 0.5        # Prüfstelle auf der Dachschräge, von der Traufe nach innen
		var step := 1 if h1 > 0.62 and pitch > 2.5 or steep and pitch > 2.0 else 2
		if (p["vor"] as Dictionary).has("gauben"):
			step = int(p["vor"]["gauben"])
			if step < 1:
				return
		var kind := int(_h11(sd * 29.7) * 2.999)                      # 0 Satteldach, 1 Segmentbogen, 2 Schleppdach
		# Zwerchhaus: zwei oder drei Achsen breit in der Mitte
		var zw := 0
		if run.has("pl") and cnt >= 5 and _h11(sd * 13.9) < 0.38:
			zw = 3 if cnt % 2 == 1 else 2
		var z0 := (cnt - zw) / 2
		for s: Dictionary in run["segs"]:
			if s["hid"] or float(s["wmin"]) > y_top - 3.0:
				continue
			var nrm: Vector3 = s["nrm"]
			var out := Vector2(nrm.x, nrm.z)
			var c := 0
			while c < cnt:
				var wide := 1
				if zw > 0 and c == z0:
					wide = zw
				elif (c + (1 if cnt % 2 == 0 and step == 2 else 0)) % step != 0 or zw > 0 and c > z0 - 1 and c < z0 + zw:
					c += 1
					continue
				var along := (float(c) + 0.5 * float(wide)) * pitch - float(s["acc"])
				c += wide
				if along < rim or along > float(s["ln"]) - rim:
					continue
				var at := (s["a"] as Vector2) + (s["e"] as Vector2) * along
				if not _zwerch.is_empty() and _near_zwerch(at):
					continue
				var h0: Array = hit.call(at - out * dip)
				var h2: Array = hit.call(at - out * 2.0)
				if h0.is_empty() or h2.is_empty():
					continue
				var n0: Vector3 = h0[1]
				var hor := Vector2(n0.x, n0.z)
				var slope := hor.length() / maxf(n0.y, 0.02)
				if slope < 0.55 or hor.normalized().dot(out) < 0.8 or float(h2[0]) < y_top + 1.1 or absf(float(h0[0]) - y_top - slope * dip) > 1.2:
					continue
				if wide > 1:
					_dormer(walls, rv, rn, rc, ri, Vector3(at.x, y_top - 0.02, at.y) + nrm * 0.03, nrm, float(wide) * pitch - 0.3, 2.55, 0, slope, roof_col, rp, wide)
				else:
					var flat := slope < 0.78                               # flaches Dach: niedrige Gaube, weiter hinter der Traufe
					var post := int(rp["era"]) >= 9 and int(rp["era"]) <= 11      # Nachkriegsbauten: kleine Schleppgauben mitten in der Dachfläche
					var f := 1.9 if post else (1.5 if flat else clampf(0.55 / slope, 0.25, 1.1))      # Abstand der Gaubenfront von der Traufe
					if steep:
						f = 0.60 / slope                                   # Gaube der Mansarde: Fußpunkt 0,6 m über der Traufe
					var fy := float(h0[0]) + (f - dip) * slope
					_dormer(walls, rv, rn, rc, ri, Vector3(at.x, fy - 0.12, at.y) - nrm * f, nrm, 1.42, clampf(float(p["mansard"][0]) - 0.75, 1.3, 1.9) if steep else (1.18 if post else (1.42 if flat else 1.72)), 2 if post else kind,
						slope, roof_col, rp, 1)


func _dormer(walls: Surf, rv: PackedVector3Array, rn: PackedVector3Array, rc: PackedColorArray, ri: PackedInt32Array, o: Vector3, nrm: Vector3,
		w: float, h: float, kind: int, slope: float, roof_col: Color, p: Dictionary, axes: int) -> void:
	## Eine Gaube: o = Mitte der Front unten, nrm = nach außen. Seiten und Dach laufen so weit zurück, bis sie im Dach verschwinden.
	var e := Vector3(-nrm.z, 0.0, nrm.x)                 # entlang der Wand
	var dg := FacadeRelief.grid(7, int(p["era"]), p["seed"], h)
	var front: Color = p["wall"] if axes > 1 else (p["trim"] as Color).lightened(0.15)
	front.a = 1.0
	var bits := (int(p["flags"]) & ~(BuildingFix.F_ASHLAR | BuildingFix.F_RUST | BuildingFix.F_SGRAF)) + BuildingFix.L_SMOOTH * BuildingFix.LAYER + BuildingFix.ROWS
	var ap := w / float(axes)
	walls.cur0 = Vector4(16.0 * float(int(_h11(o.x * 3.7 + o.z) * 63.0)), 7.0 + 8.0 * float(p["era"]), p["seed"], w)
	walls.cur1 = Vector4(-50.0 - (o.y - float(p["gref"])), 0.0, NO_WMIN, -1.0)
	walls.opp = 1.0
	var win2 := Vector4(h, 0.0, float(bits), _pack(p["trim"]))
	walls.cur3 = Vector4(0.92 if axes == 1 else 1.12, h - 0.62, 0.36, float(dg["shape"]))
	var up := Vector3(0.0, h, 0.0)
	var l := o - e * (w * 0.5)
	var r := o + e * (w * 0.5)
	var back := -nrm * ((h + 0.12) / slope + 0.15)
	walls.cur2 = win2
	walls.quad(l, r, r + up, l + up, nrm, front, [Vector2(0, 0), Vector2(w, 0), Vector2(w, h), Vector2(0, h)], Vector2(ap, h + 60.0), e)
	# Wangen: in der Dachdeckung verkleidet. Unter dem ansteigenden Schleppdach reichen sie bis zu dessen Anschluss, sonst bliebe ein Spalt
	var run2 := h / maxf(slope - 0.25, 0.3) + 0.2
	if kind == 2:
		back = -nrm * run2 + Vector3(0.0, run2 * 0.25, 0.0)
	for sg: float in [-1.0, 1.0]:
		var q := l if sg < 0.0 else r
		_roof_tri(rv, rn, rc, ri, q, q + up, q + up + back, roof_col, e * sg)
	# Dach
	var ov := 0.12
	var fo := nrm * 0.16
	var le := l + up - e * ov
	var re := r + up + e * ov
	if kind == 2:
		var lift := Vector3(0.0, 0.10, 0.0)
		var bk := -nrm * run2
		var rise := Vector3(0.0, bk.length() * 0.25, 0.0)
		_roof_quad(rv, rn, rc, ri, le + fo + lift, re + fo + lift, re + bk + rise + lift, le + bk + rise + lift, roof_col)
		_roof_quad(rv, rn, rc, ri, le + fo, re + fo, re + fo + lift, le + fo + lift, roof_col.darkened(0.25), nrm)
		# Untersicht und Seitenkanten: Von der Straße sieht man unter den Überstand
		_roof_quad(rv, rn, rc, ri, le + fo, re + fo, re + bk + rise, le + bk + rise, roof_col.darkened(0.45), Vector3.DOWN)
		_roof_quad(rv, rn, rc, ri, le + fo, le + fo + lift, le + bk + rise + lift, le + bk + rise, roof_col.darkened(0.25), -e)
		_roof_quad(rv, rn, rc, ri, re + fo, re + fo + lift, re + bk + rise + lift, re + bk + rise, roof_col.darkened(0.25), e)
		return
	var prof: Array = []                                   # Querschnitt des Dachs: [seitlich, Höhe]
	if kind == 1:
		for i in 7:
			var t := float(i) / 6.0
			prof.append(Vector2(lerpf(-w * 0.5 - ov, w * 0.5 + ov, t), 0.02 + 0.30 * sin(t * PI)))
	else:
		var pk := minf((w * 0.5 + ov) * (0.62 if axes > 1 else 0.72), 1.35)      # First bleibt unter der Oberkante der Dachschräge
		prof = [Vector2(-w * 0.5 - ov, -0.05), Vector2(0.0, pk), Vector2(w * 0.5 + ov, -0.05)]
	walls.cur2 = Vector4(win2.x, win2.y, float(bits | BuildingFix.F_NOWIN), win2.w)
	var top := o + up
	for i in prof.size() - 1:
		var a: Vector2 = prof[i]
		var c: Vector2 = prof[i + 1]
		var pa := top + e * a.x + Vector3(0, a.y, 0)
		var pc := top + e * c.x + Vector3(0, c.y, 0)
		var ba := -nrm * ((h + a.y) / slope + 0.3)
		var bc := -nrm * ((h + c.y) / slope + 0.3)
		_roof_quad(rv, rn, rc, ri, pa + fo, pc + fo, pc + bc, pa + ba, roof_col)
		# Giebelfeld bzw. Bogenfeld und Stirnbrett
		var xa := clampf(a.x, -w * 0.5, w * 0.5)
		var xc := clampf(c.x, -w * 0.5, w * 0.5)
		var fa := top + e * xa
		var fc := top + e * xc
		# Höhe des Felds aus der Dachlinie an seiner Kante: Mit der Höhe der Traufspitze bliebe neben dem Feld ein Keil offen
		var ya := top.y + remap(xa, a.x, c.x, a.y, c.y)
		var yc := top.y + remap(xc, a.x, c.x, a.y, c.y)
		walls.quad(fa, fc, Vector3(fc.x, yc, fc.z), Vector3(fa.x, ya, fa.z), nrm, front, [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)], Vector2(3.0, 60.0), e)
		var low := Vector3(0, -0.09, 0)
		_roof_quad(rv, rn, rc, ri, pa + fo + low, pc + fo + low, pc + fo, pa + fo, roof_col.darkened(0.25), nrm)
		# Untersicht des Überstands, sonst schwebt von der Straße aus nur sein Stirnbrett neben der Gaube. An den Seiten schließt je ein Zwickel
		_roof_quad(rv, rn, rc, ri, pa + fo + low, pc + fo + low, pc + bc, pa + ba, roof_col.darkened(0.45), Vector3.DOWN)
		if i == 0:
			_roof_tri(rv, rn, rc, ri, pa + fo, pa + fo + low, pa + ba, roof_col.darkened(0.25), -e)
		if i == prof.size() - 2:
			_roof_tri(rv, rn, rc, ri, pc + fo, pc + fo + low, pc + bc, roof_col.darkened(0.25), e)


func _roof_quad(rv: PackedVector3Array, rn: PackedVector3Array, rc: PackedColorArray, ri: PackedInt32Array, a: Vector3, b: Vector3, c: Vector3, d: Vector3, col: Color, out := Vector3.UP) -> void:
	_roof_tri(rv, rn, rc, ri, a, b, c, col, out)
	_roof_tri(rv, rn, rc, ri, a, c, d, col, out)


func _roof_tri(rv: PackedVector3Array, rn: PackedVector3Array, rc: PackedColorArray, ri: PackedInt32Array, a: Vector3, b: Vector3, c: Vector3, col: Color, out := Vector3.UP) -> void:
	# Orientierung: Normale zur Seite out (Dachflächen nach oben)
	var fn := _front_normal(a, b, c)
	var k := rv.size()
	if fn.dot(out) < -0.0005:
		var tmp := b
		b = c
		c = tmp
		fn = _front_normal(a, b, c)
	var nn := fn.normalized()
	rv.append(a)
	rv.append(b)
	rv.append(c)
	for q in 3:
		rn.append(nn)
		rc.append(col)
	ri.append_array([k, k + 1, k + 2])


# --- Beschriftungen -------------------------------------------------------------------------------
# Der Kachel-Thread sammelt nur Eigenschaften, gebaut wird im Haupt-Thread und erst in Kameranähe (nahtexte.gd)
var _label_specs: Array = []


static func _schrift(spec: Dictionary) -> Label3D:
	var lb := Label3D.new()
	var fit := float(spec.get("_fit", 0.0))
	for k in spec:
		if k == "font" and spec[k] is int:
			lb.font = FacadeSigns.font(spec[k])
		elif k != "_fit":
			lb.set(k, spec[k])
	if fit > 0.0:
		FacadeSigns.finish(lb, fit)
		spec["pixel_size"] = lb.pixel_size       # beim nächsten Mal steht die Größe schon fest
		spec["_fit"] = 0.0
	return lb
