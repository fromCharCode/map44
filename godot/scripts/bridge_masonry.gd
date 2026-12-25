class_name BridgeMasonry
extends RefCounted
## Historische Sandsteinbrücken: baut aus den Bogendaten der Pipeline (tools/bridge_arches.py) beim Laden das
## sichtbare Mauerwerk neu auf. Die Pipeline liefert nur ebene Vierecke mit senkrechten Normalen: Die Gewölbe
## waren deshalb von unten gleichmäßig hell, Gesims und Pfeiler glatte Kästen. Hier entstehen daraus gewölbte
## Laibungen mit Verdeckung nach innen, Stirnringe aus Keilsteinen mit Schlussstein, Konsolgesims, runde Pfeiler-
## vorlagen mit gestuftem Fuß, Eisbrecher und Brüstungen mit Sockel und Abdeckplatte. Kollision bleibt auf den Originaldaten.

const BridgeCache := preload("res://scripts/bridge_cache.gd")
const K_WALL := 0
const K_RING := 1
const K_BARREL := 2
const K_BARREL_CONC := 3
const K_SLAB := 4
const K_SHAFT := 5
const K_FLOOR := 6

# Elbspiegel im Spiel (Ebene aus elbe.json, tools/fix_water.py)
const ELBE := [2.8535e-4, 1.0877e-4, -8.4254]

# Bauformen der drei historischen Elbbrücken (nach Fotos und data/research/bruecken.json): [Mitte x, z, Umkreis]
const ST_ANY := 0
const ST_AUGUSTUS := 1
const ST_ALBERT := 2
const ST_MARIEN := 3
const PLACES := [[667.0, -538.0, 230.0], [1717.0, -721.0, 200.0], [114.0, -1137.0, 262.0]]
# Konsolsteine je Bauform: Achsabstand, Breite, Profil von unten nach oben (Ausladung, Höhe unter der Hängeplatte)
const CORBELS := [
	[0.80, 0.26, [[0.10, -0.36], [0.29, -0.12], [0.29, 0.0]]],
	[1.45, 0.72, [[0.14, -0.78], [0.29, -0.72], [0.40, -0.58], [0.43, -0.42], [0.43, -0.34], [0.50, -0.33], [0.50, 0.0]]],
	[1.15, 0.52, [[0.34, -0.44], [0.46, -0.36], [0.50, -0.08], [0.54, -0.06], [0.54, 0.0]]],
	[0.92, 0.36, [[0.08, -0.68], [0.14, -0.655], [0.165, -0.60], [0.145, -0.55], [0.23, -0.50], [0.32, -0.42], [0.385, -0.32], [0.42, -0.21], [0.42, -0.145], [0.455, -0.14], [0.455, 0.0]]],
]
# Achse der Augustusbrücke (Mitte x/z, Richtung)
const AUG_AXIS := [668.6, -542.1, 0.4146, -0.9100]
# Lage der neun Bogenscheitel und Abstand der Kandelaber davon. Über dem Scheitel steht ein Mast (BridgeMasts), links und
# rechts davon bei 0,3 der Feldlänge je ein Kandelaber (Foto vom 24. Februar 2025). 0 = kein Mast, ein Kandelaber
const AUG_CROWNS := [[-154.0, 0.0], [-128.5, 8.8], [-91.5, 12.9], [-47.5, 13.9], [-1.0, 13.9], [42.5, 12.9], [83.5, 11.7], [120.0, 10.3], [150.5, 7.2]]
# Pfeiler der Augustusbrücke nach Luftbild und Fotos (2015, 2018, 2025, Wikimedia Commons): Lage auf der Achse, Vorsprung des
# Schafts vor die Wand, halbe Schaftbreite, halbe Kanzelbreite an der Wand, Vorkopf oberstrom (0 keiner, 1 schmal, 2 mit Wappen).
# Die Kartendaten setzen überall einen Halbkreis von 2,85 m an, in Wirklichkeit ragen die Kanzeln bis zu 7,4 m hinaus.
const AUG_WALK := 0.14                     # Gehweg über der Deckhöhe, die die Kartendaten den Kanzeln geben
const AUG_PIERS := [[-114.15, 4.85, 3.35, 3.75, 0], [-71.15, 4.85, 3.35, 4.0, 1], [-24.65, 7.35, 3.35, 5.4, 2], [21.85, 4.85, 3.35, 4.0, 1],
	[64.85, 4.45, 3.35, 3.75, 1], [103.85, 3.6, 3.3, 3.5, 1], [138.35, 3.1, 3.0, 3.2, 0]]
# Albertbrücke: Achse (Mitte x/z, Richtung) und Pfeiler mit Postament, ohne die drei großen Kanzeln. Beim Umbau 2014 bis
# 2016 wuchs die Brücke um 3,6 auf 22,2 m, die Bögen von 1877 blieben: Seither kragt die Gehwegplatte weit aus. Die
# Kartendaten setzen die Stirnwand an die Plattenkante, ALB_IN rückt sie zurück.
const ALB_AXIS := [1715.87, -720.25, 0.55194, 0.83389]
const ALB_PIERS := [-144.0, -128.7, -112.3, -94.5, -36.7, 36.8, 94.3, 112.5, 129.0, 144.3]
const ALB_IN := 2.35
const ALB_SOFFIT := -0.47                # Untersicht der Kragplatte unter der Deckkante
const ALB_BAY := [Vector2(-1.28, -0.55), Vector2(-1.28, 0.16), Vector2(-0.74, 0.66), Vector2(0.74, 0.66), Vector2(1.28, 0.16), Vector2(1.28, -0.55)]
# Große Kanzeln und ihre Pfeiler: halbe Sechsecke (Luftbild, Foto vom 3. Juli 2018). Die Pfeiler sind im Aufgehenden 6,9 m
# breit, dazwischen bleiben 31 m lichte Weite. Die Kartendaten kennen nur 4,5 m.
const ALB_KANZELN := [-73.2, 0.0, 73.3]
const ALB_KANZEL := [Vector2(-4.3, -0.55), Vector2(-4.3, 0.02), Vector2(-1.25, 2.70), Vector2(1.25, 2.70), Vector2(4.3, 0.02), Vector2(4.3, -0.55)]
const ALB_SCHAFT := [Vector2(-3.45, -0.3), Vector2(-3.45, 1.1), Vector2(-1.05, 3.6), Vector2(1.05, 3.6), Vector2(3.45, 1.1), Vector2(3.45, -0.3)]
# Strahler an den Pfeilerflanken (Fotos vom 4. Dezember 2025): Lage auf der Achse, halbe Pfeilerbreite, Höhe, oranges Licht
# (1 Flanke zu kleineren Lagen hin, 2 die andere, 3 beide). Aufsteigend, der Shader sucht damit die Öffnung.
const AUG_SPOTS := [Vector4(-114.15, 3.35, 1.45, 0), Vector4(-71.15, 3.35, 2.45, 1), Vector4(-24.65, 3.35, 2.55, 0), Vector4(21.85, 3.35, 2.5, 0),
	Vector4(64.85, 3.35, 1.8, 0), Vector4(103.85, 3.3, 0.7, 0), Vector4(138.35, 3.0, -0.75, 0)]
const ALB_SPOTS := [Vector4(-144.0, 1.4, 0.85, 0), Vector4(-128.7, 1.4, 1.4, 0), Vector4(-112.3, 1.4, 2.0, 0), Vector4(-94.5, 1.4, 2.4, 0), Vector4(-73.2, 3.45, 3.0, 0),
	Vector4(-36.7, 1.4, 3.0, 0), Vector4(0.0, 3.45, 3.1, 2), Vector4(36.8, 1.4, 3.0, 1), Vector4(73.3, 3.45, 3.0, 0), Vector4(94.3, 1.4, 2.4, 0),
	Vector4(112.5, 1.4, 1.95, 0), Vector4(129.0, 1.4, 1.4, 0), Vector4(144.3, 1.4, 0.85, 0)]
const AUG_SPOT_L := 10.7                                 # Abstand der Strahler von der Brückenachse
const ALB_SPOT_L := 9.5
const ALB_DIP := 0.60                    # Brüstungshöhe in der Einschwingung über der Plattenkante
const RAIL_DECK := "DESNATPU100048MW"    # LoD2-Deck der Eisenbahn-Marienbrücke
const RAIL_SET := 1.35                   # Rücksprung der Betonstirn hinter die Plattenkante
# Hängeplatte je Bauform: Ausladung, Unterkante unter der Oberkante des Decks
const LEDGE := [[0.37, -0.44], [0.54, -0.44], [0.26, ALB_SOFFIT], [0.52, -0.46]]


static func style_at(p: Vector3) -> int:
	for i in PLACES.size():
		if Vector2(p.x - PLACES[i][0], p.z - PLACES[i][1]).length() < PLACES[i][2]:
			return i + 1
	return ST_ANY


static func alb_st(p: Vector3) -> Vector2:
	## Lage an der Albertbrücke: Strecke ab Brückenmitte, Querabstand
	var x: float = p.x - ALB_AXIS[0]
	var z: float = p.z - ALB_AXIS[1]
	return Vector2(x * ALB_AXIS[2] + z * ALB_AXIS[3], z * ALB_AXIS[2] - x * ALB_AXIS[3])


static func elbe_y(x: float, z: float) -> float:
	return ELBE[0] * x + ELBE[1] * z + ELBE[2]


static func material(world_mode := false, wall_uv := false) -> Material:
	## patinierter Elbsandstein. world_mode: für Netze ohne Bauteilkoordinaten (LoD2-Decks, Tunnelportale)
	## wall_uv: dazu UV = Abstand zur Abdeckung darüber und Kennzeichen der Abdeckung (Mauern der Karte, walls.gd)
	var key := "bridge_stone_wall" if wall_uv else ("bridge_stone_w" if world_mode else "bridge_stone")
	var m := TexLib.get_shared(key)
	if m != null:
		return m
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/bridge_stone.gdshader")
	sm.set_shader_parameter("face_albedo", TexLib.texture("stone_face", "albedo"))
	sm.set_shader_parameter("face_normal", TexLib.texture("stone_face", "normal"))
	sm.set_shader_parameter("face_rough", TexLib.texture("stone_face", "rough"))
	sm.set_shader_parameter("tile_m", TexLib.tile_size("stone_face"))
	sm.set_shader_parameter("world_mode", world_mode)
	sm.set_shader_parameter("wall_uv", wall_uv)
	sm.set_shader_parameter("aug_spots", PackedVector4Array(AUG_SPOTS))
	sm.set_shader_parameter("alb_spots", PackedVector4Array(ALB_SPOTS))
	sm.set_shader_parameter("spot_l", Vector2(AUG_SPOT_L, ALB_SPOT_L))
	return TexLib.shared_material(key, sm)


static func build(parent: Node3D, data: Dictionary, tile := "") -> void:
	## tile: Kachelname für den Zwischenspeicher, leer = immer rechnen
	var got := BridgeCache.masonry(tile, data)
	if got.is_empty():
		return
	BridgePen.flush(got[0], parent, material(), 2200.0)
	BridgePen.flush(got[1], parent, material(), 320.0)
	river_signs(parent, data)
	floodlights(parent, data)


static func floodlights(parent: Node3D, data: Dictionary) -> void:
	## Gehäuse und Linsen der Strahler, das Licht auf dem Stein rechnet bridge_stone.gdshader aus denselben Lagen
	var xfs: Array = []
	for b: Array in [[ST_AUGUSTUS, AUG_AXIS, AUG_SPOTS, AUG_SPOT_L], [ST_ALBERT, ALB_AXIS, ALB_SPOTS, ALB_SPOT_L]]:
		var here := false
		for k: Array in data.get("kanzeln", []):
			here = here or style_at(Vector3(k[0], 0, k[1])) == b[0]
		if not here:
			continue
		var ax := Vector3(b[1][2], 0, b[1][3])
		var o := Vector3(-ax.z, 0, ax.x)
		for v: Vector4 in b[2]:
			for sg: float in [-1.0, 1.0]:
				var beam := (ax * sg - Vector3(0, 0.12, 0)).normalized()
				for side: float in [-1.0, 1.0]:
					var p := Vector3(b[1][0], v.z, b[1][1]) + ax * (v.x + sg * (v.y + 0.42)) + o * side * float(b[3])
					xfs.append(Transform3D(Basis(beam.cross(o).normalized(), beam, o), p))
	if xfs.is_empty():
		return
	var body := BridgePen.new()
	body.set_part(BridgeParts.S_CAST, 1.0, 0.1)
	body.top_y = 1.0
	_lathe(body, Vector3.ZERO, PackedVector2Array([Vector2(0.075, -0.43), Vector2(0.075, -0.40), Vector2(0.022, -0.395), Vector2(0.022, -0.17), Vector2(0.065, -0.155), Vector2(0.105, -0.10), Vector2(0.118, 0.0),
		Vector2(0.118, 0.13), Vector2(0.102, 0.135)]), 14)
	var lens := BridgePen.new()
	_lathe(lens, Vector3.ZERO, PackedVector2Array([Vector2(0.102, 0.12), Vector2(0.06, 0.128), Vector2(0.0, 0.13)]), 14)
	for part: Array in [[body, BridgeParts.steel(Color(0.12, 0.125, 0.13)), 300.0], [lens, load("res://assets/materials/bridge_lamp_clear.tres"), 1400.0]]:
		var mm := MultiMesh.new()
		RenderUtil.fill_multimesh(mm, xfs)
		mm.mesh = (part[0] as BridgePen).mesh()
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.material_override = part[1]
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.visibility_range_end = float(part[2]) + 170.0         # gemessen wird zur Mitte der Brücke
		parent.add_child(mi)


static func collect(data: Dictionary) -> Array:
	## Flächen und Bauteile des Mauerwerks, ohne Knoten anzulegen: [Mauerwerk, Kleinteile]
	var t: Array = data.get("tris", [])
	if t.size() < 9:
		return []
	var q := BridgePen.quads_of(t, data.get("n", []))
	var pens := {}
	var far := {}                      # Konsolen: nur in der Nähe nötig
	var used := PackedByteArray()
	used.resize(q.size())
	var bases := _pier_bases(q)
	var tops := _cornices(q, used, pens, far)
	_inset(q, used)
	_arches(q, used, bases, pens)
	_shells(q, used, pens, far)
	_noses(q, used, tops, pens, far)
	_walls(q, used, bases, tops, pens)
	# Böden der Pfeilerkanzeln (Albertbrücke: alb_balcony)
	for r in BridgePen.quads_of(data.get("kz_tris", []), data.get("kz_n", [])):
		if style_at(r[0]) in [ST_ALBERT, ST_AUGUSTUS]:
			continue
		var pn := BridgePen.at(pens, r[0])
		pn.set_part(K_FLOOR, 1.0)
		pn.top_y = (r[0] as Vector3).y + 1.0
		pn.base_y = (r[0] as Vector3).y - 9.0
		_generic(pn, r)
	var fl := aug_floor(data)
	for k in range(0, fl.size(), 3):
		var pn := BridgePen.at(pens, fl[k])
		pn.set_part(K_FLOOR, 1.0)
		pn.top_y = fl[k].y + 1.0
		pn.base_y = fl[k].y - 9.0
		_generic(pn, [fl[k], fl[k + 1], fl[k + 2], null, Vector3.UP])
	return [pens, far]


static func _inset(q: Array, used: PackedByteArray) -> void:
	## Albertbrücke: Wände, Bögen und Pfeiler hinter die Kante der Kragplatte rücken
	for i in q.size():
		var r: Array = q[i]
		if used[i] == 1 or style_at(r[0]) != ST_ALBERT:
			continue
		for k in 4:
			if r[k] != null:
				var d := alb_st(r[k]).y
				if absf(d) > 6.0:
					r[k] = (r[k] as Vector3) - Vector3(-ALB_AXIS[3], 0, ALB_AXIS[2]) * signf(d) * ALB_IN


static func fit_faces(faces: PackedVector3Array) -> PackedVector3Array:
	## Kollision der Bögen und Pfeiler an die nach Fotos gebauten Pfeiler von Albert- und Augustusbrücke angleichen
	var feet := {}                                          # [Pfeiler, Seite] -> tiefster Punkt der Vorlage
	for i in faces.size():
		if style_at(faces[i]) != ST_AUGUSTUS:
			continue
		var q := aug_st(faces[i])
		var pr := aug_pier(q.x)
		var t := q.x - float(pr[0])
		var z := absf(q.y) - 9.25
		if absf(t) > 3.4 or (z <= 0.05 and faces[i].y > -1.0):
			continue
		if z > 1.0:
			var key := Vector2i(AUG_PIERS.find(pr), signi(int(q.y)))
			feet[key] = minf(feet.get(key, INF), faces[i].y)
		var dt := t * (float(pr[2]) / 2.75 - 1.0)
		var dz := (minf(maxf(z, 0.0) * float(pr[1]) / 2.75, float(pr[1]) + 0.5) - maxf(z, 0.0)) * signf(q.y)
		faces[i] += Vector3(AUG_AXIS[2], 0, AUG_AXIS[3]) * dt + Vector3(-AUG_AXIS[3], 0, AUG_AXIS[2]) * dz
	# Sockel: ragt bis zu 3,4 m vor den Schaft, Schiffe und Schwimmer sollen nicht hineinfahren
	for key: Vector2i in feet:
		var pr: Array = AUG_PIERS[key.x]
		var up_side: bool = key.y > 0 and int(pr[4]) > 0
		var pl := _aug_base(pr, float(pr[1]) + (3.2 if up_side else 2.4), 0.38)
		var at := func(v: Vector2, y: float) -> Vector3:
			var u := float(pr[0]) + v.x
			var l := (v.y + 9.25) * float(key.y)
			return Vector3(AUG_AXIS[0] + AUG_AXIS[2] * u - AUG_AXIS[3] * l, y, AUG_AXIS[1] + AUG_AXIS[3] * u + AUG_AXIS[2] * l)
		var y0: float = feet[key]
		var y1 := y0 + 2.4
		for k in range(1, pl.size() - 3, 2):
			var a := pl[k]
			var b := pl[k + 2]
			faces.append_array([at.call(a, y0), at.call(b, y0), at.call(b, y1), at.call(a, y0), at.call(b, y1), at.call(a, y1), at.call(a, y1), at.call(b, y1), at.call(Vector2.ZERO, y1)])
	return alb_faces(faces)


static func river_signs(parent: Node3D, data: Dictionary) -> void:
	## Schifffahrtszeichen der Oberstromseiten. Zwei gelbe Rauten: empfohlene Öffnung, rot-weiße Rauten: Rand der Durchfahrt
	## (weiß zur Fahrrinne), rot-weiß-rote Tafel: gesperrt. Die Zeichen der Unterstromseiten sind nicht belegt und fehlen.
	# Augustusbrücke: Öffnung vor dem Altstädter Ufer, Fotos vom 26. Januar 2024 und 4. September 2025
	var ks := _upstream(data, ST_AUGUSTUS, Vector2(AUG_AXIS[2], AUG_AXIS[3]))
	if ks.size() >= 3:
		_signs(parent, ks.slice(0, 3), 0.54, 0.62, 0.66, [0.176, 0.806], [0.452, 0.529], [1.552], [[0.93, 1.9, 0.20]])
	# Marienbrücke: Öffnung hinter dem dicken Strompfeiler, daneben gesperrt; Lagen aus dem Panoramafoto, die Tafel auch auf
	# dem Foto vom 4. September 2025
	ks = _upstream(data, ST_MARIEN, Vector2(0.9026, -0.4304))
	if ks.size() == 13:
		_signs(parent, ks.slice(6, 9), 0.52, 0.80, 0.72, [0.19, 0.87], [0.48, 0.56], [1.478], [[0.24, 0.0, 0.04], [0.82, 0.0, 0.04]])


static func _upstream(data: Dictionary, st: int, ax: Vector2) -> Array:
	## Kanzeln der Oberstromseite vom Altstädter Ufer aus: Punkt an der Wand auf Gehweghöhe
	var ks: Array = []
	for k: Array in data.get("kanzeln", []):
		if style_at(Vector3(k[0], 0, k[1])) == st and Vector2(k[2], k[3]).dot(Vector2(-ax.y, ax.x)) > 0.5:
			ks.append(Vector3(k[0], k[5], k[1]))
	ks.sort_custom(func(a: Vector3, b: Vector3) -> bool: return Vector2(a.x, a.z).dot(ax) < Vector2(b.x, b.z).dot(ax))
	return ks


static func _signs(parent: Node3D, ks: Array, ledge: float, drop: float, R: float, rims: Array, gold: Array, bars: Array, booms: Array) -> void:
	## Lagen in Pfeilerabständen ab ks[0]; booms: [Lage, Abstand vor der Wand, Steigung]
	var paint := [{}, {}, {}, {}]                             # rot, weiß, gelb, Stahl
	var up := Vector3.UP
	var spot := func(f: float) -> Array:
		var i := clampi(int(f), 0, ks.size() - 2)
		var ax: Vector3 = ks[i + 1] - ks[i]
		ax = Vector3(ax.x, 0, ax.z).normalized()
		return [(ks[i] as Vector3).lerp(ks[i + 1], f - i), ax, ax.cross(up)]
	for e: Array in [[rims[0], 0, 1], [rims[1], 1, 0], [gold[0], 2, 2], [gold[1], 2, 2]]:
		var w: Array = spot.call(e[0])
		var ax: Vector3 = w[1]
		var o: Vector3 = w[2]
		var m: Vector3 = w[0] + o * (ledge + 0.12) - up * drop
		for h in 2:
			var bp := BridgePen.at(paint[e[1 + h]], m)
			for f: float in [1.0, -1.0]:
				var b := m + o * 0.012 * f
				bp.tri(b - up * R, b + up * R, b + ax * R * (-1.0 if h == 0 else 1.0), o * f, ax, Vector2.ZERO, Vector2(0, 1), Vector2(1, 0))
		var st := BridgePen.at(paint[3], m)
		for yy: float in [0.25, -0.20]:
			st.box(m - o * 0.32 + up * yy, ax * 0.025, up * 0.025, o * 0.31)
	for f: float in bars:
		var w: Array = spot.call(f)
		var ax: Vector3 = w[1]
		var o: Vector3 = w[2]
		var m: Vector3 = w[0] + o * (ledge + 0.12) - up * (drop + 0.12)
		for h in 3:
			BridgePen.at(paint[h % 2], m).box(m + up * (0.28 - 0.28 * h), ax * 0.60, up * 0.14, o * 0.012)
		for x: float in [-0.4, 0.4]:
			BridgePen.at(paint[3], m).box(m + ax * x - o * 0.32, ax * 0.025, up * 0.025, o * 0.31)
	for e: Array in booms:
		# Ausleger mit Radarreflektor
		var w: Array = spot.call(e[0])
		var ax: Vector3 = w[1]
		var o: Vector3 = w[2]
		var a: Vector3 = w[0] + o * float(e[1]) - up * 2.6
		var d := (o + up * float(e[2]) - ax * 0.05).normalized()
		var bm := BridgePen.at(paint[3], a)
		_tube(bm, PackedVector3Array([a, a + d * 6.0]), 0.07, 8)
		_tube(bm, PackedVector3Array([a + d * 5.9, a + d * 10.5]), 0.05, 8)
		for sg: float in [-1.0, 1.0]:
			_tube(bm, PackedVector3Array([a + ax * 1.2 * sg + up * 1.4, a + d * 6.0]), 0.007, 3)
		var tip := a + d * 10.7
		for q: Array in [[ax, up, o], [up, o, ax], [o, ax, up]]:
			BridgePen.at(paint[2], tip).box(tip, (q[0] as Vector3) * 0.30, (q[1] as Vector3) * 0.30, (q[2] as Vector3) * 0.004)
	for h in 4:
		BridgePen.flush(paint[h], parent, sign_material(h), 700.0)


static func sign_material(i: int) -> Material:
	## Schifffahrtszeichen: rot, weiß, gelb, Stahl. Die Tafeln sind nachts beleuchtet (Fotos vom 4. Dezember 2025).
	var key := "bridge_sign_%d" % i
	var m := TexLib.get_shared(key)
	if m != null:
		return m
	var c: Color = [Color(0.72, 0.07, 0.06), Color(0.80, 0.80, 0.78), Color(0.78, 0.50, 0.03), Color(0.32, 0.33, 0.34)][i]
	if i == 3:
		var st := StandardMaterial3D.new()
		st.albedo_color = c
		st.roughness = 0.45
		return TexLib.shared_material(key, st)
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/bridge_lamp.gdshader")
	sm.set_shader_parameter("glass", c)
	sm.set_shader_parameter("glow", c)
	sm.set_shader_parameter("strength", 0.55)
	sm.set_shader_parameter("day_glow", 0.0)
	return TexLib.shared_material(key, sm)


static func alb_faces(faces: PackedVector3Array) -> PackedVector3Array:
	## Kollision der Bögen und Pfeiler an die Ansichten der Albertbrücke angleichen: Vor den Flutpfeilern stünde sonst bis zu
	## 2 m weit eine unsichtbare Wand, die großen Pfeiler wären zu schmal
	for i in faces.size():
		if style_at(faces[i]) != ST_ALBERT:
			continue
		var q := alb_st(faces[i])
		var over := absf(q.y) - 11.0
		var f := 1.1
		var s := q.x
		for sp: float in ALB_KANZELN:
			if absf(q.x - sp) < 3.4 and (over > 0.05 or faces[i].y < -0.8):
				f = 1.35
				s = sp + (q.x - sp) * (1.26 if over > 0.05 else 1.8)
		var d := absf(q.y)
		if over > -5.0:
			d = 11.0 - ALB_IN + maxf(over, 0.0) * f + minf(over, 0.0) * 0.5
		faces[i] += Vector3(-ALB_AXIS[3], 0, ALB_AXIS[2]) * signf(q.y) * (d - absf(q.y)) + Vector3(ALB_AXIS[2], 0, ALB_AXIS[3]) * (s - q.x)
	return faces


static func soup(pens: Dictionary, flat: Array) -> void:
	## Flächen eines LoD2-Decks über Steinbögen (Stirn, Untersicht, Kappen): Fugen fluchten mit den Bogenwänden
	for i in flat.size() / 9:
		var o := i * 9
		var a := Vector3(flat[o], flat[o + 1], flat[o + 2])
		var b := Vector3(flat[o + 3], flat[o + 4], flat[o + 5])
		var c := Vector3(flat[o + 6], flat[o + 7], flat[o + 8])
		var nn := -(b - a).cross(c - a)
		if nn.length_squared() < 1e-9:
			continue
		nn = nn.normalized()
		var mid := (a + b + c) / 3.0
		# Albertbrücke: Stirn und Untersicht der Platte baut _cornice_line, der 1 m hohe Kasten der Kartendaten hinge darunter
		if nn.y < 0.6 and style_at(mid) == ST_ALBERT and absf(alb_st(mid).x) < 159.0:
			continue
		var pn := BridgePen.at(pens, mid)
		pn.top_y = maxf(a.y, maxf(b.y, c.y)) + 0.1
		pn.base_y = pn.top_y - 40.0
		if nn.y > 0.6:
			pn.set_part(K_FLOOR, 1.0)
		elif nn.y < -0.6:
			pn.set_part(K_BARREL, 0.5)
		else:
			pn.set_part(K_WALL, 1.0)
		_generic(pn, [a, b, c, null, nn])


static func _generic(pn: BridgePen, r: Array) -> void:
	if r[3] == null:
		var nn: Vector3 = r[4]
		var tt := Vector3(1, 0, 0) if absf(nn.y) > 0.6 else Vector3(-nn.z, 0, nn.x).normalized()
		var ww := Vector3(0, 0, 1) if absf(nn.y) > 0.6 else Vector3.UP
		var a: Vector3 = r[0]
		var b: Vector3 = r[1]
		var c: Vector3 = r[2]
		pn.tri(a, b, c, nn, tt, Vector2(a.dot(tt), a.dot(ww)), Vector2(b.dot(tt), b.dot(ww)), Vector2(c.dot(tt), c.dot(ww)))
	else:
		pn.world_quad(r[0], r[1], r[2], r[3], r[4])


static func _pier_bases(q: Array) -> Array:
	## Fußpunkte der Pfeiler: [Punkt, im Wasser]. Die Pipeline führt Pfeiler 1 m unter Grund bzw. Wasserspiegel.
	var out: Array = []
	for i in q.size():
		var r: Array = q[i]
		if r[3] == null or absf((r[4] as Vector3).y) > 0.1:
			continue
		var a: Vector3 = r[0]
		var b: Vector3 = r[1]
		# Stirnseiten der Pfeiler (quer zur Achse, breit und hoch)
		if a.distance_to(b) < 3.0 or (r[3] as Vector3).y - a.y < 1.0:
			continue
		var m := (a + b) * 0.5
		var y := minf(a.y, b.y) + 1.0
		out.append([Vector3(m.x, y, m.z), absf(y - elbe_y(m.x, m.z)) < 0.12])
	return out


static func _base_of(bases: Array, p: Vector3) -> Array:
	var best := 1e18
	var res: Array = [Vector3(p.x, p.y - 30.0, p.z), false]
	for b in bases:
		var d := Vector2(p.x - b[0].x, p.z - b[0].z).length_squared()
		if d < best:
			best = d
			res = b
	return res if best < 1600.0 else [Vector3(p.x, p.y - 30.0, p.z), false]


static func _cornices(q: Array, used: PackedByteArray, pens: Dictionary, far: Dictionary) -> Dictionary:
	## Konsolgesims neu: Sturz, Hohlkehle, Hängeplatte und Wasserschräge statt eines flachen Bandes; darunter
	## Konsolsteine. Erkennung: Stirn 0,35 m hoch, danach Unter- und Oberseite (0,18 m breit).
	var segs := {1: [], -1: []}
	var i := 0
	while i < q.size() - 2:
		var f: Array = q[i]
		var u: Array = q[i + 1]
		var o: Array = q[i + 2]
		if f[3] != null and u[3] != null and o[3] != null and absf(f[4].y) < 0.1 and u[4].y < -0.9 and o[4].y > 0.9 \
				and absf((f[3] as Vector3).y - (f[0] as Vector3).y - 0.35) < 0.03 and (u[0] as Vector3).distance_to(u[3]) < 0.4:
			var nn: Vector3 = f[4]
			var a: Vector3 = f[3] - nn * 0.18
			var b: Vector3 = f[2] - nn * 0.18
			# Laufrichtung immer gleich zur Außenseite: links davon liegt außen
			var sd := 1 if (b - a).cross(Vector3.UP).dot(nn) > 0.0 else -1
			var up := Vector3(0, 0.1, 0)
			(segs[sd] as Array).append([a + up, b + up] if sd > 0 else [b + up, a + up])
			used[i] = 1
			used[i + 1] = 1
			used[i + 2] = 1
			i += 3
			continue
		i += 1
	var tops := {}
	for sd in segs:
		for line: PackedVector3Array in BridgePen.chains(segs[sd]):
			for p in line:
				tops[Vector2i(roundi(p.x), roundi(p.z))] = p.y
			_cornice_line(line, 1.0, pens, far, true)
	return tops


static func _cornice_line(line: PackedVector3Array, out_sign: float, pens: Dictionary, far: Dictionary, corbels: bool) -> void:
	## line: Oberkante Fahrbahn/Gehweg an der Stirnwand
	if line.size() < 2:
		return
	var side := BridgePen.miter(line, 1.0)
	# Außenrichtung: sie muss von der Brücke wegzeigen; die Aufrufer liefern die Linien so, dass rechts außen liegt
	var t0 := (line[1] - line[0]).normalized()
	if t0.cross(Vector3.UP).dot(side[0]) * out_sign < 0.0:
		for k in side.size():
			side[k] = -side[k]
	var st := style_at(line[line.size() / 2])
	var prof := _ledge_profile(st)
	var s := 0.0
	for k in line.size() - 1:
		var pn := BridgePen.at(pens, line[k])
		pn.set_part(K_SLAB, 1.0)
		pn.top_y = line[k].y + 0.05
		pn.base_y = line[k].y - 30.0
		pn.sweep(PackedVector3Array([line[k], line[k + 1]]), PackedVector3Array([side[k], side[k + 1]]), prof, false, s, 0.0)
		s += line[k].distance_to(line[k + 1])
	if st == ST_ALBERT:
		_alb_bays(line, side, pens, far)
		# Widerlager: An den Brückenenden schließt eine Wangenmauer den Raum unter der Kragplatte
		for k: int in [0, line.size() - 1]:
			if absf(alb_st(line[k]).x) > 150.0:
				var td := (line[k] - line[1 if k == 0 else k - 1]).normalized()
				var pe := BridgePen.at(pens, line[k])
				pe.set_part(K_WALL, 1.0)
				pe.top_y = line[k].y
				pe.base_y = line[k].y - 30.0
				_block(pe, line[k] + td * 0.35 - side[k].normalized() * (ALB_IN * 0.5 + 0.1) + Vector3(0, ALB_SOFFIT - 3.5, 0), td * 0.45, 3.5, side[k].normalized() * (ALB_IN * 0.5 + 0.2))
	if not corbels:
		return
	if st == ST_AUGUSTUS:
		_aug_corbels(line, side, far)
		return
	# Konsolsteine unter der Hängeplatte
	var step: float = CORBELS[st][0]
	var acc := step * 0.5
	for k in line.size() - 1:
		var a := line[k]
		var b := line[k + 1]
		var L := a.distance_to(b)
		if L < 0.01:
			continue
		var t := (b - a) / L
		var o := t.cross(Vector3.UP).normalized()
		if o.dot(side[k]) < 0.0:
			o = -o
		while acc < L:
			if st == ST_ALBERT:
				# Kragsteine sitzen an der zurückliegenden Wand, darüber je eine Rippe der Untersicht
				var m := a + t * acc
				if not _alb_at_pier(alb_st(m).x):
					_corbel(far, m - o * ALB_IN, t, o, st)
				BridgePen.at(far, m).stamp(_rib_mesh(), Transform3D(Basis(Vector3.UP.cross(o), Vector3.UP, o), m))
			else:
				_corbel(far, a + t * acc, t, o, st)
			acc += step
		acc -= L


static func _ledge_profile(st: int) -> PackedVector2Array:
	## Gesims von der Wand (x = 0) nach außen, Höhen unter der Deckoberkante
	if st == ST_ANY:
		return PackedVector2Array([Vector2(0.0, -0.86), Vector2(0.07, -0.86), Vector2(0.07, -0.74), Vector2(0.11, -0.70),
			Vector2(0.20, -0.56), Vector2(0.33, -0.50), Vector2(0.33, -0.44), Vector2(0.37, -0.44), Vector2(0.37, -0.20), Vector2(0.33, -0.14), Vector2(-0.12, -0.06)])
	var d: float = LEDGE[st][0]
	var y: float = LEDGE[st][1]
	if st == ST_ALBERT:
		# Kragplatte der Verbreiterung: Band an der zurückliegenden Wand, Untersicht, glatte helle Stirn mit Deckleiste
		return PackedVector2Array([Vector2(-ALB_IN - 0.02, y - 0.50), Vector2(0.05 - ALB_IN, y - 0.50), Vector2(0.05 - ALB_IN, y), Vector2(d - 0.06, y + 0.03),
			Vector2(d - 0.06, -0.02), Vector2(d, 0.01), Vector2(d, 0.14), Vector2(-0.12, 0.15)])
	if st == ST_MARIEN:
		# hohe glatte Stirn über zwei schmalen Leisten (Foto vom 4. September 2025)
		return PackedVector2Array([Vector2(0.0, y), Vector2(d - 0.10, y), Vector2(d - 0.10, y + 0.03), Vector2(d - 0.05, y + 0.03), Vector2(d - 0.05, y + 0.06),
			Vector2(d, y + 0.06), Vector2(d, -0.05), Vector2(d - 0.02, -0.03), Vector2(-0.12, -0.02)])
	# wulstige Platte (Karnies): unten gekehlt, Stirn gerundet
	return PackedVector2Array([Vector2(0.0, y), Vector2(d - 0.10, y), Vector2(d - 0.10, y + 0.05), Vector2(d - 0.03, y + 0.08), Vector2(d, y + 0.15),
		Vector2(d, -0.20), Vector2(d - 0.05, -0.13), Vector2(-0.12, -0.05)])


static func _alb_bays(line: PackedVector3Array, side: PackedVector3Array, pens: Dictionary, far: Dictionary) -> void:
	## Postamente über den Pfeilern der Albertbrücke: Die Kragplatte springt vieleckig vor, darauf steht ein Block aus
	## hellem Sandstein mit Sockel und Deckplatte, darunter ein breiter Kragstein (Fotos 2016 bis 2025)
	for k in line.size() - 1:
		var s0 := alb_st(line[k]).x
		var s1 := alb_st(line[k + 1]).x
		for sp: float in ALB_PIERS:
			if absf(s1 - s0) < 0.01 or sp < minf(s0, s1) or sp >= maxf(s0, s1):
				continue
			var p := line[k].lerp(line[k + 1], (sp - s0) / (s1 - s0))
			var o := (side[k] + side[k + 1]).normalized()
			var t := Vector3.UP.cross(o)
			var poly := PackedVector3Array()
			for v: Vector2 in ALB_BAY:
				poly.append(p + t * v.x + o * v.y)
			var pn := BridgePen.at(pens, p)
			pn.top_y = p.y + 0.2
			pn.base_y = p.y - 30.0
			pn.set_part(K_SLAB, 1.0)
			_ring(pn, poly, PackedVector2Array([Vector2(0.10, ALB_SOFFIT - 0.02), Vector2(0.10, -0.02), Vector2(0.16, 0.01), Vector2(0.16, 0.16), Vector2(-0.02, 0.17)]), 2)
			pn.top_y = p.y + 1.25
			_ring(pn, poly, PackedVector2Array([Vector2(0.06, 0.14), Vector2(0.06, 0.38), Vector2(0.02, 0.43), Vector2(0.0, 0.45), Vector2(0.0, 0.99), Vector2(0.04, 1.03),
				Vector2(0.08, 1.10), Vector2(0.08, 1.19), Vector2(0.03, 1.23)]), 1)
			# Eckvorlagen und gerahmte Felder auf den drei Ansichten
			var fp := BridgePen.at(far, p)
			fp.set_part(K_SLAB, 1.0, 0.06)
			fp.top_y = p.y + 1.2
			fp.base_y = p.y - 30.0
			for e in 3:
				var a := poly[e + 1]
				var b := poly[e + 2]
				var L := a.distance_to(b)
				var ft := (b - a) / L
				var fo := ft.cross(Vector3.UP)
				if fo.dot(o) < -0.01 or (e != 1 and fo.dot(a - p) < 0.0):
					fo = -fo
				for q: float in [0.10, L - 0.10]:
					fp.box(a + ft * q + fo * 0.015 + Vector3(0, 0.72, 0), ft * 0.095, Vector3(0, 0.27, 0), fo * 0.025, false)
				if L > 0.6:
					fp.box(a + ft * L * 0.5 + fo * 0.012 + Vector3(0, 0.80, 0), ft * (L * 0.5 - 0.30), Vector3(0, 0.12, 0), fo * 0.022)
			# Neuer glatter Kragstein vom Schaft bis unter den Vorsprung, Kopf mit Deckleiste
			pn.set_part(K_SLAB, 0.9)
			pn.top_y = p.y
			pn.box(p + o * (0.38 - ALB_IN) * 0.5 + Vector3(0, ALB_SOFFIT - 0.29, 0), t * 0.46, Vector3(0, 0.27, 0), o * (0.38 + ALB_IN) * 0.5)
			pn.box(p + o * (0.43 - ALB_IN) * 0.5 + Vector3(0, ALB_SOFFIT - 0.08, 0), t * 0.51, Vector3(0, 0.07, 0), o * (0.43 + ALB_IN) * 0.5)


static func _ring(pn: BridgePen, poly: PackedVector3Array, prof: PackedVector2Array, lids: int) -> void:
	## Vieleckiger Körper: Profil (Ausladung, Höhe) auf Gehrung um den Grundriss. lids: 0 offen, 1 Deckel, 2 auch Boden
	var n := poly.size()
	var mid := Vector3.ZERO
	for p in poly:
		mid += p / float(n)
	var ext := PackedVector3Array([poly[n - 1]])
	ext.append_array(poly)
	ext.append(poly[0])
	ext.append(poly[1])
	var sd := BridgePen.miter(ext, 1.0)
	if sd[1].dot(poly[0] - mid) < 0.0:
		for k in sd.size():
			sd[k] = -sd[k]
	pn.sweep(ext.slice(1, n + 2), sd.slice(1, n + 2), prof, false, 0.0, poly[0].y + prof[0].y)
	var t := (poly[3] - poly[2]).normalized()
	var o := t.cross(Vector3.UP)
	for lid in lids:
		var e := prof[prof.size() - 1] if lid == 0 else prof[0]
		var c := mid + Vector3(0, e.y, 0)
		for k in n:
			var a := ext[k + 1] + sd[k + 1] * e.x + Vector3(0, e.y, 0)
			var b := ext[k + 2] + sd[k + 2] * e.x + Vector3(0, e.y, 0)
			pn.tri(c, a, b, Vector3.UP if lid == 0 else Vector3.DOWN, t, Vector2.ZERO, Vector2((a - c).dot(t), (a - c).dot(o)), Vector2((b - c).dot(t), (b - c).dot(o)))


static var _corbels: Dictionary = {}
static var _corbel_lock := Mutex.new()


static func _corbel(far: Dictionary, p: Vector3, t: Vector3, o: Vector3, st: int, wide := 1.0) -> void:
	## Konsolstein unter der Hängeplatte: p = Deckoberkante an der Wand, t = entlang, o = nach außen
	BridgePen.at(far, p).stamp(_corbel_mesh(st, wide), Transform3D(Basis(Vector3.UP.cross(o), Vector3.UP, o), p))


static func _corbel_mesh(st: int, wide: float) -> Mesh:
	## Vorlage: Ursprung an der Deckoberkante in der Wandflucht, x entlang, z nach außen
	var key := Vector2i(st, roundi(wide * 100.0))
	_corbel_lock.lock()
	if _corbels.has(key):
		_corbel_lock.unlock()
		return _corbels[key]
	var c: Array = CORBELS[st]
	var y0: float = LEDGE[st][1] - (0.06 if st == ST_ANY else 0.0)
	var pr: Array = c[2]
	var pc := BridgePen.new()
	pc.set_part(K_SLAB, 0.8, 0.2 if st == ST_AUGUSTUS else 0.0)      # dort heller neuer Sandstein unter der dunklen Platte
	pc.top_y = -0.2
	pc.base_y = -30.0
	var w: float = float(c[1]) * wide
	var hw := Vector3(w * 0.5, 0, 0)
	var t := Vector3(1, 0, 0)
	var w0 := Vector3(0, 0, 0.02)
	var pts := PackedVector3Array()
	for v: Array in pr:
		pts.append(Vector3(0, y0 + float(v[1]), v[0]))
	var nr := PackedVector3Array()
	for j in pts.size() - 1:
		var e := pts[j + 1] - pts[j]
		nr.append(Vector3(0, -e.z, e.y).normalized())
	# Unterseite
	var u0 := Vector3(0, pts[0].y, 0.02)
	pc.quad(u0 - hw, u0 + hw, pts[0] + hw, pts[0] - hw, Vector3.DOWN, t, Vector2(0, 0), Vector2(w, 0), Vector2(w, 0.1), Vector2(0, 0.1))
	for j in nr.size():
		var f0 := pts[j]
		var f1 := pts[j + 1]
		# Rundungen glatt, Leisten kantig
		var na := nr[j]
		var nb := nr[j]
		if j > 0 and nr[j - 1].dot(na) > 0.80:
			na = (na + nr[j - 1]).normalized()
		if j < nr.size() - 1 and nr[j + 1].dot(nb) > 0.80:
			nb = (nb + nr[j + 1]).normalized()
		pc.quad_n(f0 - hw, f0 + hw, f1 + hw, f1 - hw, na, na, nb, nb, t, Vector2(0, f0.y), Vector2(w, f0.y), Vector2(w, f1.y), Vector2(0, f1.y), pc.color, pc.color, pc.color, pc.color)
		for sg: float in [-1.0, 1.0]:
			var e := hw * sg
			pc.quad(w0 + e + Vector3(0, f0.y, 0), f0 + e, f1 + e, w0 + e + Vector3(0, f1.y, 0), t * sg, Vector3(0, 0, 1), Vector2(0, f0.y), Vector2(f0.z, f0.y), Vector2(f1.z, f1.y), Vector2(0, f1.y))
	_corbels[key] = pc.mesh()
	_corbel_lock.unlock()
	return _corbels[key]


static func stamp_key(m: Mesh) -> Vector2i:
	## Schlüssel eines Konsolennetzes für den Zwischenspeicher, stamp_mesh() baut es daraus wieder auf
	_corbel_lock.lock()
	var k: Vector2i = _corbels.find_key(m)
	_corbel_lock.unlock()
	return k


static func stamp_mesh(k: Vector2i) -> Mesh:
	return _rib_mesh() if k.x < 0 else _corbel_mesh(k.x, k.y / 100.0)


static func _rib_mesh() -> Mesh:
	## Rippe in der Untersicht der Albertbrücke, Ursprung an der Deckoberkante über der Plattenstirn
	var key := Vector2i(-1, 0)
	_corbel_lock.lock()
	if not _corbels.has(key):
		var pr := BridgePen.new()
		pr.set_part(K_SLAB, 0.85)
		pr.base_y = -30.0
		pr.box(Vector3(0, ALB_SOFFIT - 0.02, -(ALB_IN - 0.10) * 0.5), Vector3(float(CORBELS[ST_ALBERT][0]) * 0.25, 0, 0), Vector3(0, 0.03, 0), Vector3(0, 0, (ALB_IN + 0.10) * 0.5))
		_corbels[key] = pr.mesh()
	_corbel_lock.unlock()
	return _corbels[key]


static func _arches(q: Array, used: PackedByteArray, bases: Array, pens: Dictionary) -> void:
	## Bögen: je Schritt Wand +, Wand −, Laibung, Ring +, Unterseite, Ring −, Unterseite
	var arch: Array = []
	var i := 2
	while i < q.size():
		var r: Array = q[i]
		if used[i] == 0 and r[3] != null and r[4].y < -0.9 and (r[0] as Vector3).distance_to(r[3]) > 2.0 and i + 4 < q.size():
			var st := {"r0": r[0], "r1": r[1], "l1": r[2], "l0": r[3], "wp": q[i - 2], "wm": q[i - 1], "ring": q[i + 1]}
			for k in range(-2, 5):
				used[i + k] = 1
			if not arch.is_empty() and (arch[-1]["r1"] as Vector3).distance_to(r[0]) > 0.05:
				_arch(arch, bases, pens)
				arch = []
			arch.append(st)
			i += 5
			continue
		i += 1
	if not arch.is_empty():
		_arch(arch, bases, pens)


static func _arch(st: Array, bases: Array, pens: Dictionary, plain := false) -> void:
	## plain: bündiger Ring ohne Schlussstein
	var n := st.size() + 1
	var R := PackedVector3Array()
	var L := PackedVector3Array()
	var top := PackedFloat32Array()
	for s in st:
		R.append(s["r0"])
		L.append(s["l0"])
		top.append((s["wp"][3] as Vector3).y)
	R.append(st[-1]["r1"])
	L.append(st[-1]["l1"])
	top.append((st[-1]["wp"][2] as Vector3).y)
	var mid := (R[n / 2] + L[n / 2]) * 0.5
	var span := R[0].distance_to(R[n - 1])
	var rg: Array = st[st.size() / 2]["ring"]
	var ring_t := clampf((rg[2] as Vector3).y - (rg[1] as Vector3).y, 0.45, 1.1)
	# Augustusbrücke: Stampfbetongewölbe mit Sandsteinstirn (Recherche data/research/bruecken.json)
	var conc := style_at(mid) == ST_AUGUSTUS
	var width := R[0].distance_to(L[0])
	# Zwickel aus unregelmäßigem Bruchstein: an der Albertbrücke nur über den Uferwegen (Fotos vom 3. März 2022)
	var ms := absf(alb_st(mid).x)
	var rubble := 0.05 if style_at(mid) == ST_ALBERT and ms > 112.0 and ms < 129.0 else 0.0
	# Bogenlänge und Normale (nach innen, unten) je Punkt
	var arc := PackedFloat32Array([0.0])
	var nrm := PackedVector3Array()
	for k in range(1, n):
		arc.append(arc[k - 1] + R[k].distance_to(R[k - 1]))
	for k in n:
		var d := (R[mini(k + 1, n - 1)] - R[maxi(k - 1, 0)]).normalized()
		var hx := Vector3(d.x, 0, d.z)
		var h := hx.length()
		var nn := Vector3(0, -1, 0) if h < 0.02 else (hx / h * d.y + Vector3(0, -h, 0)).normalized()
		nrm.append(nn)
	var b0 := _base_of(bases, (R[0] + L[0]) * 0.5)
	var b1 := _base_of(bases, (R[n - 1] + L[n - 1]) * 0.5)
	# --- Laibung in Streifen quer: innen dunkler (dort kommt kein Himmelslicht an) ---
	var lat: Array[float] = [0.0, 0.9, 2.6, 5.5]
	var cols := PackedFloat32Array()
	for x in lat:
		if x < width * 0.5 - 0.3:
			cols.append(x)
	var half := cols.duplicate()
	cols.append(width * 0.5)
	for k in range(half.size() - 1, -1, -1):
		cols.append(width - half[k])
	for k in n - 1:
		var bs: Array = b0 if k < n / 2 else b1
		var pn := BridgePen.at(pens, R[k])
		pn.base_y = bs[0].y
		pn.top_y = R[k].y + 1.5
		var wet := 1.0 if bs[1] else 0.0
		for j in cols.size() - 1:
			var f0 := cols[j] / width
			var f1 := cols[j + 1] / width
			var a0 := _barrel_ao(minf(cols[j], width - cols[j]), span)
			var a1 := _barrel_ao(minf(cols[j + 1], width - cols[j + 1]), span)
			# Zusatzwert: Breite des Gewölbes / 20 m, damit der Shader beide Ränder kennt (Verzahnung der Bogensteine)
			pn.set_part(K_BARREL_CONC if conc else K_BARREL, a0, minf(width * 0.05, 2.0), wet)
			var c0 := pn.color
			pn.set_part(K_BARREL_CONC if conc else K_BARREL, a1, minf(width * 0.05, 2.0), wet)
			var c1 := pn.color
			var A := R[k].lerp(L[k], f0)
			var B := R[k].lerp(L[k], f1)
			var C := R[k + 1].lerp(L[k + 1], f1)
			var D := R[k + 1].lerp(L[k + 1], f0)
			pn.quad_n(A, B, C, D, nrm[k], nrm[k], nrm[k + 1], nrm[k + 1], (L[k] - R[k]).normalized(),
				Vector2(cols[j], arc[k]), Vector2(cols[j + 1], arc[k]), Vector2(cols[j + 1], arc[k + 1]), Vector2(cols[j], arc[k + 1]), c0, c1, c1, c0)
	# --- Stirnseiten ---
	for sd in 2:
		var E := L if sd == 0 else R
		var F := R if sd == 0 else L
		var outv := (E[0] - F[0]).normalized()
		var proud := 0.015 if plain else (0.11 if ring_t > 0.9 else 0.07)
		for k in n - 1:
			var bs: Array = b0 if k < n / 2 else b1
			var pn := BridgePen.at(pens, E[k])
			var o0 := (E[k] - F[k]).normalized()
			var o1 := (E[k + 1] - F[k + 1]).normalized()
			var t := (E[k + 1] - E[k]).normalized()
			pn.base_y = bs[0].y
			pn.top_y = maxf(top[k], top[k + 1]) + 0.85
			var wet := 1.0 if bs[1] else 0.0
			# Stirnring radial: Dicke entlang der Bogennormalen, begrenzt durch die Wandoberkante
			var x0 := E[k] - nrm[k] * minf(ring_t, (top[k] - E[k].y + 0.25) / maxf(-nrm[k].y, 0.35))
			var x1 := E[k + 1] - nrm[k + 1] * minf(ring_t, (top[k + 1] - E[k + 1].y + 0.25) / maxf(-nrm[k + 1].y, 0.35))
			pn.set_part(K_RING, 1.0, ring_t, wet)
			var pr0 := o0 * proud
			var pr1 := o1 * proud
			pn.quad(E[k] + pr0, E[k + 1] + pr1, x1 + pr1, x0 + pr0, outv, t, Vector2(arc[k], 0), Vector2(arc[k + 1], 0),
				Vector2(arc[k + 1], x1.distance_to(E[k + 1])), Vector2(arc[k], x0.distance_to(E[k])))
			# Untersicht und Rücken des vortretenden Rings
			pn.quad_n(E[k], E[k + 1], E[k + 1] + pr1, E[k] + pr0, nrm[k], nrm[k + 1], nrm[k + 1], nrm[k], t,
				Vector2(arc[k], 0.2), Vector2(arc[k + 1], 0.2), Vector2(arc[k + 1], 0.2 + proud), Vector2(arc[k], 0.2 + proud), pn.color, pn.color, pn.color, pn.color)
			pn.quad_n(x0, x1, x1 + pr1, x0 + pr0, -nrm[k], -nrm[k + 1], -nrm[k + 1], -nrm[k], t,
				Vector2(arc[k], 0.2), Vector2(arc[k + 1], 0.2), Vector2(arc[k + 1], 0.2 + proud), Vector2(arc[k], 0.2 + proud), pn.color, pn.color, pn.color, pn.color)
			# Zwickelwand vom Bogenrücken bis unter das Gesims
			var th := Vector3(E[k + 1].x - E[k].x, 0, E[k + 1].z - E[k].z)
			var sl := th.length()
			th /= maxf(sl, 0.001)
			var ua := _run_u(E[k], th)
			pn.set_part(K_WALL, 1.0, rubble, wet)
			var wt0 := Vector3(E[k].x, top[k] + 0.12, E[k].z)
			var wt1 := Vector3(E[k + 1].x, top[k + 1] + 0.12, E[k + 1].z)
			var wb0 := Vector3(E[k].x, minf(E[k].y + 0.02, wt0.y - 0.02), E[k].z)
			var wb1 := Vector3(E[k + 1].x, minf(E[k + 1].y + 0.02, wt1.y - 0.02), E[k + 1].z)
			pn.quad(wb0, wb1, wt1, wt0, outv, th, Vector2(ua, wb0.y), Vector2(ua + sl, wb1.y), Vector2(ua + sl, wt1.y), Vector2(ua, wt0.y))
		# Schlussstein: höher als der Ring, vortretend, nach unten verjüngt
		if span > 9.0 and ring_t > 0.55 and not conc and not plain:             # Augustusbrücke: gleich hohe Bogensteine (Foto Detail 3)
			var kc := 0
			for k in n:
				if E[k].y > E[kc].y:
					kc = k
			var pn2 := BridgePen.at(pens, E[kc])
			var tk := (E[mini(kc + 1, n - 1)] - E[maxi(kc - 1, 0)]).normalized()
			tk = Vector3(tk.x, 0, tk.z).normalized()
			var hk := minf(ring_t + 0.28, top[kc] - E[kc].y + 0.3)
			var big := 1.0 if ring_t > 0.9 else 0.65
			pn2.set_part(K_SLAB, 1.0)
			pn2.top_y = top[kc] + 0.85
			pn2.base_y = b0[0].y
			_keystone(pn2, E[kc] - Vector3(0, 0.07 * big, 0), tk, outv, 0.36 * big, 0.47 * big, hk + 0.07 * big, (proud + 0.15 * big))


static func _run_u(p: Vector3, t: Vector3) -> float:
	## Lauflänge entlang der Wand aus der Lage: gleiche Fugen auf aneinanderstoßenden Wandstücken
	return p.dot(t)


static func _barrel_ao(d: float, span: float) -> float:
	## Anteil des Himmels-/Bodenlichts d Meter hinter der Stirn: weite Bögen lassen mehr Licht hinein.
	## Nur schwach: SDFGI und SSAO rechnen die große Verdeckung schon, doppelt gezählt wurde die Laibung schwarz.
	return lerpf(1.0, 0.80, smoothstep(0.0, clampf(span * 0.24, 2.5, 9.0), d))


static func _keystone(pn: BridgePen, p: Vector3, t: Vector3, o: Vector3, w0: float, w1: float, h: float, d: float) -> void:
	var up := Vector3(0, h, 0)
	var a := p - t * w0 + o * d
	var b := p + t * w0 + o * d
	var c := p + t * w1 + up + o * d
	var e := p - t * w1 + up + o * d
	pn.quad(a, b, c, e, o, t, Vector2(0.1, 0), Vector2(0.1 + w0 * 2.0, 0), Vector2(0.1 + w1 * 2.0, h), Vector2(0.1, h))
	var bk := o * d
	pn.quad(a, b, b - bk, a - bk, Vector3.DOWN, t, Vector2(0.1, 0), Vector2(0.8, 0), Vector2(0.8, d), Vector2(0.1, d))
	pn.quad(e, c, c - bk, e - bk, Vector3.UP, t, Vector2(0.1, 0), Vector2(0.8, 0), Vector2(0.8, d), Vector2(0.1, d))
	for s: float in [-1.0, 1.0]:
		var lo := p + t * w0 * s
		var hi := p + t * w1 * s + up
		var nn := (t * s * h - Vector3.UP * (w1 - w0)).normalized()
		pn.quad(lo, lo + bk, hi + bk, hi, nn, o, Vector2(0.1, 0), Vector2(0.1 + d, 0), Vector2(0.1 + d, h), Vector2(0.1, h))


static func _shells(q: Array, used: PackedByteArray, pens: Dictionary, far: Dictionary) -> void:
	## Runde Pfeilervorlagen (Kanzeln): die Pipeline liefert drei Halbzylinder (Sockel, Schaft, Gesims) aus je
	## 12 Feldern samt Kreisringen. Neu: 28 Felder, Sockel mit Anzug und abgeschrägter Oberkante, Gesimsprofil.
	var groups := {}
	var i := 0
	while i + 11 < q.size():
		if used[i] == 0 and _is_shell(q, i):
			var a: Vector3 = q[i][0]
			var b: Vector3 = q[i + 11][1]
			var c := (a + b) * 0.5
			var key := Vector2i(roundi(c.x * 4.0), roundi(c.z * 4.0))
			if not groups.has(key):
				groups[key] = {"c": c, "s": []}
			(groups[key]["s"] as Array).append({"r": Vector2(a.x - b.x, a.z - b.z).length() * 0.5, "y0": a.y, "y1": (q[i][3] as Vector3).y,
				"t": Vector3(a.x - c.x, 0, a.z - c.z).normalized(), "m": Vector3((q[i + 5][1] as Vector3).x - c.x, 0, (q[i + 5][1] as Vector3).z - c.z).normalized()})
			for k in 12:
				used[i + k] = 1
			i += 12
			# zugehörige Kreisringe
			while i + 11 < q.size() and used[i] == 0 and q[i][3] != null and absf(q[i][4].y) > 0.9 and _is_ring(q, i, c):
				for k in 12:
					used[i + k] = 1
				i += 12
			continue
		i += 1
	for key in groups:
		var g: Dictionary = groups[key]
		var shells: Array = g["s"]
		if shells.size() < 2:
			for s in shells:
				_half_tube(pens, g["c"], s, PackedVector2Array([Vector2(0, s["y0"]), Vector2(0, s["y1"])]), K_SHAFT, 0.0, s["y0"] + 1.0, false)
			continue
		var plinth: Dictionary = shells[0]
		var shaft: Dictionary = shells[1]
		var c: Vector3 = g["c"]
		var gnd: float = plinth["y0"] + 1.0
		var wet: bool = absf(gnd - elbe_y(c.x, c.z)) < 0.12
		var yp: float = plinth["y1"]
		var yr: float = shaft["y1"]
		var yd := yr - 0.22
		var st := style_at(c)
		if st != ST_ANY:
			_elbe_pier(pens, far, groups, c, plinth, shaft, gnd, wet, st)
			continue
		# Sockel: 6 % Anzug, oben 0,35 m Schräge; der Schaft verjüngt sich kaum merklich
		var bat := (yp - gnd) * 0.06
		_half_tube(pens, c, plinth, PackedVector2Array([Vector2(bat + 0.06, gnd - 1.0), Vector2(0.0, yp - 0.34), Vector2(0.05, yp - 0.34),
			Vector2(0.05, yp - 0.16), Vector2(-0.34, yp + 0.10)]), K_SHAFT, 1.0 if wet else 0.0, gnd, true)
		_half_tube(pens, c, shaft, PackedVector2Array([Vector2(0.03, yp - 0.1), Vector2(0.0, yd - 0.86)]), K_SHAFT, 1.0 if wet else 0.0, gnd, true)
		_half_tube(pens, c, shaft, PackedVector2Array([Vector2(0.0, yd - 0.86), Vector2(0.07, yd - 0.86), Vector2(0.07, yd - 0.74), Vector2(0.11, yd - 0.70), Vector2(0.20, yd - 0.56),
			Vector2(0.33, yd - 0.50), Vector2(0.33, yd - 0.44), Vector2(0.37, yd - 0.44), Vector2(0.37, yd - 0.20), Vector2(0.33, yd - 0.14), Vector2(0.0, yd - 0.08), Vector2(0.0, yr), Vector2(-0.5, yr)]), K_SLAB, 0.0, gnd, true)


static func _elbe_pier(pens: Dictionary, far: Dictionary, groups: Dictionary, c: Vector3, plinth: Dictionary, shaft: Dictionary, gnd: float, wet: bool, st: int) -> void:
	## Pfeilervorlage mit Kanzel nach dem Vorbild der jeweiligen Brücke
	var r: float = shaft["r"]
	var tx: Vector3 = shaft["t"]
	var mx: Vector3 = shaft["m"]
	var yd: float = float(shaft["y1"]) - 0.22             # Deckoberkante
	var yp: float = plinth["y1"]
	var ww := 1.0 if wet else 0.0
	if st == ST_ALBERT:
		_alb_pier(pens, far, c, tx, mx, gnd, yp, yd, ww, true)
		return
	if st == ST_AUGUSTUS:
		_aug_pier(pens, far, c, tx, mx, gnd, yd, ww)
		return
	# Der Fuß läuft unter der Brücke durch: bis zur Mitte, wenn gegenüber die gleiche Vorlage steht, sonst ganz
	var run := 21.0
	var paired := false
	for k in groups:
		var d: Vector3 = (groups[k]["c"] as Vector3) - c
		var back := -d.dot(mx)
		if back > 8.0 and back < 32.0 and absf(d.dot(tx)) < 1.5:
			run = back * 0.5
			paired = true
	var lp := _ledge_profile(st)
	var ledge := PackedVector2Array()
	for v in lp:
		ledge.append(Vector2(v.x, yd + v.y))
	ledge.append(Vector2(ledge[ledge.size() - 1].x, yd))      # senkrecht bis zum Deck: schräg nach außen zeigte der Streifen ins Innere
	var low: float = yd + lp[0].y                         # hier endet der Schaft
	var foot: PackedVector2Array
	var top: float
	# sieben schmale Ringe, kegelförmig gestapelt
	top = gnd + clampf((low - gnd) * 0.42, 1.5, 4.2)
	foot = _torus_foot(gnd, top, [[0.16, 1.18], [0.15, 1.02], [0.14, 0.86], [0.14, 0.70], [0.14, 0.52], [0.14, 0.34], [0.13, 0.16]], 0.0, 0.15)
	_round(pens, c, r, tx, mx, foot, run, K_SLAB, ww, gnd, 0.5)
	if not paired:
		_round(pens, c - mx * run, r, -tx, -mx, foot, 0.0, K_SLAB, ww, gnd, 0.5)     # stromab: runder Abschluss um den Vorkopf
	_round(pens, c, r, tx, mx, PackedVector2Array([Vector2(0.0, top - 0.1), Vector2(0.0, low + 0.02)]), 0.0, K_SHAFT, ww, gnd, 0.0)
	_round(pens, c, r, tx, mx, ledge, 0.0, K_SLAB, 0.0, gnd, 0.0)
	# Konsolen strahlenförmig um die Kanzel
	var cnt := maxi(3, roundi(PI * r / float(CORBELS[st][0])))
	for k in cnt:
		var a := PI * (float(k) + 0.5) / float(cnt)
		var o := tx * cos(a) + mx * sin(a)
		_corbel(far, Vector3(c.x, yd, c.z) + o * r, Vector3.UP.cross(o).normalized(), o, st)


# --- Pfeiler der Augustusbrücke ---------------------------------------------------------------------------

static func unmarked(r: Dictionary) -> bool:
	## Straßenstücke auf der Augustusbrücke: Seit der Sanierung liegt dort Pflaster ohne jede Fahrbahnmarkierung (Foto vom
	## 4. Februar 2022, Blick vom Schloßplatz über die ganze Brücke)
	if not bool(r.get("bridge", false)):
		return false
	var pts: Array = r["pts"]
	var m: Array = pts[pts.size() / 2]
	return style_at(Vector3(m[0], 0, m[1])) == ST_AUGUSTUS


static func aug_st(p: Vector3) -> Vector2:
	## Lage an der Augustusbrücke: x entlang der Achse, y quer dazu (positiv = oberstrom)
	return Vector2((p.x - AUG_AXIS[0]) * AUG_AXIS[2] + (p.z - AUG_AXIS[1]) * AUG_AXIS[3], (p.z - AUG_AXIS[1]) * AUG_AXIS[2] - (p.x - AUG_AXIS[0]) * AUG_AXIS[3])


static func aug_pier(s: float) -> Array:
	var best: Array = AUG_PIERS[0]
	for a: Array in AUG_PIERS:
		if absf(s - float(a[0])) < absf(s - float(best[0])):
			best = a
	return best


static func aug_plan(pr: Array, off: float) -> PackedVector2Array:
	## Umriss der Kanzel (entlang, vor der Wand) um off nach außen versetzt, von +x nach −x: gerade Flanken, runder Kopf
	var w: float = pr[2]
	var ext: float = float(pr[1]) - w
	var c := Vector2(0, ext)
	var p := Vector2(pr[3], 0)
	# Tangente vom Wandpunkt an den Kopfkreis
	var d := p - c
	var a := d.angle() + acos(clampf(w / d.length(), -1.0, 1.0))
	var n := Vector2.from_angle(a)
	var out := PackedVector2Array()
	# Anfang auf der um off vorgeschobenen Wandlinie
	var tdir := Vector2(-n.y, n.x)
	var s0 := p + n * off
	out.append(s0 + tdir * ((off - s0.y) / tdir.y))
	const N := 18
	for k in N + 1:
		out.append(c + Vector2.from_angle(lerpf(a, PI - a, float(k) / N)) * (w + off))
	out.append(Vector2(-out[0].x, out[0].y))
	return out


static func aug_rails(rails: Array, kanzeln: Array) -> Array:
	## Brüstungen der Augustusbrücke: statt des Halbkreises der Kartendaten der Umriss der wirklichen Kanzel
	var kz: Array = []
	for k: Array in kanzeln:
		var c := Vector3(k[0], 0, k[1])
		if style_at(c) == ST_AUGUSTUS:
			kz.append([c, Vector3(k[2], 0, k[3]), aug_pier(aug_st(c).x), float(k[5]) + AUG_WALK, [], {}])
	if kz.is_empty():
		return rails
	var out: Array = []
	for r: Array in rails:
		var parts: Array = [[Vector3(r[0], 0, r[1]), Vector3(r[2], 0, r[3])]]
		if style_at(parts[0][0]) == ST_AUGUSTUS:
			for k: Array in kz:
				var c: Vector3 = k[0]
				var o: Vector3 = k[1]
				var t := o.cross(Vector3.UP)
				var half := aug_plan(k[2], 0.29)[0].x
				var next: Array = []
				for q: Array in parts:
					var a: Vector3 = q[0]
					var b: Vector3 = q[1]
					var za := (a - c).dot(o)
					var zb := (b - c).dot(o)
					if minf(za, zb) < -2.0 or maxf(za, zb) > 4.0 or minf(absf((a - c).dot(t)), absf((b - c).dot(t))) > 14.0 + absf((b - a).dot(t)):
						next.append(q)
						continue
					if a.distance_to(c) < 2.75 and b.distance_to(c) < 2.75:
						k[4] = r
						continue                                  # Feld des alten Halbkreises
					var ta := (a - c).dot(t)
					var tb := (b - c).dot(t)
					if absf(tb - ta) < 0.01 or (maxf(ta, tb) <= -half or minf(ta, tb) >= half):
						next.append(q)
						continue
					var fa := (-half - ta) / (tb - ta)
					var fb := (half - ta) / (tb - ta)
					if minf(fa, fb) > 0.0:
						next.append([a, a.lerp(b, minf(fa, fb))])
					if maxf(fa, fb) < 1.0:
						next.append([a.lerp(b, maxf(fa, fb)), b])
					# Anschlusspunkte: die Brüstung der Kanzel beginnt genau dort, wo die gerade endet
					for f: float in [fa, fb]:
						if f > 0.0 and f < 1.0:
							var e := a.lerp(b, f)
							k[5][signi(int(signf((e - c).dot(t))))] = e
				parts = next
		for q: Array in parts:
			var e := r.duplicate()
			e[0] = q[0].x
			e[1] = q[0].z
			e[2] = q[1].x
			e[3] = q[1].z
			out.append(e)
	for k: Array in kz:
		if (k[4] as Array).is_empty():
			continue
		var t := (k[1] as Vector3).cross(Vector3.UP)
		var pl := aug_plan(k[2], 0.29)
		for i in pl.size() - 1:
			var a: Vector3 = k[0] + t * pl[i].x + k[1] * pl[i].y
			var b: Vector3 = k[0] + t * pl[i + 1].x + k[1] * pl[i + 1].y
			if i == 0:
				a = k[5].get(1, a)
			if i == pl.size() - 2:
				b = k[5].get(-1, b)
			var e: Array = (k[4] as Array).duplicate()
			e[0] = a.x
			e[1] = a.z
			e[2] = b.x
			e[3] = b.z
			e[4] = k[3]
			out.append(e)
	return out


static func aug_floor(data: Dictionary) -> PackedVector3Array:
	## Fußwegboden der Kanzeln als Dreiecke, dient auch der Kollision
	var out := PackedVector3Array()
	for k: Array in data.get("kanzeln", []):
		var c := Vector3(k[0], 0, k[1])
		if style_at(c) != ST_AUGUSTUS:
			continue
		var o := Vector3(k[2], 0, k[3])
		var t := o.cross(Vector3.UP)
		var pl := aug_plan(aug_pier(aug_st(c).x), 0.30)
		pl.append(Vector2(pl[pl.size() - 1].x, -0.15))
		pl.append(Vector2(pl[0].x, -0.15))
		var ix := Geometry2D.triangulate_polygon(pl)
		for i in range(0, ix.size(), 3):
			var q: Array[Vector3] = []
			for j in 3:
				q.append(c + t * pl[ix[i + j]].x + o * pl[ix[i + j]].y + Vector3(0, float(k[5]) + AUG_WALK, 0))
			if (q[2] - q[0]).cross(q[1] - q[0]).y < 0.0:
				q = [q[0], q[2], q[1]]
			out.append_array(q)
	return out


static func _loft(pn: BridgePen, c: Vector3, tx: Vector3, mx: Vector3, rows: Array, abs_v: bool) -> void:
	## Haut über Querschnittsreihen gleicher Punktzahl, Punkte als (entlang, Höhe, vor der Wand) von +x nach −x.
	## Normalen weich, wo der Knick klein ist. abs_v: UV.y ist die Höhe (Steinlagen), sonst die abgewickelte Länge
	var n: int = (rows[0] as PackedVector3Array).size()
	var b0 := Vector3(c.x, 0, c.z)
	var nr: Array = []                          # je Streifen und Feld die Flächennormale
	for j in rows.size() - 1:
		var l := PackedVector3Array()
		for k in n - 1:
			var a: Vector3 = rows[j][k]
			var b: Vector3 = rows[j][k + 1]
			var d: Vector3 = rows[j + 1][k]
			var e: Vector3 = rows[j + 1][k + 1]
			l.append((d + e - a - b).cross(b + e - a - d).normalized())
		nr.append(l)
	var u := PackedFloat32Array([0.0])
	for k in n - 1:
		u.append(u[k] + (rows[0][k] as Vector3).distance_to(rows[0][k + 1]))
	var vv := 0.0
	for j in rows.size() - 1:
		var A: PackedVector3Array = rows[j]
		var B: PackedVector3Array = rows[j + 1]
		var dv := A[n / 2].distance_to(B[n / 2])
		var cur: PackedVector3Array = nr[j]
		var below: PackedVector3Array = nr[j - 1] if j > 0 else cur
		var above: PackedVector3Array = nr[j + 1] if j < nr.size() - 1 else cur
		var P := PackedVector3Array([Vector3.ZERO, Vector3.ZERO, Vector3.ZERO, Vector3.ZERO])
		var N := P.duplicate()
		for k in n - 1:
			var f := cur[k]
			if f.length_squared() < 0.5:
				continue
			for c4 in 4:
				var i := k + (1 if c4 == 1 or c4 == 2 else 0)
				var other := below if c4 < 2 else above
				var kk := clampi(i - 1 if i == k else i, 0, n - 2)
				var s := f
				for g: Vector3 in [cur[kk], other[k], other[kk]]:
					if g.dot(f) > 0.72:
						s += g
				s = s.normalized()
				var v := A[i] if c4 < 2 else B[i]
				P[c4] = b0 + tx * v.x + mx * v.z + Vector3(0, v.y, 0)
				N[c4] = tx * s.x + mx * s.z + Vector3(0, s.y, 0)
			var v0 := A[k].y if abs_v else vv
			var v1 := B[k].y if abs_v else vv + dv
			var w0 := A[k + 1].y if abs_v else vv
			var w1 := B[k + 1].y if abs_v else vv + dv
			pn.quad_n(P[0], P[1], P[2], P[3], N[0], N[1], N[2], N[3], (P[1] - P[0] + P[2] - P[3]).normalized(), Vector2(u[k], v0), Vector2(u[k + 1], w0), Vector2(u[k + 1], w1), Vector2(u[k], v1),
				pn.color, pn.color, pn.color, pn.color)
		vv += dv


static func _row(pl: PackedVector2Array, y: float) -> PackedVector3Array:
	var o := PackedVector3Array()
	for p in pl:
		o.append(Vector3(p.x, y, p.y))
	return o


static func _aug_nose(pr: Array, phi: float, rnd: float, off: float) -> PackedVector2Array:
	## Grundriss des Vorkopfs: vom Kopfkreis des Schafts tangential zur gerundeten Spitze
	var w: float = pr[2]
	var ext: float = float(pr[1]) - w
	var out := PackedVector2Array()
	var rc := rnd
	var cz := (w - rc) / cos(phi)                                # Mitte der Ausrundung
	const M := 7
	var t0 := Vector2(sin(phi), cos(phi))
	for k in 6:
		out.append((t0 * w).lerp(Vector2(0, cz) + t0 * rc, float(k) / 5.0) + t0 * off + Vector2(0, ext))
	for k in range(1, 2 * M):
		var a := phi * (1.0 - float(k) / M)
		out.append(Vector2(sin(a), cos(a)) * (rc + off) + Vector2(0, cz + ext))
	for k in range(5, -1, -1):
		out.append(Vector2(-out[k].x, out[k].y))
	return out


static func _aug_ring(pr: Array, front: float, back: float, side: float) -> PackedVector2Array:
	## Grundriss eines Fußwulstes: Spitze bei front, die Enden laufen bei back gerundet in den Schaft ein
	var w: float = pr[2]
	var ext: float = float(pr[1]) - w
	var tw := w if back <= ext else sqrt(maxf(w * w - (back - ext) * (back - ext), 0.0))
	var e := 0.55
	var ts := tw + side
	var out := PackedVector2Array()
	for k in 3:
		var a := PI * 0.5 * float(k) / 3.0
		out.append(Vector2(tw - 0.12 + (side + 0.12) * sin(a), back + e * (1.0 - cos(a))))
	const N := 16
	for k in N + 1:
		var a := PI * float(k) / N
		out.append(Vector2(ts * cos(a), back + e + (front - back - e) * sin(a)))
	for k in range(2, -1, -1):
		out.append(Vector2(-out[k].x, out[k].y))
	return out


static func _aug_pier(pens: Dictionary, far: Dictionary, c: Vector3, tx: Vector3, mx: Vector3, gnd: float, yd: float, wet: float) -> void:
	## Strompfeiler und Landpfeiler nach den Fotos vom 8. und 20. Juli 2015, 16. November 2018 und 4. September 2025
	var q := aug_st(c)
	var pr := aug_pier(q.x)
	var w: float = pr[2]
	var D: float = pr[1]
	var ext := D - w
	var kind: int = pr[4] if q.y > 0.0 else 0
	var up := Vector3.UP
	var lp := _ledge_profile(ST_AUGUSTUS)
	var low: float = yd + lp[0].y
	var y1 := low - 0.62                                          # Unterkante der ausladenden Kanzelwand
	var top := gnd + clampf((low - gnd) * 0.40, 1.6, 3.9)
	var pn := BridgePen.at(pens, c)
	pn.base_y = gnd
	# Schaft bis zur Brückenmitte: unter den Bögen ist er die Pfeilerwand
	var sh := PackedVector2Array([Vector2(w, -9.6), Vector2(w, 0.0)])
	const N := 24
	for k in N + 1:
		var a := PI * float(k) / N
		sh.append(Vector2(w * cos(a), ext + w * sin(a)))
	sh.append_array([Vector2(-w, 0.0), Vector2(-w, -9.6)])
	pn.top_y = low + 0.9
	pn.set_part(K_SHAFT, 1.0, 0.0, wet)
	_loft(pn, c, tx, mx, [_row(sh, gnd + 0.4), _row(sh, y1 + 0.02)], true)
	var kz := aug_plan(pr, 0.0)
	_loft(pn, c, tx, mx, [_row(kz, y1), _row(kz, low + 0.02)], true)
	# Untersicht der ausladenden Ecken
	var th := kz[1]
	pn.set_part(K_SLAB, 0.7)
	for sg: float in [1.0, -1.0]:
		var fan := PackedVector2Array([Vector2(w, 0.0)])
		for v in sh.slice(2, 2 + N / 2):
			if v.y < th.y:
				fan.append(v)
		fan.append(th)
		for k in fan.size() - 1:
			var tri: Array[Vector3] = []
			for v: Vector2 in [kz[0], fan[k], fan[k + 1]]:
				tri.append(Vector3(c.x, y1, c.z) + tx * v.x * sg + mx * v.y)
			if (tri[1] - tri[0]).cross(tri[2] - tri[0]).length() > 1e-4:
				pn.tri(tri[0], tri[1], tri[2], Vector3.DOWN, tx, kz[0], fan[k], fan[k + 1])
		_aug_steps(far, c, tx * sg, mx, kz[0].x - w, th.y, w, y1)
	# Gesims um die Kanzel, darüber die Kante bis zum Boden
	pn.top_y = yd + 0.1
	pn.set_part(K_SLAB, 1.0)
	var rows: Array = []
	for v in lp.slice(0, lp.size() - 1):
		rows.append(_row(aug_plan(pr, v.x), yd + v.y))
	# senkrecht bis unter die Brüstung, sonst sähe man von unten durch den Spalt
	rows.append(_row(aug_plan(pr, lp[lp.size() - 2].x), yd + AUG_WALK - 0.02))
	rows.append(_row(aug_plan(pr, 0.0), yd + AUG_WALK - 0.02))
	_loft(pn, c, tx, mx, rows, false)
	# Konsolen vom Scheitel der Kanzel nach beiden Seiten
	var line := aug_plan(pr, 0.0)
	var tot := 0.0
	for k in line.size() - 1:
		tot += line[k].distance_to(line[k + 1])
	var cnt := maxi(3, roundi((tot - 0.5) / float(CORBELS[ST_AUGUSTUS][0])))
	for k in cnt:
		var want := tot * (float(k) + 0.5) / float(cnt)
		for i in line.size() - 1:
			var L := line[i].distance_to(line[i + 1])
			if want <= L:
				var d := (line[i + 1] - line[i]) / L
				var p := line[i] + d * want
				var t := tx * d.x + mx * d.y
				var o := tx * d.y - mx * d.x
				if o.dot(tx * p.x + mx * (p.y - ext)) < 0.0:
					o = -o
				if kind != 2 or absf(p.x) > 1.0:
					_corbel(far, Vector3(c.x, yd, c.z) + tx * p.x + mx * p.y, t, o, ST_AUGUSTUS)
				break
			want -= L
	# --- Fuß: glatter Sockel läuft unter der Brücke durch, die Wülste darüber biegen in den Schaft ein ---
	var nose := 0.0 if kind == 0 else (w - 0.5) * (1.0 / cos(0.785) - 1.0)
	var H := top - gnd
	var tiers: Array = [[0.38, 2.40, 9.0, 0.38], [0.20, 2.13, 3.08, 0.30], [0.17, 1.85, 2.63, 0.24], [0.14, 1.48, 2.03, 0.20], [0.11, 0.70, 1.28, 0.16]]
	if kind > 0:
		tiers = [[0.38, 1.95, 9.0, 0.38], [0.27, 1.50, 3.4, 0.30], [0.21, 1.20, 2.9, 0.24], [0.14, 0.72, 2.3, 0.18]]
	pn.top_y = top + 0.1
	pn.set_part(K_SLAB, 1.0, 0.5, wet)
	var y := gnd
	for i in tiers.size():
		var ti: Array = tiers[i]
		var h: float = H * float(ti[0])
		var front: float = D + nose + float(ti[1])
		rows = []
		if i == 0:
			rows.append(_row(_aug_base(pr, front + 0.04, float(ti[3]) + 0.04), gnd - 1.0))
		var rd := minf(h * 0.52, 0.55)
		if i > 0:
			rows.append(_row(_aug_ring(pr, front - 0.07, D - float(ti[2]) + 0.05, float(ti[3]) - 0.05), y - 0.02))
		for m in 4:
			var a := PI * 0.5 * float(m) / 3.0
			var ins := rd * (1.0 - cos(a)) * (1.0 if i > 0 else 0.62)
			var yy := y + h - rd + rd * sin(a) if m > 0 else y + h - rd
			if i == 0:
				rows.append(_row(_aug_base(pr, front - ins, float(ti[3]) - ins * 0.5), yy))
			else:
				rows.append(_row(_aug_ring(pr, front - ins, D - float(ti[2]) + ins * 0.35, maxf(float(ti[3]) - ins * 0.35, 0.03)), yy))
		_loft(pn, c, tx, mx, rows, false)
		# Trittfläche nach innen
		var last: PackedVector3Array = rows[rows.size() - 1]
		var inn := PackedVector3Array()
		for v in last:
			inn.append(Vector3(v.x * 0.6, v.y + 0.03, minf(v.z, D - 1.2)))
		_loft(pn, c, tx, mx, [last, inn], false)
		y += h
	# Rolle unter dem Bogen über dem Sockel
	for sg: float in [1.0, -1.0]:
		rows = []
		var yr := gnd + H * float(tiers[0][0])
		for z: float in [-9.6, -0.35, -0.12, 0.0]:
			var pts := PackedVector3Array()
			for m in 6:
				var a := PI * 0.5 * float(m) / 5.0
				var rr := 0.42 if z < -0.2 else (0.34 if z < -0.05 else 0.02)
				pts.append(Vector3((w + 0.02 + 0.24 * (rr / 0.42) * cos(a)) * sg, yr - 0.02 + rr * 1.3 * sin(a), z))
			rows.append(pts)
		_loft(pn, c, tx, mx, rows if sg < 0.0 else [rows[3], rows[2], rows[1], rows[0]], false)
	if kind > 0:
		_aug_cutwater(pens, c, tx, mx, pr, kind, top, yd, wet, gnd)


static func _aug_base(pr: Array, front: float, side: float) -> PackedVector2Array:
	## Grundriss des glatten Sockels: gerade unter der Brücke, vorn halbe Ellipse
	var w: float = float(pr[2]) + side
	var z0 := float(pr[1]) - float(pr[2])
	var out := PackedVector2Array([Vector2(w, -9.6), Vector2(w, z0 * 0.5)])
	const N := 16
	for k in N + 1:
		var a := PI * float(k) / N
		out.append(Vector2(w * cos(a), z0 + (front - z0) * sin(a)))
	out.append_array([Vector2(-w, z0 * 0.5), Vector2(-w, -9.6)])
	return out


static func _aug_steps(far: Dictionary, c: Vector3, t: Vector3, o: Vector3, over: float, zt: float, w: float, y1: float) -> void:
	## Gestufte Kragsteine in der Ecke zwischen Wand und Pfeiler: t zeigt vom Pfeiler weg, over = Ausladung an der Wand
	if over < 0.12:
		return
	var up := Vector3.UP
	var pc := BridgePen.at(far, c)
	pc.set_part(K_SLAB, 0.8, 0.2)
	pc.top_y = y1 + 0.5
	pc.base_y = y1 - 30.0
	var b := Vector3(c.x, 0, c.z)
	var cols := clampi(floori(zt / 0.62), 2, 5)
	const HH := 0.40
	for i in 3:
		for k in cols - i:
			var z := 0.30 + 0.62 * float(k)
			var d := (over * (1.0 - z / maxf(zt, 0.1)) + 0.16) * (1.0 - 0.27 * float(i))
			var hi := y1 - HH * float(i)
			var p := b + t * w + o * z + up * hi
			var hw := o * 0.23
			# gerundete Stirn
			var prof := [Vector2(0.0, -HH), Vector2(d * 0.55, -HH), Vector2(d * 0.86, -HH * 0.72), Vector2(d, -HH * 0.30), Vector2(d, 0.0)]
			for j in prof.size() - 1:
				var e0: Vector2 = prof[j]
				var e1: Vector2 = prof[j + 1]
				var f0 := p + t * e0.x + up * e0.y
				var f1 := p + t * e1.x + up * e1.y
				var nn := (t * (e1.y - e0.y) - up * (e1.x - e0.x)).normalized()
				pc.quad(f0 - hw, f0 + hw, f1 + hw, f1 - hw, nn, o, Vector2(0, e0.y), Vector2(0.46, e0.y), Vector2(0.46, e1.y), Vector2(0, e1.y))
				if j > 0:
					for sg: float in [-1.0, 1.0]:
						pc.quad(p + hw * sg + up * e0.y, f0 + hw * sg, f1 + hw * sg, p + hw * sg + up * e1.y, o * sg, t, Vector2(0, e0.y), e0, e1, Vector2(0, e1.y))
			if i > 0 or k >= cols - i - 1:
				pc.quad(p - hw, p + hw, p + hw + t * d, p - hw + t * d, up, o, Vector2.ZERO, Vector2(0.46, 0), Vector2(0.46, d), Vector2(0, d))


static func _aug_cutwater(pens: Dictionary, c: Vector3, tx: Vector3, mx: Vector3, pr: Array, kind: int, top: float, yd: float, wet: float, gnd: float) -> void:
	## Vorkopf (Eisbrecher) an der Oberstromseite: gerundete Schneide, Traufkante und Walmdach aus Stein am Schaft
	var w: float = pr[2]
	var ext: float = float(pr[1]) - w
	var phi := 0.785 if kind == 1 else 0.92
	var rnd := 0.55 if kind == 1 else 0.9
	var ye := yd - 5.0
	var pn := BridgePen.at(pens, c)
	pn.base_y = gnd
	pn.top_y = ye + 0.9
	pn.set_part(K_SHAFT, 1.0, 0.0, wet)
	var body := _aug_nose(pr, phi, rnd, 0.0)
	_loft(pn, c, tx, mx, [_row(body, top - 0.7), _row(body, ye)], true)
	pn.set_part(K_SLAB, 0.95, 0.8)
	pn.top_y = ye + 2.0
	var eave := _aug_nose(pr, phi, rnd, 0.10)
	var roof := PackedVector3Array()
	for v in eave:
		var d := Vector2(v.x, v.y - ext)
		var a := absf(atan2(d.x, d.y))                       # Winkel aus der Pfeilerachse
		var on := d.normalized() * (w - 0.02)
		roof.append(Vector3(on.x, ye + 0.30 + clampf((w + 0.1 - w * cos(maxf(phi - a, 0.0))) * 1.12, 0.0, 1.3 if kind == 1 else 0.98), on.y + ext))
	_loft(pn, c, tx, mx, [_row(body, ye), _row(eave, ye + 0.05), _row(eave, ye + 0.30), roof], false)
	if kind != 2:
		return
	# Mittelpfeiler: Die Traufe läuft als Gesims an den Flanken weiter und endet über einer Löwenmaske
	var z0 := minf(1.5, ext)
	for sg: float in [1.0, -1.0]:
		var pl: Array = []
		for off: float in [0.0, 0.30, 0.34, 0.0]:
			var l := PackedVector2Array([Vector2((w - 0.02) * sg, z0), Vector2((w + off) * sg, z0), Vector2((w + off) * sg, ext)])
			for k in range(1, 9):
				var a := (PI * 0.5 - phi) * float(k) / 8.0
				l.append(Vector2(cos(a) * (w + off) * sg, ext + sin(a) * (w + off)))
			if sg < 0.0:
				l.reverse()
			pl.append(l)
		_loft(pn, c, tx, mx, [_row(pl[0], ye - 0.06), _row(pl[1], ye + 0.05), _row(pl[2], ye + 0.30), _row(pl[3], ye + 0.62)], false)
		var m := Vector3(c.x, ye - 0.42, c.z) + tx * (w + 0.12) * sg + mx * (z0 + 0.55)
		pn.set_part(K_SLAB, 0.9, 0.25)
		_aug_mask(pn, m, mx * -sg, tx * sg, 0.40)
		pn.set_part(K_SLAB, 0.95, 0.5)
	_aug_arms(pens, c + mx * ext, tx, mx, w, yd - 3.72, yd)


static func _aug_corbels(line: PackedVector3Array, side: PackedVector3Array, far: Dictionary) -> void:
	## Konsolen der Augustusbrücke, von jedem Bogenscheitel aus nach beiden Seiten geteilt. Am Scheitel sitzt eine breite
	## Konsole mit Kopf (Fotos „Augustusbrücke Detail 1“ und „3“), der Bogen am Altstädter Kai hat keine (Foto vom 1. Mai 2026)
	var ends: Array = [[-143.4, 0.0]]
	for pr: Array in AUG_PIERS:
		ends.append([pr[0], float(pr[3]) + 0.45])
	ends.append([160.8, 0.0])
	var step: float = CORBELS[ST_AUGUSTUS][0]
	for i in ends.size() - 1:
		var lo: float = float(ends[i][0]) + float(ends[i][1])
		var hi: float = float(ends[i + 1][0]) - float(ends[i + 1][1])
		var mid: float = (float(ends[i][0]) + float(ends[i + 1][0])) * 0.5
		if i == 0:
			mid = -129.15
		elif i == ends.size() - 2:
			mid = 150.85
		for n in range(-18, 19):
			var s := mid + step * float(n)
			if s < lo + 0.3 or s > hi - 0.3:
				continue
			for k in line.size() - 1:
				var sa := aug_st(line[k]).x
				var sb := aug_st(line[k + 1]).x
				if absf(sb - sa) < 0.01 or s < minf(sa, sb) or s >= maxf(sa, sb):
					continue
				var p := line[k].lerp(line[k + 1], (s - sa) / (sb - sa))
				var t := (line[k + 1] - line[k]).normalized()
				var o := t.cross(Vector3.UP).normalized()
				if o.dot(side[k]) < 0.0:
					o = -o
				_corbel(far, p, t, o, ST_AUGUSTUS, 1.75 if n == 0 else 1.0)
				if n == 0:
					var pn := BridgePen.at(far, p)
					pn.set_part(K_SLAB, 0.95, 0.25)
					var y0 := float(LEDGE[ST_AUGUSTUS][1])
					var m := p + o * 0.44 + Vector3(0, y0 - 0.40, 0)
					var up := Vector3.UP
					# Kapuze mit Tuch bis auf die Konsole, Gesicht, Nase, Augenhöhlen, Mund
					_limb(pn, m - up * 0.30, m + up * 0.10, 0.36, 0.33, 14)
					_limb(pn, m + o * 0.15 - up * 0.15, m + o * 0.15 + up * 0.10, 0.215, 0.245, 14)
					_limb(pn, m + o * 0.385 - up * 0.045, m + o * 0.375 + up * 0.09, 0.040, 0.022)
					_limb(pn, m + o * 0.338 - up * 0.16 - t * 0.05, m + o * 0.338 - up * 0.16 + t * 0.05, 0.026, 0.026)
					_limb(pn, m + o * 0.352 + up * 0.13 - t * 0.13, m + o * 0.352 + up * 0.13 + t * 0.13, 0.03, 0.03)
					pn.box(p + o * 0.40 + up * (y0 + 0.06), t * 0.52, up * 0.09, o * 0.30)
				break


static func _aug_mask(pn: BridgePen, m: Vector3, t: Vector3, o: Vector3, r: float) -> void:
	## Löwenkopf als Konsole: Mähne aus Lappen, Stirn, Schnauze, Kiefer
	var up := Vector3.UP
	for k in 9:
		var a := TAU * float(k) / 9.0 + 0.35
		BridgeParts._ball(pn, m + (t * cos(a) + up * sin(a)) * r * 0.78 - o * r * 0.10, r * 0.40, 8, 6)
	BridgeParts._ball(pn, m + o * r * 0.12, r * 0.72, 12, 8)
	BridgeParts._ball(pn, m + o * r * 0.72 - up * r * 0.16, r * 0.36, 9, 6)
	BridgeParts._ball(pn, m + o * r * 0.55 - up * r * 0.52, r * 0.30, 8, 6)
	for sg: float in [-1.0, 1.0]:
		BridgeParts._ball(pn, m + o * r * 0.56 + up * r * 0.30 + t * r * 0.34 * sg, r * 0.20, 7, 5)


static func _aug_arms(pens: Dictionary, c: Vector3, tx: Vector3, mx: Vector3, r: float, y0: float, yd: float) -> void:
	## Wappentafel des Mittelpfeilers (Oberstromseite, Foto vom 20. Juli 2015): sächsisches Wappen mit zwei Löwen als
	## Schildhaltern, seitlich je zwei Nischen, darüber ein geschwungener Giebel; am Gesims Krone und zwei liegende Löwen.
	## c = Mitte des Kopfkreises. Die Bildhauerarbeit ist vereinfacht.
	var up := Vector3.UP
	var pn := BridgePen.at(pens, c)
	pn.base_y = y0 - 8.0
	pn.top_y = yd + 1.0
	pn.set_part(K_SLAB, 0.95, 0.25)
	var b := Vector3(c.x, 0, c.z)
	var at := func(x: float, y: float, d: float) -> Array:
		# Punkt auf dem Zylinder: x = Bogenlänge ab Mitte, d = Abstand von der Fläche
		var a := x / r
		var o := mx * cos(a) + tx * sin(a)
		return [b + o * (r + d) + up * y, tx * cos(a) - mx * sin(a), o]
	var bow := func(x0: float, x1: float, ya: float, yb: float, d: float, lift: float) -> void:
		# gebogenes Band, lift hebt die Mitte an (Giebelschwung)
		var n := maxi(2, int(absf(x1 - x0) / 0.22))
		for k in n:
			var xa := lerpf(x0, x1, float(k) / n)
			var xb := lerpf(x0, x1, float(k + 1) / n)
			var la := lift * cos(clampf(xa / 1.1, -1.0, 1.0) * PI * 0.5)
			var lb := lift * cos(clampf(xb / 1.1, -1.0, 1.0) * PI * 0.5)
			var P: Array = [at.call(xa, ya + la, -0.03), at.call(xb, ya + lb, -0.03), at.call(xa, ya + la, d), at.call(xb, ya + lb, d), at.call(xa, yb + la, d), at.call(xb, yb + lb, d), at.call(xa, yb + la, -0.03), at.call(xb, yb + lb, -0.03)]
			var o: Vector3 = (P[2][2] + P[3][2]).normalized()
			var t: Vector3 = P[2][1]
			pn.quad(P[2][0], P[3][0], P[5][0], P[4][0], o, t, Vector2(xa, ya), Vector2(xb, ya), Vector2(xb, yb), Vector2(xa, yb))
			pn.quad(P[0][0], P[1][0], P[3][0], P[2][0], Vector3.DOWN, t, Vector2(xa, 0), Vector2(xb, 0), Vector2(xb, d), Vector2(xa, d))
			pn.quad(P[6][0], P[7][0], P[5][0], P[4][0], up, t, Vector2(xa, 0), Vector2(xb, 0), Vector2(xb, d), Vector2(xa, d))
			if k == 0:
				pn.quad(P[0][0], P[2][0], P[4][0], P[6][0], -t * signf(x1 - x0), o, Vector2(0, ya), Vector2(d, ya), Vector2(d, yb), Vector2(0, yb))
			if k == n - 1:
				pn.quad(P[1][0], P[3][0], P[5][0], P[7][0], t * signf(x1 - x0), o, Vector2(0, ya), Vector2(d, ya), Vector2(d, yb), Vector2(0, yb))
	var ball := func(x: float, y: float, d: float, rr: float) -> void:
		BridgeParts._ball(pn, at.call(x, y, d)[0], rr, 8, 6)
	# Sockelleiste, Grundplatte, Pilaster, Gebälk mit geschwungenem Giebel
	bow.call(-1.75, 1.75, y0, y0 + 0.20, 0.26, 0.0)
	bow.call(-1.70, 1.70, y0 + 0.20, y0 + 2.18, 0.07, 0.0)
	bow.call(-1.80, 1.80, y0 + 2.18, y0 + 2.34, 0.16, 0.0)
	bow.call(-1.15, 1.15, y0 + 2.05, y0 + 2.22, 0.30, 0.20)
	bow.call(-1.90, -0.95, y0 + 2.34, y0 + 2.46, 0.26, 0.0)
	bow.call(0.95, 1.90, y0 + 2.34, y0 + 2.46, 0.26, 0.0)
	for sg: float in [-1.0, 1.0]:
		for x: float in [0.86, 1.62]:
			bow.call(sg * x - 0.07, sg * x + 0.07, y0 + 0.20, y0 + 2.18, 0.15, 0.0)
		bow.call(sg * 0.93, sg * 1.55, y0 + 1.12, y0 + 1.24, 0.15, 0.0)
		for yy: float in [0.68, 1.66]:
			# Rundbogennische mit Helm beziehungsweise Rosette
			var n0: Array = at.call(sg * 1.24, y0 + yy, 0.07)
			var arc := PackedVector2Array()
			for k in 11:
				arc.append(Vector2(cos(PI * k / 10.0) * 0.27, 0.08 + sin(PI * k / 10.0) * 0.27))
			for k in 10:
				var m := (arc[k] + arc[k + 1]) * 0.5
				var dd := (arc[k + 1] - arc[k]) * 0.55
				pn.box(n0[0] + n0[1] * m.x + up * m.y + n0[2] * 0.04, n0[1] * dd.x + up * dd.y, (n0[1] * m.x + up * (m.y - 0.08)).normalized() * 0.035, n0[2] * 0.05)
			_relief(pn, n0[0] + up * -0.06, n0[1], n0[2], PackedVector2Array(range(12).map(func(k: int) -> Vector2: return Vector2.from_angle(TAU * k / 12.0) * (0.17 if yy < 1.0 else 0.13))), 0.10, 0.55)
	# Schild, Helmzier und Schildhalter
	var ce: Array = at.call(0.0, y0 + 1.08, 0.07)
	var grow := PackedVector2Array()
	for v: Vector2 in MED_SCHILD:
		grow.append(v * Vector2(1.35, 1.55))
	_relief(pn, ce[0], ce[1], ce[2], grow, 0.10, 0.90)
	var small := PackedVector2Array()
	for v: Vector2 in MED_SCHILD:
		small.append(v * 0.55)
	_relief(pn, ce[0] + ce[2] * 0.10 + up * 0.05, ce[1], ce[2], small, 0.06, 0.86)
	for k in 4:
		# Rautenkranz und Balken im Herzschild
		pn.box(ce[0] + ce[2] * 0.165 + up * (0.15 - 0.07 * k), ce[1] * 0.12, up * 0.013, ce[2] * 0.012)
	for k in 5:
		var a := lerpf(-0.75, 0.75, k / 4.0)
		ball.call(a * 0.62, y0 + 1.66 + 0.05 * cos(a * 2.0), 0.13, 0.085)
		for j in 3:
			ball.call(a * (0.72 + 0.16 * j), y0 + 1.78 + 0.11 * j * cos(a), 0.12, 0.06 - 0.012 * j)
	var limb := func(sg: float, yb: float, l: Array) -> void:
		# l = Folge von [x, y, Abstand, Dicke]: Körper und Glieder als verjüngte Rundstücke
		for k in l.size() - 1:
			_limb(pn, at.call(sg * float(l[k][0]), yb + float(l[k][1]), l[k][2])[0], at.call(sg * float(l[k + 1][0]), yb + float(l[k + 1][1]), l[k + 1][2])[0], l[k][3], l[k + 1][3])
	for sg: float in [-1.0, 1.0]:
		# Schildhalter: aufgerichtete Löwen, Kopf nach außen gewandt
		limb.call(sg, y0, [[0.62, 0.62, 0.12, 0.13], [0.70, 0.98, 0.12, 0.115], [0.69, 1.34, 0.14, 0.15], [0.74, 1.56, 0.15, 0.15]])
		limb.call(sg, y0, [[0.76, 1.60, 0.20, 0.12], [0.80, 1.56, 0.31, 0.07]])
		limb.call(sg, y0, [[0.66, 1.40, 0.18, 0.075], [0.50, 1.46, 0.20, 0.055], [0.40, 1.40, 0.20, 0.05]])
		limb.call(sg, y0, [[0.66, 1.26, 0.18, 0.07], [0.52, 1.14, 0.20, 0.05], [0.44, 1.20, 0.20, 0.045]])
		limb.call(sg, y0, [[0.64, 0.64, 0.16, 0.11], [0.52, 0.56, 0.20, 0.07], [0.56, 0.42, 0.17, 0.05], [0.46, 0.41, 0.19, 0.045]])
		limb.call(sg, y0, [[0.66, 0.62, 0.12, 0.11], [0.76, 0.52, 0.14, 0.065], [0.72, 0.42, 0.13, 0.05]])
		limb.call(sg, y0, [[0.72, 0.72, 0.10, 0.03], [0.86, 0.80, 0.09, 0.028], [0.83, 0.98, 0.09, 0.028], [0.90, 1.12, 0.09, 0.04]])
	bow.call(-0.78, 0.78, y0 + 0.26, y0 + 0.40, 0.20, 0.0)
	# Krone auf der Mittelkonsole, daneben die liegenden Löwen vor dem Gesims
	var k0: Array = at.call(0.0, yd - 0.72, 0.0)
	pn.box(k0[0] + k0[2] * 0.22, k0[1] * 0.42, up * 0.30, k0[2] * 0.26)
	var kc: Vector3 = k0[0] + k0[2] * 0.42 + up * 0.62
	for k in 12:
		var a := TAU * k / 12.0
		var dir: Vector3 = k0[1] * cos(a) + k0[2] * sin(a)
		BridgeParts._ball(pn, kc + dir * 0.45 - up * 0.12, 0.10, 7, 5)
		if k % 2 == 0:
			for j in 4:
				var h0 := float(j) / 4.0
				var h1 := float(j + 1) / 4.0
				_limb(pn, kc + dir * (0.45 - 0.37 * h0 * h0) + up * (0.0 + 0.50 * h0), kc + dir * (0.45 - 0.37 * h1 * h1) + up * (0.50 * h1), 0.07, 0.06)
	BridgeParts._ball(pn, kc + up * 0.08, 0.37, 12, 8)
	BridgeParts._ball(pn, kc + up * 0.60, 0.11, 8, 6)
	for sg: float in [-1.0, 1.0]:
		# Löwen: Leib auf dem Gesims, Pranken an der Krone, Hinterbein und Schweif hängen herab
		limb.call(sg, yd - 0.18, [[1.72, -0.06, 0.52, 0.21], [1.36, -0.02, 0.56, 0.17], [1.00, 0.06, 0.60, 0.23], [0.82, 0.22, 0.62, 0.25]])
		limb.call(sg, yd - 0.18, [[0.80, 0.30, 0.74, 0.18], [0.72, 0.24, 0.92, 0.11]])
		limb.call(sg, yd - 0.18, [[0.92, 0.0, 0.70, 0.12], [0.66, -0.06, 0.72, 0.08], [0.48, 0.0, 0.70, 0.075]])
		limb.call(sg, yd - 0.18, [[1.74, -0.14, 0.58, 0.17], [1.88, -0.40, 0.54, 0.10], [1.76, -0.62, 0.54, 0.065], [1.68, -0.68, 0.58, 0.06]])
		limb.call(sg, yd - 0.18, [[1.86, 0.02, 0.48, 0.045], [2.04, 0.02, 0.44, 0.04], [2.10, -0.20, 0.42, 0.04], [2.02, -0.38, 0.42, 0.06]])


static func _limb(pn: BridgePen, a: Vector3, b: Vector3, ra: float, rb: float, NS := 8) -> void:
	## Verjüngtes Rundstück mit halbkugeligen Enden
	var ax := (b - a).normalized()
	var e := ax.cross(Vector3.UP if absf(ax.y) < 0.9 else Vector3.RIGHT).normalized()
	var f := ax.cross(e)
	var prof := PackedVector3Array()                       # (Lage entlang, Radius, Anteil der Achse an der Normalen)
	var L := a.distance_to(b)
	for k in 3:
		var w := -PI * 0.5 + PI * 0.5 * float(k) / 3.0
		prof.append(Vector3(sin(w) * ra, cos(w) * ra, sin(w)))
	prof.append(Vector3(0, ra, 0))
	for k in range(0, 4):
		var w := PI * 0.5 * float(k) / 3.0
		prof.append(Vector3(L + sin(w) * rb, cos(w) * rb, sin(w)))
	for j in prof.size() - 1:
		var p := prof[j]
		var q := prof[j + 1]
		for k in NS:
			var d0 := e * cos(TAU * k / NS) + f * sin(TAU * k / NS)
			var d1 := e * cos(TAU * (k + 1) / NS) + f * sin(TAU * (k + 1) / NS)
			var np := sqrt(maxf(1.0 - p.z * p.z, 0.0))
			var nq := sqrt(maxf(1.0 - q.z * q.z, 0.0))
			pn.quad_n(a + ax * p.x + d0 * p.y, a + ax * p.x + d1 * p.y, a + ax * q.x + d1 * q.y, a + ax * q.x + d0 * q.y,
				d0 * np + ax * p.z, d1 * np + ax * p.z, d1 * nq + ax * q.z, d0 * nq + ax * q.z, (d1 - d0).normalized(),
				Vector2(k * 0.05, p.x), Vector2(k * 0.05 + 0.05, p.x), Vector2(k * 0.05 + 0.05, q.x), Vector2(k * 0.05, q.x), pn.color, pn.color, pn.color, pn.color)


static func _alb_at_pier(s: float) -> bool:
	for sp: float in ALB_PIERS:
		if absf(s - sp) < 2.05:
			return true
	for sp: float in ALB_KANZELN:
		if absf(s - sp) < 3.75:
			return true
	return false


static func _alb_pier(pens: Dictionary, far: Dictionary, c: Vector3, tx: Vector3, mx: Vector3, gnd: float, yp: float, yd: float, wet: float, big: bool) -> void:
	## Pfeiler der Albertbrücke nach Fotos von 2018, 2022 und 2025: Unterbau mit gerundeten Ecken und tiefen Lagerfugen, der
	## mit seinem Kopfgesims unter dem Bogen durchläuft, darauf Postament mit Spiegelquadern, Schaft und gekehltes Kapitell.
	var up := Vector3.UP
	var plan: Array = [Vector2(-2.24, 0), Vector2(-2.24, 2.4), Vector2(2.24, 2.4), Vector2(2.24, 0)]
	var shaft: Array = [Vector2(-1.40, -0.3), Vector2(-1.40, 1.55), Vector2(1.40, 1.55), Vector2(1.40, -0.3)]
	if big:
		plan = [Vector2(-4.10, 0), Vector2(-4.10, 1.35), Vector2(-1.32, 4.25), Vector2(1.32, 4.25), Vector2(4.10, 1.35), Vector2(4.10, 0)]
		shaft = ALB_SCHAFT
	var rc := 0.9 if big else 0.75
	var yb := yp - 0.62
	const BAT := 0.035
	var foot := (yp - gnd) * BAT
	var body := PackedVector2Array([Vector2(0.14 + foot, gnd - 1.0), Vector2(0.14 + foot, gnd + 0.50), Vector2(0.02 + foot, gnd + 0.60)])
	# Lagerfugen auf den Schichthöhen des Shaders (0,72 m)
	var y := ceilf((gnd + 0.75) / 0.72) * 0.72
	while y < yb - 0.2:
		var x := (yp - y) * BAT
		body.append_array([Vector2(x, y - 0.035), Vector2(x - 0.045, y - 0.018), Vector2(x - 0.045, y + 0.018), Vector2(x, y + 0.035)])
		y += 0.72
	body.append(Vector2(0.62 * BAT, yb))
	_drum(pens, c, plan, rc, tx, mx, body, K_SHAFT, wet, gnd, 0.0)
	_drum(pens, c, plan, rc, tx, mx, PackedVector2Array([Vector2(0.02, yb), Vector2(0.08, yb + 0.05), Vector2(0.11, yb + 0.12), Vector2(0.06, yb + 0.19), Vector2(0.06, yb + 0.25),
		Vector2(0.17, yb + 0.33), Vector2(0.23, yb + 0.36), Vector2(0.25, yb + 0.44), Vector2(0.23, yb + 0.58), Vector2(0.17, yp), Vector2(-rc, yp + 0.16)]), K_SLAB, 0.0, gnd, 0.25)
	if yd < yp + 1.2 or yd > yp + 14.0:
		return
	var o0 := Vector3(c.x, 0, c.z)
	var low := yd + ALB_SOFFIT - 0.46                        # Kapitelloberkante, darüber sitzen die Kragsteine
	var hb: float = (shaft[shaft.size() - 1] as Vector2).x
	var pn := BridgePen.at(pens, c)
	pn.base_y = gnd
	pn.top_y = yd
	pn.set_part(K_WALL, 1.0)
	if big:
		# Pfeilerkern unter dem Bogen auf die wahre Dicke bringen, oben verschwindet er im Gewölbe
		_block(pn, Vector3(c.x, yp + 1.25, c.z) - mx * 4.45, tx * hb, 1.35, mx * 4.4)
	else:
		_block(pn, Vector3(c.x, (yp + yd + ALB_SOFFIT) * 0.5, c.z) + mx * 0.22, tx * (hb + 0.35), (yd + ALB_SOFFIT - yp) * 0.5, mx * 0.24)
	var poly := PackedVector3Array()
	for v: Vector2 in shaft:
		poly.append(o0 + tx * v.x + mx * v.y)
	var f := clampf((low - yp) * 0.45, 0.6, 2.75) / 2.75
	var w := (0.60 if big else 0.52) * lerpf(0.6, 1.0, f)
	pn.set_part(K_SLAB, 1.0, 0.25)
	var ped := PackedVector2Array()
	for v: Vector2 in [Vector2(1.0, 0.0), Vector2(1.0, 0.42), Vector2(0.92, 0.48), Vector2(0.55, 0.80), Vector2(0.50, 0.86), Vector2(0.50, 1.72), Vector2(0.56, 1.76), Vector2(0.70, 1.84),
			Vector2(0.70, 1.98), Vector2(0.55, 2.04), Vector2(0.25, 2.28), Vector2(0.10, 2.52), Vector2(0.0, 2.75)]:
		ped.append(Vector2(v.x * w, yp + v.y * f))
	_ring(pn, poly, ped, 0)
	var y0 := yp + 2.75 * f
	var g := clampf((low - y0) * 0.35, 0.25, 1.05)
	var yc := low - g
	pn.set_part(K_WALL, 1.0)
	_ring(pn, poly, PackedVector2Array([Vector2(0.0, y0), Vector2(0.0, yc)]), 0)
	pn.set_part(K_SLAB, 0.95, 0.25)
	_ring(pn, poly, PackedVector2Array([Vector2(0.0, yc), Vector2(0.05, yc + 0.02 * g), Vector2(0.07, yc + 0.06 * g), Vector2(0.05, yc + 0.11 * g), Vector2(0.02, yc + 0.13 * g), Vector2(0.03, yc + 0.42 * g),
		Vector2(0.10, yc + 0.62 * g), Vector2(0.24, yc + 0.77 * g), Vector2(0.29, yc + 0.79 * g), Vector2(0.31, low)]), 1)
	pn.set_part(K_SLAB, 0.8)
	_ring(pn, poly, PackedVector2Array([Vector2(0.0, low), Vector2(0.0, yd + ALB_SOFFIT)]), 0)
	# je Ansicht: Kragsteine über dem Kapitell, Spiegelquader im Postament
	var fp := BridgePen.at(far, c)
	fp.base_y = gnd
	fp.top_y = yd
	for k in poly.size() - 1:
		var a := poly[k]
		var L := a.distance_to(poly[k + 1])
		var ft := (poly[k + 1] - a) / L
		var fo := ft.cross(up)
		if fo.dot(a.lerp(poly[k + 1], 0.5) - o0) < 0.0:
			fo = -fo
		var back := k == 0 or k == poly.size() - 2          # Rückläufe: 0,3 m stecken in der Wand
		var from := 0.35 if k == 0 else 0.0
		var to := L - (0.35 if back and k > 0 else 0.0)
		var cnt := maxi(1, roundi((to - from) / 0.95))
		for j in cnt:
			_corbel(far, a + ft * lerpf(from, to, (float(j) + 0.5) / float(cnt)) + up * yd, ft, fo, ST_ALBERT)
		if f > 0.7 and not back:
			fp.set_part(K_SLAB, 1.0, 0.06)
			var m := 2 if L < 3.0 else 4
			var bw := (L - 0.1) / float(m)
			for j in m:
				var mid := a.lerp(poly[k + 1], 0.5) + fo * (0.5 * w) + ft * bw * (float(j) - float(m - 1) * 0.5) + up * (yp + 1.29 * f)
				_boss(fp, mid, ft * (bw * 0.5 - 0.06), up * 0.31 * f, fo, 0.06)
	if not big:
		_alb_scroll(fp, Vector3(c.x, yd + ALB_SOFFIT - 0.55, c.z) + mx * 1.55, tx, mx)
	elif absf(alb_st(c).x) < 5.0:
		_alb_scroll(fp, Vector3(c.x, low - 0.02, c.z) + mx * 3.6, tx, mx)
		_alb_medal(fp, Vector3(c.x, lerpf(y0, yc, 0.44), c.z) + mx * 3.6, tx, mx, alb_st(c).y > 0.0)


static func _boss(pn: BridgePen, mid: Vector3, ex: Vector3, ey: Vector3, o: Vector3, h: float) -> void:
	## flache Pyramide auf einer Ansicht
	var tip := mid + o * h
	var cr := [mid - ex - ey, mid + ex - ey, mid + ex + ey, mid - ex + ey]
	for e in 4:
		var a: Vector3 = cr[e]
		var b: Vector3 = cr[(e + 1) % 4]
		var nn := (b - a).cross(tip - a).normalized()
		if nn.dot(o) < 0.0:
			nn = -nn
		pn.tri(a, b, tip, nn, (b - a).normalized(), Vector2(0.2, 0.1), Vector2(0.2 + a.distance_to(b), 0.1), Vector2(0.4, 0.4))


# Umrisse der Marmorreliefs (Breite und Höhe in Metern, Mitte der Scheibe = 0)
const MED_KOPF := [Vector2(-0.13, -0.33), Vector2(0.05, -0.36), Vector2(0.13, -0.38), Vector2(0.06, -0.27), Vector2(0.05, -0.18), Vector2(0.12, -0.17), Vector2(0.18, -0.10), Vector2(0.19, -0.02),
	Vector2(0.17, 0.03), Vector2(0.21, 0.06), Vector2(0.17, 0.13), Vector2(0.17, 0.20), Vector2(0.12, 0.28), Vector2(0.02, 0.33), Vector2(-0.09, 0.31), Vector2(-0.17, 0.23), Vector2(-0.18, 0.11),
	Vector2(-0.13, 0.01), Vector2(-0.10, -0.08), Vector2(-0.11, -0.20), Vector2(-0.17, -0.28)]
const MED_SCHILD := [Vector2(0.0, -0.40), Vector2(0.09, -0.33), Vector2(0.24, -0.29), Vector2(0.27, -0.18), Vector2(0.33, -0.02), Vector2(0.33, 0.14), Vector2(0.24, 0.26), Vector2(0.10, 0.30),
	Vector2(0.0, 0.26), Vector2(-0.10, 0.30), Vector2(-0.24, 0.26), Vector2(-0.33, 0.14), Vector2(-0.33, -0.02), Vector2(-0.27, -0.18), Vector2(-0.24, -0.29), Vector2(-0.09, -0.33)]
const MED_LOEWE := [Vector2(-0.17, -0.27), Vector2(-0.10, -0.26), Vector2(-0.10, -0.17), Vector2(-0.05, -0.22), Vector2(-0.02, -0.17), Vector2(-0.06, -0.08), Vector2(-0.03, 0.02), Vector2(-0.02, 0.14),
	Vector2(-0.06, 0.21), Vector2(-0.14, 0.22), Vector2(-0.18, 0.17), Vector2(-0.13, 0.14), Vector2(-0.15, 0.09), Vector2(-0.24, 0.13), Vector2(-0.27, 0.09), Vector2(-0.17, 0.03), Vector2(-0.17, -0.02),
	Vector2(-0.27, 0.0), Vector2(-0.28, -0.05), Vector2(-0.18, -0.08), Vector2(-0.14, -0.14), Vector2(-0.24, -0.16), Vector2(-0.25, -0.21)]


static func _alb_medal(pn: BridgePen, p: Vector3, t: Vector3, o: Vector3, arms: bool) -> void:
	## Medaillon am Mittelpfeiler (1877, Marmor im Sandsteinkranz): oberstrom König Albert, unterstrom das Dresdner Wappen
	var up := Vector3.UP
	if t.cross(o).dot(up) > 0.0:
		t = -t                                                # t zeigt für den Betrachter nach rechts
	const N := 28
	const R := 0.47
	pn.set_part(K_SLAB, 1.0, 0.09)
	_relief(pn, p + o * 0.10, t, o, PackedVector2Array(range(N).map(func(k: int) -> Vector2: return Vector2.from_angle(TAU * k / N) * R)), 0.0, 1.0)
	if arms:
		_relief(pn, p + o * 0.10, t, o, PackedVector2Array(MED_SCHILD), 0.035, 0.94)
		_relief(pn, p + o * 0.135, t, o, PackedVector2Array(MED_LOEWE), 0.030, 0.90)
		for x: float in [0.09, 0.20]:
			pn.box(p + o * 0.14 + t * x - up * 0.02, t * 0.032, up * (0.27 - x * 0.35), o * 0.012)
	else:
		_relief(pn, p + o * 0.10, t, o, PackedVector2Array(MED_KOPF), 0.085, 0.80)
	# Kranz: innerer glatter Wulst, außen Blattkranz mit Früchten, unten Gehänge
	pn.set_part(K_SLAB, 0.9, 0.25)
	for q: Array in [[0.55, 0.095, 0.0], [0.71, 0.075, 0.022]]:
		const M := 6
		for k in N * 2:
			var c0 := Vector2.from_angle(TAU * k / (N * 2.0))
			var c1 := Vector2.from_angle(TAU * (k + 1) / (N * 2.0))
			var r0: float = q[1] + (float(q[2]) if k % 2 == 0 else 0.0)
			var r1: float = q[1] + (float(q[2]) if k % 2 == 1 else 0.0)
			for j in M:
				var a0 := PI * float(j) / M
				var a1 := PI * float(j + 1) / M
				var P: Array[Vector3] = []
				var Q: Array[Vector3] = []
				for e: Array in [[c0, r0, a0], [c1, r1, a0], [c1, r1, a1], [c0, r0, a1]]:
					var d: Vector3 = t * (e[0] as Vector2).x + up * (e[0] as Vector2).y
					var nn: Vector3 = d * cos(e[2]) + o * sin(e[2])
					Q.append(nn)
					P.append(p + d * float(q[0]) + nn * float(e[1]))
				var ct := (P[1] - P[0]).normalized()
				pn.quad_n(P[0], P[1], P[2], P[3], Q[0], Q[1], Q[2], Q[3], ct, Vector2(k * 0.05, a0 * 0.08), Vector2(k * 0.05 + 0.05, a0 * 0.08), Vector2(k * 0.05 + 0.05, a1 * 0.08), Vector2(k * 0.05, a1 * 0.08),
					pn.color, pn.color, pn.color, pn.color)
	for k in 11:
		# Gehänge aus Früchten und Laub, in der Mitte am dicksten
		var a := lerpf(-2.55, -0.59, float(k) / 10.0)
		var m := p + (t * cos(a) + up * sin(a)) * (0.80 + 0.10 * sin((a + 2.55) / 1.96 * PI)) + o * 0.05
		BridgeParts._ball(pn, m, 0.075 + 0.075 * sin((a + 2.55) / 1.96 * PI), 7, 5)
	for a: float in [0.0, PI * 0.25, PI * 0.5, PI * 0.75, PI]:
		BridgeParts._ball(pn, p + (t * cos(a) + up * sin(a)) * 0.80 + o * 0.06, 0.075, 7, 5)


static func _relief(pn: BridgePen, p: Vector3, t: Vector3, o: Vector3, out: PackedVector2Array, h: float, inner: float) -> void:
	## Flachrelief: Umriss um h erhaben, Rand schräg bis zum Anteil inner der Umrissgröße
	var up := Vector3.UP
	var mid := Vector2.ZERO
	for v in out:
		mid += v / float(out.size())
	var top := PackedVector2Array()
	for v in out:
		top.append(mid + (v - mid) * inner)
	if h > 0.0:
		for k in out.size():
			var j := (k + 1) % out.size()
			var a := p + t * out[k].x + up * out[k].y
			var b := p + t * out[j].x + up * out[j].y
			var c := p + t * top[j].x + up * top[j].y + o * h
			var d := p + t * top[k].x + up * top[k].y + o * h
			var nn := (b - a).cross(d - a).normalized()
			var e := (out[j] - out[k]).normalized()
			var flat := t * e.y - up * e.x                      # vom Umriss weg, je nach Drehsinn
			if Geometry2D.is_polygon_clockwise(out):
				flat = -flat
			if nn.dot(flat + o * 0.5) < 0.0:
				nn = -nn
			pn.quad(a, b, c, d, nn, (b - a).normalized(), out[k], out[j], top[j], top[k])
	var ix := Geometry2D.triangulate_polygon(top)
	for k in range(0, ix.size(), 3):
		var q := [top[ix[k]], top[ix[k + 1]], top[ix[k + 2]]]
		pn.tri(p + t * q[0].x + up * q[0].y + o * h, p + t * q[1].x + up * q[1].y + o * h, p + t * q[2].x + up * q[2].y + o * h, o, t, q[0], q[1], q[2])


static func _alb_scroll(pn: BridgePen, p: Vector3, t: Vector3, o: Vector3) -> void:
	## Alte Volutenkonsole von 1877 unter dem neuen Kragstein: p = Oberkante am Schaft
	const HW := 0.24
	var pts: Array[Vector2] = [Vector2(0.0, -1.22), Vector2(0.09, -1.20), Vector2(0.17, -1.12), Vector2(0.20, -1.00), Vector2(0.19, -0.86), Vector2(0.25, -0.70), Vector2(0.38, -0.58),
		Vector2(0.55, -0.52), Vector2(0.68, -0.44), Vector2(0.74, -0.32), Vector2(0.72, -0.20), Vector2(0.80, -0.17), Vector2(0.80, 0.0)]
	pn.set_part(K_SLAB, 0.85, 0.25)
	var up := Vector3.UP
	for k in pts.size() - 1:
		var a := p + o * pts[k].x + up * pts[k].y
		var b := p + o * pts[k + 1].x + up * pts[k + 1].y
		var e := pts[k + 1] - pts[k]
		var L := e.length()
		pn.quad(a - t * HW, a + t * HW, b + t * HW, b - t * HW, (o * e.y - up * e.x) / L, t, Vector2(0, pts[k].y), Vector2(HW * 2.0, pts[k].y), Vector2(HW * 2.0, pts[k].y + L), Vector2(0, pts[k].y + L))
		for sg: float in [-1.0, 1.0]:
			var w0 := p + t * HW * sg
			pn.tri(w0 + up * -0.2, a + t * HW * sg, b + t * HW * sg, t * sg, o, Vector2(0, -0.2), pts[k], pts[k + 1])


static func _drum(pens: Dictionary, c: Vector3, plan: Array, rc: float, tx: Vector3, mx: Vector3, prof: PackedVector2Array, kind: int, wet: float, base: float, extra: float) -> void:
	## Pfeilerunterbau: Grundriss plan (entlang, nach außen) mit Eckradius rc, bis zur Brückenmitte verlängert.
	## prof = (Zuschlag nach außen, absolute Höhe) von unten nach oben
	const RUN := 8.8
	var pn := BridgePen.at(pens, c)
	pn.set_part(kind, 1.0, extra, wet)
	pn.base_y = base
	pn.top_y = prof[prof.size() - 1].y + (0.9 if kind == K_SHAFT else 0.1)
	# Kernpunkte und Richtungen: an jeder Ecke ein Bogen zwischen den Nachbarnormalen
	var core := PackedVector2Array()
	var dir := PackedVector2Array()
	var m := plan.size()
	core.append((plan[0] as Vector2) + Vector2(rc, -RUN))
	dir.append(Vector2(-1, 0))
	for k in range(1, m - 1):
		var e0 := ((plan[k] as Vector2) - (plan[k - 1] as Vector2)).normalized()
		var e1 := ((plan[k + 1] as Vector2) - (plan[k] as Vector2)).normalized()
		var n0 := Vector2(-e0.y, e0.x)
		var n1 := Vector2(-e1.y, e1.x)
		var ce := (plan[k] as Vector2) - (n0 + n1) / (1.0 + n0.dot(n1)) * rc
		var ang := n0.angle_to(n1)
		var na := maxi(3, roundi(absf(ang) / 0.22))
		for j in na + 1:
			core.append(ce)
			dir.append(n0.rotated(ang * float(j) / float(na)))
	core.append((plan[m - 1] as Vector2) + Vector2(-rc, -RUN))
	dir.append(Vector2(1, 0))
	var u := PackedFloat32Array([0.0])
	for k in core.size() - 1:
		u.append(u[k] + (core[k] + dir[k] * rc).distance_to(core[k + 1] + dir[k + 1] * rc))
	var seg := PackedVector2Array()
	for j in prof.size() - 1:
		var e := prof[j + 1] - prof[j]
		seg.append(Vector2(e.y, -e.x).normalized())
	var b0 := Vector3(c.x, 0, c.z)
	var up := Vector3.UP
	var vv := 0.0
	for j in prof.size() - 1:
		var nl := seg[j]
		var nh := seg[j]
		if j > 0 and seg[j - 1].dot(seg[j]) > 0.62:
			nl = (seg[j - 1] + seg[j]).normalized()
		if j < seg.size() - 1 and seg[j + 1].dot(seg[j]) > 0.62:
			nh = (seg[j + 1] + seg[j]).normalized()
		var p := prof[j]
		var q := prof[j + 1]
		var dv := p.distance_to(q)
		var v0 := p.y if kind == K_SHAFT else vv
		var v1 := q.y if kind == K_SHAFT else vv + dv
		for k in core.size() - 1:
			var d0 := tx * dir[k].x + mx * dir[k].y
			var d1 := tx * dir[k + 1].x + mx * dir[k + 1].y
			var c0 := b0 + tx * core[k].x + mx * core[k].y
			var c1 := b0 + tx * core[k + 1].x + mx * core[k + 1].y
			var A := c0 + d0 * (rc + p.x) + up * p.y
			var B := c1 + d1 * (rc + p.x) + up * p.y
			if A.distance_squared_to(B) < 1e-6:
				continue
			pn.quad_n(A, B, c1 + d1 * (rc + q.x) + up * q.y, c0 + d0 * (rc + q.x) + up * q.y, d0 * nl.x + up * nl.y, d1 * nl.x + up * nl.y, d1 * nh.x + up * nh.y, d0 * nh.x + up * nh.y,
				(B - A).normalized(), Vector2(u[k], v0), Vector2(u[k + 1], v0), Vector2(u[k + 1], v1), Vector2(u[k], v1), pn.color, pn.color, pn.color, pn.color)
		vv += dv
	# oben schließen, wenn das Profil bis auf den Kern eingezogen ist
	var last := prof[prof.size() - 1]
	if last.x <= -rc + 0.01:
		for k in range(1, core.size() - 1):
			if core[k].distance_squared_to(core[k + 1]) > 1e-4:
				var q := [core[0], core[k], core[k + 1]]
				pn.tri(b0 + tx * q[0].x + mx * q[0].y + up * last.y, b0 + tx * q[1].x + mx * q[1].y + up * last.y, b0 + tx * q[2].x + mx * q[2].y + up * last.y, up, tx, q[0], q[1], q[2])


static func alb_path(p: Vector3, t: Vector3, o: Vector3) -> PackedVector3Array:
	## Außenlinie der Kanzelbrüstung
	var out := PackedVector3Array()
	for v: Vector2 in [Vector2(-4.3, -0.12), Vector2(-1.25, 2.70), Vector2(1.25, 2.70), Vector2(4.3, -0.12)]:
		out.append(p + t * v.x + o * v.y)
	return out


static func alb_balcony(pens: Dictionary, near: Dictionary, p: Vector3, t: Vector3, o: Vector3) -> void:
	## Große Kanzel der Albertbrücke: p = Plattenkante in Pfeilermitte, t = entlang, o = nach außen
	var poly := PackedVector3Array()
	for v: Vector2 in ALB_KANZEL:
		poly.append(p + t * v.x + o * v.y)
	var up := Vector3.UP
	var pn := BridgePen.at(pens, p)
	pn.top_y = p.y + 0.2
	pn.base_y = p.y - 30.0
	pn.set_part(K_SLAB, 1.0)
	_ring(pn, poly, PackedVector2Array([Vector2(0.10, ALB_SOFFIT - 0.02), Vector2(0.10, -0.02), Vector2(0.16, 0.01), Vector2(0.16, 0.16), Vector2(-0.02, 0.17)]), 2)
	# Stirnseite: geschlossene Brüstung mit Sockel, Abdeckung und gerahmtem Feld
	var path := alb_path(p, t, o)
	var sd := BridgePen.miter(path, 1.0)
	if sd[1].dot(o) < 0.0:
		for k in sd.size():
			sd[k] = -sd[k]
	pn.set_part(K_SLAB, 1.0, 0.06)
	pn.top_y = p.y + 1.25
	pn.sweep(path.slice(1, 3), sd.slice(1, 3), PackedVector2Array([Vector2(0.05, 0.14), Vector2(0.05, 0.40), Vector2(0.0, 0.46), Vector2(0.0, 1.02), Vector2(0.05, 1.07), Vector2(0.05, 1.18),
		Vector2(0.01, 1.22), Vector2(-0.27, 1.22), Vector2(-0.31, 1.18), Vector2(-0.31, 1.07), Vector2(-0.26, 1.02), Vector2(-0.26, 0.10)]), false, 0.0, 0.0)
	var fp := BridgePen.at(near, p)
	fp.base_y = p.y - 30.0
	fp.top_y = p.y + 1.2
	fp.set_part(K_SLAB, 1.0, 0.06)
	fp.box(p + o * 2.71 + up * 0.76, t * 0.72, up * 0.17, o * 0.025)
	for k: int in [0, 2]:
		# Schrägen: In der Mitte schwingt die Brüstung ein, an den Enden stehen Pfeiler
		var a := path[k]
		var b := path[k + 1]
		var ft := (b - a).normalized()
		var fo := ft.cross(up)
		if fo.dot(o) < 0.0:
			fo = -fo
		_alb_swoop(pn, (a + b) * 0.5, ft, fo, a.distance_to(b) * 0.5)
		var corner := b if k == 0 else a
		var ende := a if k == 0 else b
		var bis := (fo + o).normalized()
		pn.box(corner - bis * 0.13 + up * 0.72, up.cross(bis) * 0.24, up * 0.36, bis * 0.17, false)
		pn.box(ende + (p - ende).slide(up).slide(o).normalized() * 0.12 - o * 0.02 + up * 0.69, t * 0.22, up * 0.55, o * 0.24, false)
		# Schnecke am Fuß der Einschwingung
		for sg: float in [-1.0, 1.0]:
			_tube(fp, PackedVector3Array(range(9).map(func(j: int) -> Vector3:
				var w := TAU * 1.2 * j / 8.0
				var rr := lerpf(0.13, 0.03, j / 8.0)
				return (a + b) * 0.5 + ft * sg * (1.22 - cos(w) * rr) + up * (0.76 + sin(w) * rr) + fo * 0.005)), 0.022, 4)


static func _alb_swoop(pn: BridgePen, m: Vector3, t: Vector3, o: Vector3, half: float) -> void:
	## Brüstungsstück von -half bis half um m (Außenkante), das zur Mitte in Viertelkreisen auf ALB_DIP abfällt
	const R := 0.62
	const LOW := 0.45
	var up := Vector3.UP
	var line: Array[Vector2] = [Vector2(-half, 1.22), Vector2(-LOW - R, 1.22)]
	for k in range(1, 7):
		var a := PI * 0.5 * float(k) / 6.0
		line.append(Vector2(-LOW - R * cos(a), 1.22 - (1.22 - ALB_DIP) * sin(a)))
	for k in range(line.size() - 1, -1, -1):
		line.append(Vector2(-line[k].x, line[k].y))
	for k in line.size() - 1:
		var a := line[k]
		var b := line[k + 1]
		var L := a.distance_to(b)
		if L < 0.001:
			continue
		var nn := (up * (b.x - a.x) - t * (b.y - a.y)) / L
		for z: Array in [[0.0, 1.0, 0.0], [0.05, 1.0, 0.13], [-0.26, -1.0, 0.0], [-0.31, -1.0, 0.13]]:
			# Wand bis zur Krone, davor die 13 cm hohe Abdeckung
			var h0: float = 0.10 if z[2] == 0.0 else a.y - float(z[2])
			var h1: float = 0.10 if z[2] == 0.0 else b.y - float(z[2])
			var w := m + o * float(z[0])
			pn.quad(w + t * a.x + up * h0, w + t * b.x + up * h1, w + t * b.x + up * b.y, w + t * a.x + up * a.y, o * float(z[1]), t, Vector2(a.x, h0), Vector2(b.x, h1), Vector2(b.x, b.y), Vector2(a.x, a.y))
			if z[2] > 0.0:
				var bk := o * (-0.05 * float(z[1]))
				pn.quad(w + t * a.x + up * h0, w + t * b.x + up * h1, w + t * b.x + up * h1 + bk, w + t * a.x + up * h0 + bk, -nn, t, Vector2(a.x, 0.0), Vector2(b.x, 0.0), Vector2(b.x, 0.05), Vector2(a.x, 0.05))
		pn.quad(m + o * 0.05 + t * a.x + up * a.y, m + o * 0.05 + t * b.x + up * b.y, m - o * 0.31 + t * b.x + up * b.y, m - o * 0.31 + t * a.x + up * a.y, nn, t,
			Vector2(a.x, 0.0), Vector2(a.x + L, 0.0), Vector2(a.x + L, 0.36), Vector2(a.x, 0.36))
	pn.box(m + o * 0.005 + up * 0.27, t * half, up * 0.13, o * 0.045, false)


static func _torus_foot(gnd: float, top: float, rings: Array, inner: float, flat: float) -> PackedVector2Array:
	## Profil gestapelter Wülste: rings = [Anteil an der Höhe, Ausladung], flat = senkrechter Anteil je Ring
	var out := PackedVector2Array([Vector2(float(rings[0][1]) + 0.05, gnd - 1.0)])
	var y := gnd
	for i in rings.size():
		var h: float = (top - gnd) * float(rings[i][0])
		var x0: float = rings[i][1]
		var x1: float = rings[i + 1][1] if i + 1 < rings.size() else inner
		var bulge := maxf(x0 - x1, 0.1)
		if i > 0:
			# Einschnürung über der Lagerfuge
			out.append(Vector2(x0 - bulge * 0.18, y))
		out.append(Vector2(x0, y + h * maxf(flat, 0.3)))
		var yk := y + h * maxf(flat, 0.3)
		for k in [1, 2]:
			var a := PI * 0.5 * float(k) / 2.6
			out.append(Vector2(x1 + bulge * cos(a) - bulge * 0.05, yk + (y + h - yk) * sin(a)))
		y += h
		out.append(Vector2(x1 - 0.02, y))
	return out


static func _block(pn: BridgePen, c: Vector3, ax: Vector3, hy: float, az: Vector3) -> void:
	## Quader mit Höhen in Weltlage: Lagerfugen fluchten mit den Nachbarflächen (BridgePen.box zählt ab Bauteilmitte)
	var up := Vector3(0, hy, 0)
	for sg: float in [-1.0, 1.0]:
		for e in 2:
			var o := (ax if e == 0 else az) * sg
			var l := az if e == 0 else ax
			var a := c + o - l - up
			var b := c + o + l - up
			var L := l.length() * 2.0
			pn.quad(a, b, b + up * 2.0, a + up * 2.0, o.normalized(), l.normalized(), Vector2(0, a.y), Vector2(L, a.y), Vector2(L, a.y + hy * 2.0), Vector2(0, a.y + hy * 2.0))
		pn.quad(c - ax - az + up * sg, c + ax - az + up * sg, c + ax + az + up * sg, c - ax + az + up * sg, Vector3.UP * sg, ax.normalized(),
			Vector2(0, 0.1), Vector2(ax.length() * 2.0, 0.1), Vector2(ax.length() * 2.0, 0.1 + az.length() * 2.0), Vector2(0, 0.1 + az.length() * 2.0))


static func _round(pens: Dictionary, c: Vector3, r: float, tx: Vector3, mx: Vector3, prof: PackedVector2Array, run: float, kind: int, wet: float, base: float, extra: float, ns := 22) -> void:
	## Halbrunder Körper um c mit weichen Normalen im Profil. run > 0: gerade Verlängerung unter die Brücke.
	## prof = (Zuschlag zum Radius, absolute Höhe) von unten nach oben
	var pn := BridgePen.at(pens, c)
	pn.set_part(kind, 1.0, extra, wet)
	pn.base_y = base
	pn.top_y = prof[prof.size() - 1].y + (0.9 if kind == K_SHAFT else 0.1)
	# Normalen: flache Knicke gerundet, scharfe Kanten bleiben
	var seg := PackedVector2Array()
	for j in prof.size() - 1:
		var e := prof[j + 1] - prof[j]
		seg.append(Vector2(e.y, -e.x).normalized())
	var vv := 0.0
	for j in prof.size() - 1:
		var nl := seg[j]
		var nh := seg[j]
		if j > 0 and seg[j - 1].dot(seg[j]) > 0.62:
			nl = (seg[j - 1] + seg[j]).normalized()
		if j < seg.size() - 1 and seg[j + 1].dot(seg[j]) > 0.62:
			nh = (seg[j + 1] + seg[j]).normalized()
		var p := prof[j]
		var q := prof[j + 1]
		var dv := p.distance_to(q)
		if run <= 0.0:
			_back(pn, c, r, tx, mx, p, q)
		# Schäfte: UV.y ist die Höhe selbst, sonst verschöben vorstehende Bossen die Steinlagen
		var v0 := p.y if kind == K_SHAFT else vv
		var v1 := q.y if kind == K_SHAFT else vv + dv
		for k in range(-1 if run > 0.0 else 0, ns + (1 if run > 0.0 else 0)):
			var a0 := PI * clampf(float(k) / ns, 0.0, 1.0)
			var a1 := PI * clampf(float(k + 1) / ns, 0.0, 1.0)
			var d0 := tx * cos(a0) + mx * sin(a0)
			var d1 := tx * cos(a1) + mx * sin(a1)
			var s0 := Vector3.ZERO
			var s1 := Vector3.ZERO
			var u0 := r * a0
			var u1 := r * a1
			if k < 0:
				s0 = -mx * run
				u0 = -run
			elif k >= ns:
				s1 = -mx * run
				u1 = r * PI + run
			var b0 := Vector3(c.x, 0, c.z)
			var A := b0 + d0 * (r + p.x) + s0 + Vector3(0, p.y, 0)
			var B := b0 + d1 * (r + p.x) + s1 + Vector3(0, p.y, 0)
			var C := b0 + d1 * (r + q.x) + s1 + Vector3(0, q.y, 0)
			var D := b0 + d0 * (r + q.x) + s0 + Vector3(0, q.y, 0)
			var t := (B - A).normalized()
			if ns < 8:
				# eckiger Grundriss: ebene Flächen
				d0 = (d0 + d1).normalized()
				d1 = d0
			pn.quad_n(A, B, C, D, d0 * nl.x + Vector3.UP * nl.y, d1 * nl.x + Vector3.UP * nl.y, d1 * nh.x + Vector3.UP * nh.y, d0 * nh.x + Vector3.UP * nh.y, t,
				Vector2(u0, v0), Vector2(u1, v0), Vector2(u1, v1), Vector2(u0, v1), pn.color, pn.color, pn.color, pn.color)
		vv += dv


static func rail_rim(meshes: Array) -> Array:
	## Randlinie der Eisenbahnbrücke aus den Stirnflächen des Decks: je Stück [von, bis, Oberkante]
	var out: Array = []
	for bm in meshes:
		if String(bm.get("id", "")) != RAIL_DECK:
			continue
		var s: Array = bm.get("side", [])
		for i in range(0, s.size() - 8, 9):
			var a := Vector2(s[i], s[i + 2])
			var b := a
			var top := float(s[i + 1])
			for k in [3, 6]:
				var p := Vector2(s[i + k], s[i + k + 2])
				top = maxf(top, float(s[i + k + 1]))
				if p.distance_to(a) > b.distance_to(a):
					b = p
			if a.distance_to(b) > 0.02:
				out.append([a, b, top])
	return out


static func _rim_hit(rim: Array, p: Vector2, d: Vector2) -> Vector2:
	## nächster Schnitt des Strahls p + d·t mit der Randlinie: (t, Oberkante), ohne Treffer t = -1
	var best := Vector2(-1.0, 0.0)
	for r in rim:
		var a: Vector2 = r[0]
		var e: Vector2 = (r[1] as Vector2) - a
		var q := d.cross(e)
		if absf(q) < 1e-6:
			continue
		var t := (a - p).cross(e) / q
		var u := (a - p).cross(d) / q
		if t > 0.3 and u >= -0.01 and u <= 1.01 and (best.x < 0.0 or t < best.x):
			best = Vector2(t, r[2])
	return best


static func rail_girder(parent: Node3D, gr: Dictionary, rim: Array) -> Dictionary:
	## Der Kastenträger der Pipeline ist 18 m breit, die Platte 26 bis 32 m. Beim Bauwerk steht die Betonstirn dicht hinter
	## der Plattenkante: äußere Stege dorthin versetzen und unten den vortretenden Bogengurt ansetzen (Foto von 2006).
	var t: Array = gr.get("tris", [])
	if rim.is_empty() or String(gr.get("mat", "")) != "concrete":
		return gr
	for i in range(0, t.size(), 3):
		if style_at(Vector3(t[i], 0, t[i + 2])) != ST_MARIEN:
			return gr
	var quads := BridgePen.quads_of(t, gr.get("n", []))
	var sides := [{}, {}]                                     # je Brückenseite: Grundrisspunkt -> [Lage, Richtung, Weg]
	var webs: Array = []
	var ref := Vector2.ZERO
	for r: Array in quads:
		var nn := Vector2(r[4].x, r[4].z)
		if absf(r[4].y) > 0.5 or r[3] == null:
			continue
		var m: Vector3 = ((r[0] as Vector3) + (r[2] as Vector3)) * 0.5
		var o := _rim_hit(rim, Vector2(m.x, m.z), nn)
		var i := _rim_hit(rim, Vector2(m.x, m.z), -nn)
		if o.x < 0.0 or (i.x >= 0.0 and i.x < o.x):
			continue                                          # innerer Steg
		if ref == Vector2.ZERO:
			ref = nn
		var side := 0 if nn.dot(ref) > 0.0 else 1
		webs.append([r, nn])
		for k in 4:
			var v: Vector3 = r[k]
			var key := Vector2i(roundi(v.x * 50.0), roundi(v.z * 50.0))
			if not sides[side].has(key):
				var h := _rim_hit(rim, Vector2(v.x, v.z), nn)
				sides[side][key] = [Vector2(v.x, v.z), nn, clampf((h.x if h.x > 0.0 else o.x) - RAIL_SET, 0.0, 8.5)]
	# Versprünge der Kante (Kanzeln, Mastkonsolen) nicht mitmachen: benachbarte Werte begrenzen
	var move := {}
	var along := Vector2(-ref.y, ref.x)
	for sd: Dictionary in sides:
		var keys: Array = sd.keys()
		keys.sort_custom(func(a, b): return (sd[a][0] as Vector2).dot(along) < (sd[b][0] as Vector2).dot(along))
		for dir in 2:
			for k in range(1, keys.size()):
				var a: Array = sd[keys[k - 1]]
				var b: Array = sd[keys[k]]
				b[2] = minf(b[2], float(a[2]) + 0.10 * (a[0] as Vector2).distance_to(b[0]))
			keys.reverse()
		for k in keys:
			move[k] = (sd[k][1] as Vector2) * float(sd[k][2])
	var nt := t.duplicate()
	for i in range(0, nt.size(), 3):
		var mv: Vector2 = move.get(Vector2i(roundi(t[i] * 50.0), roundi(t[i + 2] * 50.0)), Vector2.ZERO)
		nt[i] = float(t[i]) + mv.x
		nt[i + 2] = float(t[i + 2]) + mv.y
	var pens := {}
	for w: Array in webs:
		var low: Array = []
		for k in 4:
			var v: Vector3 = w[0][k]
			var mv: Vector2 = move.get(Vector2i(roundi(v.x * 50.0), roundi(v.z * 50.0)), Vector2.ZERO)
			low.append(v + Vector3(mv.x, 0, mv.y))
		low.sort_custom(func(a, b): return a.y < b.y)
		var a: Vector3 = low[0]
		var b: Vector3 = low[1]
		var o := Vector3(w[1].x, 0, w[1].y).normalized()
		var tt := Vector3.UP.cross(o).normalized()
		var pn := BridgePen.at(pens, a)
		pn.set_part(BridgeParts.C_KAPPE, 1.0)
		pn.top_y = maxf(a.y, b.y) + 0.7
		pn.base_y = pn.top_y - 40.0
		var up := Vector3.UP
		var ua := a.dot(tt)
		var ub := b.dot(tt)
		pn.quad(a + o * 0.12 - up * 0.03, b + o * 0.12 - up * 0.03, b + o * 0.12 + up * 0.62, a + o * 0.12 + up * 0.62, o, tt, Vector2(ua, 0), Vector2(ub, 0), Vector2(ub, 0.65), Vector2(ua, 0.65))
		pn.quad(a + o * 0.12 + up * 0.62, b + o * 0.12 + up * 0.62, b + up * 0.67, a + up * 0.67, (up + o * 0.3).normalized(), tt, Vector2(ua, 0.65), Vector2(ub, 0.65), Vector2(ub, 0.77), Vector2(ua, 0.77))
		pn.quad(a - o * 0.3 - up * 0.03, b - o * 0.3 - up * 0.03, b + o * 0.12 - up * 0.03, a + o * 0.12 - up * 0.03, -up, tt, Vector2(ua, 0), Vector2(ub, 0), Vector2(ub, 0.42), Vector2(ua, 0.42))
	BridgePen.flush(pens, parent, BridgeParts.concrete(), 1800.0)
	var out := gr.duplicate()
	out["tris"] = nt
	return out


static func rail_piers(parent: Node3D, list: Array, rim: Array) -> PackedVector3Array:
	## Eisenbahn-Marienbrücke: Der Betonkasten von 2004 liegt auf den Sandsteinpfeilern von 1901. Rustikapfeiler mit
	## gestuftem Fuß laufen bis zur Plattenkante durch und tragen dort die Kanzeln: an den Uferpfeilern die alte Brüstung mit
	## Vase, auf den Strompfeilern helle Betonsockel für die Fahrleitungsmaste (Fotos 2006 und 2024).
	## Nimmt die zugehörigen Einträge aus der Pfeilerliste und liefert deren Kollisionsflächen.
	var faces := PackedVector3Array()
	var pens := {}
	var cpens := {}
	var far := {}
	var mine: Array = []
	for i in range(list.size() - 1, -1, -1):
		var pr: Array = list[i]
		if style_at(Vector3(pr[0], 0, pr[1])) == ST_MARIEN and float(pr[3]) >= 18.0:
			mine.append(pr)
			list.remove_at(i)
	mine.sort_custom(func(a, b): return float(a[0]) < float(b[0]))
	for i in mine.size():
		var pr: Array = mine[i]
		var historic := i == 0 or i == mine.size() - 1
		var c := Vector3(float(pr[0]), 0, float(pr[1]))
		var bs := Basis(Vector3.UP, float(pr[2]))
		var hw := float(pr[3]) * 0.5
		var deck := float(pr[4])
		var bot := float(pr[5])
		var r := 2.3
		var gnd := maxf(bot + 1.0, elbe_y(c.x, c.z))
		var wet := 1.0 if gnd - elbe_y(c.x, c.z) < 0.12 else 0.0
		var seat := deck - 4.42                                 # Unterkante der Voute über dem Pfeiler
		for sg: float in [-1.0, 1.0]:
			var o := bs * Vector3(sg, 0, 0)
			var t := bs * Vector3(0, 0, sg)
			var hit := _rim_hit(rim, Vector2(c.x, c.z), Vector2(o.x, o.z))
			var edge := clampf(hit.x, hw, hw + 8.0) if hit.x > 0.0 else hw + 1.0
			var yt := hit.y if hit.x > 0.0 else deck + 1.2        # Oberkante der Platte
			BridgeParts._box_faces(faces, c + o * edge * 0.5, o * edge * 0.5, t * r, bot, deck)
			# Grundriss: halbes Sechseck, Stirn knapp vor der Plattenkante
			var run := edge + 0.15 - r * 0.866
			var e := c + o * run
			var ft := gnd + 2.3
			_round(pens, e, r, t, o, _torus_foot(gnd, ft, [[0.42, 0.95], [0.32, 0.66], [0.26, 0.38]], 0.0, 0.5), run, K_SLAB, wet, gnd, 0.5)
			# glatte Pfeilerwand unter dem Kasten, davor der Kopf mit vorstehenden Bossen
			_round(pens, e, r - 0.14, t, o, PackedVector2Array([Vector2(0.0, ft - 0.15), Vector2(0.0, seat)]), run, K_SHAFT, wet, gnd, 0.0, 3)
			_round(pens, e, r, t, o, _bossed(ft - 0.15, seat, 0.085), 0.0, K_SHAFT, wet, gnd, 0.6, 3)
			_round(pens, e, r, t, o, PackedVector2Array([Vector2(0.0, seat), Vector2(-r, seat + 0.02)]), run, K_SLAB, 0.0, gnd, 0.5, 3)
			# Turm neben dem Kasten bis unter die Kanzel
			_round(pens, e, r, t, o, _bossed(seat, yt - 0.74, 0.085), 0.0, K_SHAFT, 0.0, gnd, 0.6, 3)
			for k in 3:
				var fo := t * cos(PI * (k + 0.5) / 3.0) + o * sin(PI * (k + 0.5) / 3.0)
				var fs := Vector3.UP.cross(fo).normalized()
				for q: float in ([-0.78, 0.0, 0.78] if k == 1 else [-0.62, 0.42]):
					_corbel(far, Vector3(e.x, yt - 0.30, e.z) + fo * r * 0.866 + fs * q, fs, fo, ST_MARIEN)
			# Kragplatte (Beton) und Kanzel darüber
			var kr := 3.0
			_round(cpens, e, kr, t, o, PackedVector2Array([Vector2(-0.75, yt - 0.76), Vector2(-0.42, yt - 0.70), Vector2(0.0, yt - 0.26), Vector2(0.0, yt + 0.04), Vector2(-kr, yt + 0.05)]), 0.0, BridgeParts.C_KAPPE, 0.0, gnd, 0.0, 3)
			if historic:
				_round(pens, e, kr - 0.1, t, o, PackedVector2Array([Vector2(0.04, yt + 0.04), Vector2(0.04, yt + 0.24), Vector2(-0.04, yt + 0.30), Vector2(-0.04, yt + 0.98), Vector2(0.06, yt + 1.03), Vector2(0.06, yt + 1.17),
					Vector2(-0.18, yt + 1.23), Vector2(-0.46, yt + 1.17), Vector2(-0.46, yt + 1.03), Vector2(-0.38, yt + 0.98), Vector2(-0.38, yt + 0.05)]), 0.0, K_SLAB, 0.0, gnd, 0.5, 3)
				_vase(pens, e + o * ((kr - 0.3) * 0.866), yt + 1.18, gnd)
				for k in 4:
					# Kugeln auf den Ecken der Brüstung
					var a := PI * k / 3.0
					_lathe(BridgePen.at(pens, e), e + (t * cos(a) + o * sin(a)) * (kr - 0.32) + Vector3(0, yt + 1.2, 0),
						PackedVector2Array([Vector2(0.17, 0.0), Vector2(0.12, 0.07), Vector2(0.21, 0.17), Vector2(0.24, 0.29), Vector2(0.19, 0.42), Vector2(0.09, 0.5), Vector2(0.0, 0.52)]), 12)
			else:
				_round(cpens, e, kr - 0.35, t, o, PackedVector2Array([Vector2(0.0, yt + 0.04), Vector2(0.0, yt + 0.98), Vector2(0.13, yt + 1.02), Vector2(0.13, yt + 1.20), Vector2(-(kr - 0.35), yt + 1.24)]), 0.0, BridgeParts.C_KAPPE, 0.0, gnd, 0.0, 3)
	BridgePen.flush(pens, parent, material(), 2200.0)
	BridgePen.flush(cpens, parent, BridgeParts.concrete(), 2200.0)
	BridgePen.flush(far, parent, material(), 700.0)
	return faces


static func _bossed(y0: float, y1: float, depth: float) -> PackedVector2Array:
	## Schaftprofil mit vorstehenden Bossen je Steinlage. Die Lagen liegen auf denselben Höhen wie im Shader (Bauart 5 in
	## shaders/bridge_stone.gdshader: 58, 66, 54, 62 cm), damit Fuge und Rücksprung zusammenfallen.
	const H := [0.58, 0.66, 0.54, 0.62]
	var out := PackedVector2Array([Vector2(0.0, y0)])
	var y := floorf(y0 / 2.4) * 2.4
	var k := 0
	while y < y1:
		var h: float = H[k % 4]
		var lo := y + 0.03
		var hi := y + h - 0.03
		if lo > y0 + 0.02 and hi < y1 - 0.02:
			for q: Vector2 in [Vector2(0.0, lo), Vector2(0.62, lo + 0.03), Vector2(0.92, lo + 0.10), Vector2(1.0, lo + 0.20), Vector2(1.0, hi - 0.20), Vector2(0.92, hi - 0.10), Vector2(0.62, hi - 0.03), Vector2(0.0, hi)]:
				out.append(Vector2(q.x * depth, q.y))
		y += h
		k += 1
	out.append(Vector2(0.0, y1))
	return out


static func _vase(pens: Dictionary, p: Vector3, y: float, gnd: float) -> void:
	## Sandsteinvase auf Postament (Kanzeln der Eisenbahnbrücke), rund 1,9 m hoch
	var pn := BridgePen.at(pens, p)
	pn.set_part(K_SLAB, 1.0, 0.5)
	pn.base_y = gnd
	pn.top_y = y + 2.0
	_lathe(pn, Vector3(p.x, y, p.z), PackedVector2Array([Vector2(0.46, -0.1), Vector2(0.46, 0.34), Vector2(0.52, 0.38), Vector2(0.52, 0.46), Vector2(0.30, 0.52), Vector2(0.20, 0.62), Vector2(0.17, 0.72), Vector2(0.28, 0.80),
		Vector2(0.42, 0.95), Vector2(0.50, 1.14), Vector2(0.48, 1.30), Vector2(0.36, 1.40), Vector2(0.34, 1.46), Vector2(0.44, 1.52), Vector2(0.42, 1.58), Vector2(0.22, 1.68), Vector2(0.10, 1.78), Vector2(0.13, 1.86), Vector2(0.0, 1.96)]), 16)


static func _lathe(pn: BridgePen, c: Vector3, prof: PackedVector2Array, ns: int, faceted := false) -> void:
	## Drehkörper um die Senkrechte durch c, prof = (Radius, Höhe) von unten nach oben. Flache Knicke des Profils werden
	## weich schattiert, scharfe Kanten bleiben. faceted: ebene Seiten (Achteckschaft)
	var m := prof.size() - 1
	var dirs := PackedVector2Array()
	for j in m:
		dirs.append((prof[j + 1] - prof[j]).normalized())
	for j in m:
		var p := prof[j]
		var q := prof[j + 1]
		var e0 := dirs[j]
		var e1 := dirs[j]
		if j > 0 and dirs[j - 1].dot(dirs[j]) > 0.5:
			e0 = (dirs[j - 1] + dirs[j]).normalized()
		if j < m - 1 and dirs[j + 1].dot(dirs[j]) > 0.5:
			e1 = (dirs[j + 1] + dirs[j]).normalized()
		for k in ns:
			var a0 := TAU * k / ns
			var a1 := TAU * (k + 1) / ns
			var d0 := Vector3(cos(a0), 0, sin(a0))
			var d1 := Vector3(cos(a1), 0, sin(a1))
			var s0 := d0
			var s1 := d1
			if faceted:
				s0 = (d0 + d1).normalized()
				s1 = s0
			var u := 0.4 * TAU / ns
			pn.quad_n(c + d0 * p.x + Vector3(0, p.y, 0), c + d1 * p.x + Vector3(0, p.y, 0), c + d1 * q.x + Vector3(0, q.y, 0), c + d0 * q.x + Vector3(0, q.y, 0),
				s0 * e0.y - Vector3.UP * e0.x, s1 * e0.y - Vector3.UP * e0.x, s1 * e1.y - Vector3.UP * e1.x, s0 * e1.y - Vector3.UP * e1.x,
				Vector3.UP.cross(d0).normalized() * -1.0, Vector2(u * k, p.y), Vector2(u * (k + 1), p.y), Vector2(u * (k + 1), q.y), Vector2(u * k, q.y), pn.color, pn.color, pn.color, pn.color)


static func _back(pn: BridgePen, c: Vector3, r: float, tx: Vector3, mx: Vector3, p: Vector2, q: Vector2) -> void:
	## Rückseite eines Halbzylinders in der Wandebene: Vorlagen sind breiter als der Pfeiler, durch den Bogen gesehen
	## fehlte sonst die Hälfte und es blieb ein schmaler Streifen wie ein Pfosten stehen
	var b0 := Vector3(c.x, 0, c.z)
	var w0 := maxf(r + p.x, 0.0)
	var w1 := maxf(r + q.x, 0.0)
	pn.quad(b0 - tx * w0 + Vector3(0, p.y, 0), b0 + tx * w0 + Vector3(0, p.y, 0), b0 + tx * w1 + Vector3(0, q.y, 0), b0 - tx * w1 + Vector3(0, q.y, 0),
		-mx, tx, Vector2(-w0, p.y), Vector2(w0, p.y), Vector2(w1, q.y), Vector2(-w1, q.y))


static func _is_shell(q: Array, i: int) -> bool:
	for k in 12:
		var r: Array = q[i + k]
		if r[3] == null or absf(r[4].y) > 0.1:
			return false
		if k > 0:
			if (q[i + k - 1][1] as Vector3).distance_to(r[0]) > 0.02:
				return false
			var d: float = (q[i + k - 1][4] as Vector3).dot(r[4])
			if d < 0.94 or d > 0.985:          # 15° je Feld
				return false
	return true


static func _is_ring(q: Array, i: int, c: Vector3) -> bool:
	for k in [0, 11]:
		var r: Array = q[i + k]
		if r[3] == null or Vector2(r[0].x - c.x, r[0].z - c.z).length() > 7.0:
			return false
	return true


static func _half_tube(pens: Dictionary, c: Vector3, sh: Dictionary, prof: PackedVector2Array, kind: int, wet: float, base: float, _s: bool) -> void:
	## Halbzylinder um c: prof = (Zuschlag zum Radius, absolute Höhe) von unten nach oben
	var pn := BridgePen.at(pens, c)
	var r: float = sh["r"]
	var tx: Vector3 = sh["t"]
	var mx: Vector3 = sh["m"]
	const NS := 28
	pn.set_part(kind, 1.0, 0.0, wet)
	pn.base_y = base
	pn.top_y = maxf(prof[prof.size() - 1].y, base) + (0.9 if kind == K_SHAFT else 0.1)
	for j in prof.size() - 1:
		var p := prof[j]
		var e := prof[j + 1] - p
		var n2 := Vector2(e.y, -e.x).normalized()
		var vv := p.y if absf(e.y) > absf(e.x) else 0.05
		_back(pn, c, r, tx, mx, p, prof[j + 1])
		for k in NS:
			var a0 := PI * float(k) / float(NS)
			var a1 := PI * float(k + 1) / float(NS)
			var d0 := tx * cos(a0) + mx * sin(a0)
			var d1 := tx * cos(a1) + mx * sin(a1)
			var A := Vector3(c.x, p.y, c.z) + d0 * (r + p.x)
			var B := Vector3(c.x, p.y, c.z) + d1 * (r + p.x)
			var C := Vector3(c.x, prof[j + 1].y, c.z) + d1 * (r + prof[j + 1].x)
			var D := Vector3(c.x, prof[j + 1].y, c.z) + d0 * (r + prof[j + 1].x)
			var n0 := (d0 * n2.x + Vector3.UP * n2.y).normalized()
			var n1 := (d1 * n2.x + Vector3.UP * n2.y).normalized()
			var u0 := r * a0
			var u1 := r * a1
			var dv := e.length()
			pn.quad_n(A, B, C, D, n0, n1, n1, n0, (d1 - d0).normalized(), Vector2(u0, vv), Vector2(u1, vv), Vector2(u1, vv + dv), Vector2(u0, vv + dv),
				pn.color, pn.color, pn.color, pn.color)


static func _noses(q: Array, used: PackedByteArray, tops: Dictionary, pens: Dictionary, far: Dictionary) -> void:
	## Spitze Vorköpfe (Eisbrecher): zwei Wandflächen und ein schräges Dreieck. Neu: spitzbogiger Grundriss mit
	## Kopfband und steiler Abdeckung aus Quadern.
	for i in range(2, q.size()):
		if used[i] == 1 or q[i][3] != null:
			continue
		var l: Vector3 = q[i][0]
		var tip: Vector3 = q[i][1]
		var rr: Vector3 = q[i][2]
		var w0: Array = q[i - 2]
		var w1: Array = q[i - 1]
		if used[i - 2] == 1 or used[i - 1] == 1 or w0[3] == null or w1[3] == null:
			continue
		if Vector2(w0[0].x - l.x, w0[0].z - l.z).length() > 0.05 or Vector2(w1[1].x - rr.x, w1[1].z - rr.z).length() > 0.05:
			continue
		used[i] = 1
		used[i - 1] = 1
		used[i - 2] = 1
		var gnd: float = (w0[0] as Vector3).y + 1.0
		var ytop := l.y
		var c := (l + rr) * 0.5
		var pn := BridgePen.at(pens, c)
		var wet := 1.0 if absf(gnd - elbe_y(c.x, c.z)) < 0.12 else 0.0
		var o := Vector3(tip.x - c.x, 0, tip.z - c.z)
		var dn := o.length()
		o /= maxf(dn, 0.01)
		var tl := Vector3(rr.x - l.x, 0, rr.z - l.z)
		var hw := tl.length() * 0.5
		tl /= maxf(hw * 2.0, 0.01)
		if style_at(c) == ST_ALBERT:
			_half_column(pens, far, tops, c, tl, o, gnd, ytop, wet)
			continue
		# Spitzbogen im Grundriss
		var plan := PackedVector3Array()
		const M := 8
		for k in M * 2 + 1:
			var f := float(k) / float(M * 2)              # 0 links … 1 rechts
			var x := lerpf(-1.0, 1.0, f)
			var y := 1.0 - pow(absf(x), 1.7)
			plan.append(tl * hw * x + o * dn * y)
		var c0 := Vector3(c.x, 0, c.z)
		var prof := [[1.05, gnd - 1.0], [1.0, ytop - 0.32], [1.05, ytop - 0.32], [1.05, ytop - 0.06]]
		pn.base_y = gnd
		pn.top_y = ytop + 0.8
		for j in prof.size() - 1:
			pn.set_part(K_SHAFT if j == 0 else K_SLAB, 1.0, 0.0, wet)
			var u := 0.0
			for k in M * 2:
				var p0 := plan[k]
				var p1 := plan[k + 1]
				var du := p0.distance_to(p1)
				var t := (p1 - p0) / maxf(du, 0.001)
				var nn := t.cross(Vector3.UP)
				if nn.dot(o) < 0.0:
					nn = -nn
				var A := c0 + p0 * float(prof[j][0]) + Vector3(0, prof[j][1], 0)
				var B := c0 + p1 * float(prof[j][0]) + Vector3(0, prof[j][1], 0)
				var C := c0 + p1 * float(prof[j + 1][0]) + Vector3(0, prof[j + 1][1], 0)
				var D := c0 + p0 * float(prof[j + 1][0]) + Vector3(0, prof[j + 1][1], 0)
				if j == 1:
					nn = Vector3.DOWN
				pn.quad(A, B, C, D, nn, t, Vector2(u, prof[j][1]), Vector2(u + du, prof[j][1]), Vector2(u + du, float(prof[j + 1][1]) + 0.03), Vector2(u, float(prof[j + 1][1]) + 0.03))
				u += du
		# Abdeckung: zur Wand ansteigend
		pn.set_part(K_SLAB, 1.0, 0.0, 0.0)
		var apex := c0 + Vector3(0, ytop + minf(dn * 0.75, 1.5), 0)
		var u2 := 0.0
		for k in M * 2:
			var A := c0 + plan[k] * 1.05 + Vector3(0, ytop - 0.06, 0)
			var B := c0 + plan[k + 1] * 1.05 + Vector3(0, ytop - 0.06, 0)
			var nn := (B - A).cross(apex - A).normalized()
			if nn.y < 0.0:
				nn = -nn
			var du := A.distance_to(B)
			pn.tri(A, B, apex, nn, (B - A).normalized(), Vector2(u2, 0), Vector2(u2 + du, 0), Vector2(u2 + du * 0.5, A.distance_to(apex)))
			u2 += du


static func _half_column(pens: Dictionary, far: Dictionary, tops: Dictionary, c: Vector3, tl: Vector3, o: Vector3, gnd: float, ytop: float, wet: float) -> void:
	## Flutpfeiler der Albertbrücke: Deckhöhe an der Gesimslinie suchen
	var yd := -1e9
	for dx in range(-4, 5):
		for dz in range(-4, 5):
			yd = maxf(yd, tops.get(Vector2i(roundi(c.x) + dx, roundi(c.z) + dz), -1e9))
	_alb_pier(pens, far, c, tl, o, gnd, ytop, yd, wet, false)


static func _walls(q: Array, used: PackedByteArray, bases: Array, _tops: Dictionary, pens: Dictionary) -> void:
	## übrige Flächen: Pfeilerwände zwischen den Bögen, Pfeilerstirnen in den Öffnungen, Wangen
	for i in q.size():
		if used[i] == 1:
			continue
		var r: Array = q[i]
		var a: Vector3 = r[0]
		var pn := BridgePen.at(pens, a)
		var bs := _base_of(bases, a)
		var hi := a.y
		for k in 4:
			if r[k] != null:
				hi = maxf(hi, (r[k] as Vector3).y)
		pn.base_y = bs[0].y
		pn.top_y = hi + 0.85
		var nn: Vector3 = r[4]
		pn.set_part(K_FLOOR if nn.y > 0.6 else K_WALL, 1.0, 0.0, 1.0 if bs[1] else 0.0)
		_generic(pn, r)


# --- Brüstungen -------------------------------------------------------------------------------------------

static func _rounder(line: PackedVector3Array) -> PackedVector3Array:
	## Bogenstücke mit doppelt so vielen Punkten: Die Halbkreise der Kartendaten haben sichtbare Ecken
	var out := PackedVector3Array()
	var n := line.size()
	for i in n - 1:
		var a := line[i]
		var b := line[i + 1]
		out.append(a)
		var d := (b - a).normalized()
		var bend := maxf(d.angle_to(a - line[i - 1]) if i > 0 else 0.0, d.angle_to(line[i + 2] - b) if i < n - 2 else 0.0)
		if bend < 0.08 or bend > 0.6 or a.distance_to(b) > 2.0:
			continue
		if i > 0 and i < n - 2:
			out.append((9.0 * (a + b) - line[i - 1] - line[i + 2]) / 16.0)
		elif i < n - 2:
			out.append((3.0 * a + 6.0 * b - line[i + 2]) / 8.0)
		elif i > 0:
			out.append((3.0 * b + 6.0 * a - line[i - 1]) / 8.0)
	out.append(line[n - 1])
	return out


## Kleine Brücken aus Granit und Bruchstein (Fotos, Belege in docs/bruecken_stadt.md): [x, z, Umkreis, Höhe der Mauer, Rohrhandlauf
## darüber]. Dieselben Lagen stehen als RUBBLE in shaders/bridge_stone.gdshader, dort wechseln Stein und Fugenbild
const RUBBLE := [
	[6843.0, -5078.0, 16.0, 0.55, true],         # Kuhschwanzbrücke, Dresdner Heide
	[8188.0, -12320.0, 16.0, 1.0, false],        # Lausaer Straße, Grünberg
	[11372.0, -10075.0, 16.0, 0.45, false],      # Brücke zur Grundmühle, Seifersdorfer Tal
]


static func _rubble(p: Vector3) -> Array:
	for e: Array in RUBBLE:
		if Vector2(p.x - float(e[0]), p.z - float(e[1])).length() < float(e[2]):
			return e
	return []


static func parapet_height(r: Array) -> float:
	## Höhe der massiven Brüstung über einem Geländerstück der Kartendaten, auch für die Kollision
	var low := _rubble(Vector3((float(r[0]) + float(r[2])) * 0.5, r[4], (float(r[1]) + float(r[3])) * 0.5))
	return 1.05 if low.is_empty() else float(low[3])


static func _rubble_wall(line: PackedVector3Array, low: Array, pens: Dictionary, tubes: Dictionary) -> void:
	## Mauer ohne Sockel und Gesims, obenauf Decksteine in derselben Flucht. Der Fuß reicht unter den Rand des Decks
	const UP := Vector3.UP
	var h: float = low[3]
	var side := BridgePen.miter(line, 1.0)
	var prof := PackedVector2Array([Vector2(0.21, -0.45), Vector2(0.20, h - 0.05), Vector2(0.16, h), Vector2(-0.16, h), Vector2(-0.20, h - 0.05), Vector2(-0.21, -0.45)])
	var ring := PackedVector2Array()
	for k in 8:
		ring.append(Vector2.from_angle(TAU * float(k) / 8.0 - PI * 0.5) * 0.024 + Vector2(0.0, h + 0.36))
	var s := 0.0
	var acc := 1.9
	for k in line.size() - 1:
		var two := PackedVector3Array([line[k], line[k + 1]])
		var sdv := PackedVector3Array([side[k], side[k + 1]])
		var L := line[k].distance_to(line[k + 1])
		var pn := BridgePen.at(pens, line[k])
		pn.top_y = maxf(line[k].y, line[k + 1].y) + h
		pn.base_y = pn.top_y - 40.0
		pn.set_part(K_WALL, 1.0)
		pn.sweep(two, sdv, prof, false, s, 0.0)
		if low[4] and L > 0.02:
			var pt := BridgePen.at(tubes, line[k])
			pt.top_y = pn.top_y + 0.4
			pt.base_y = pn.top_y
			pt.set_part(BridgeParts.S_RAIL, 1.0, 0.05)
			pt.sweep(two, sdv, ring, true, s, 0.0, true)
			var t := (line[k + 1] - line[k]) / L
			var o := t.cross(UP).normalized()
			while acc < L:
				pt.box(line[k] + t * acc + UP * (h + 0.155), t * 0.02, UP * 0.205, o * 0.02)
				acc += 1.9
			acc -= L
		s += L
	for e in [0, line.size() - 1]:                       # Stirnen
		var t := (line[1] - line[0]) if e == 0 else (line[e] - line[e - 1])
		t = Vector3(t.x, 0, t.z).normalized() * (-1.0 if e == 0 else 1.0)
		var o := side[e].normalized()
		var p := line[e]
		var pn := BridgePen.at(pens, p)
		pn.top_y = p.y + h
		pn.base_y = pn.top_y - 40.0
		pn.set_part(K_WALL, 1.0)
		if low[4]:                                      # am Ende biegt das Rohr zur Mauer hinab und verschließt den Handlauf
			var pt := BridgePen.at(tubes, p)
			pt.set_part(BridgeParts.S_RAIL, 1.0, 0.05)
			pt.box(p - t * 0.02 + UP * (h + 0.19), t * 0.026, UP * 0.20, o * 0.026)
		for k in 2:
			var q := prof[k]
			var r := prof[k + 1]
			pn.quad(p - o * q.x + UP * q.y, p + o * q.x + UP * q.y, p + o * r.x + UP * r.y, p - o * r.x + UP * r.y, t, o, Vector2(0.21 - q.x, q.y), Vector2(0.21 + q.x, q.y), Vector2(0.21 + r.x, r.y), Vector2(0.21 - r.x, r.y))


static func parapets(parent: Node3D, rails: Array, h: float) -> void:
	## Sandsteinbrüstung: Sockel, Brüstungskörper mit zurückliegendem Spiegel, überstehende Abdeckplatte mit
	## Wasserschräge. rails: [ax, az, bx, bz, y, …]
	var segs: Array = []
	for r in rails:
		var a := Vector3(r[0], r[4], r[1])
		var b := Vector3(r[2], r[8] if r.size() > 8 else r[4], r[3])      # achter Wert: Höhe am Ende, wenn der Weg steigt
		if a.distance_to(b) >= 0.3:
			segs.append([a, b])
	var pens := {}
	var posts := aug_posts()
	var stands := {}                       # Seite/Nummer -> Standort eines Kandelabers
	var masts := {}
	var tubes := {}
	for line: PackedVector3Array in BridgePen.chains(segs):
		var low := _rubble(line[line.size() / 2])
		if not low.is_empty():
			_rubble_wall(line, low, pens, tubes)
			continue
		var mar := style_at(line[line.size() / 2]) == ST_MARIEN
		if mar:
			line = _rounder(line)
		var side := BridgePen.miter(line, 1.0)
		var th := 0.17
		var body := PackedVector2Array()
		var outer := [Vector2(th + 0.08, -0.22), Vector2(th + 0.08, 0.16), Vector2(th + 0.01, 0.20), Vector2(th, h - 0.17)]
		if mar:
			# Rahmen mit vertieften Feldern zwischen den Pfosten (Foto vom 4. September 2025)
			outer = [Vector2(th + 0.08, -0.22), Vector2(th + 0.08, 0.14), Vector2(th + 0.03, 0.17), Vector2(th + 0.03, 0.31), Vector2(th - 0.03, 0.33), Vector2(th - 0.03, h - 0.33), Vector2(th + 0.03, h - 0.31), Vector2(th + 0.03, h - 0.17)]
		var cap := [Vector2(th, h - 0.17), Vector2(th + 0.08, h - 0.13), Vector2(th + 0.08, h - 0.035), Vector2(th + 0.05, h - 0.01), Vector2(0.0, h + 0.015)]
		for p in outer:
			body.append(p)
		var inner := PackedVector2Array()
		for k in range(outer.size() - 1, -1, -1):
			inner.append(Vector2(-outer[k].x, outer[k].y))
		var capf := PackedVector2Array()
		for p in cap:
			capf.append(p)
		for k in range(cap.size() - 2, -1, -1):
			capf.append(Vector2(-cap[k].x, cap[k].y))
		var s := 0.0
		var aug := style_at(line[line.size() / 2]) == ST_AUGUSTUS
		var next := 1.2
		for k in line.size() - 1:
			var two := PackedVector3Array([line[k], line[k + 1]])
			var sdv := PackedVector3Array([side[k], side[k + 1]])
			var pn := BridgePen.at(pens, line[k])
			pn.top_y = maxf(line[k].y, line[k + 1].y) + h
			pn.base_y = minf(line[k].y, line[k + 1].y)
			pn.set_part(K_WALL, 1.0, 0.3)
			pn.sweep(two, sdv, body, false, s, 0.0)
			pn.sweep(two, sdv, inner, false, s, 0.0)
			pn.set_part(K_SLAB, 1.0)
			pn.sweep(two, sdv, capf, false, s, 0.0)
			var seg_len := line[k].distance_to(line[k + 1])
			if aug:
				# Lisenen gliedern die Brüstung der Augustusbrücke alle 2,9 m
				var dv := (line[k + 1] - line[k]) / seg_len
				var oo := side[k].normalized()
				var u0 := aug_st(line[k])
				var u1 := aug_st(line[k + 1])
				while next < s + seg_len:
					var pp := line[k] + dv * (next - s)
					var u := aug_st(pp).x
					pn.set_part(K_WALL, 1.0, 0.38)
					var free := true                                 # nicht neben ein Postament
					for e in posts:
						free = free and absf(e.x - u) >= 0.72
					if free:
						_block(pn, pp + Vector3(0, h * 0.5 - 0.06, 0), dv * 0.26, h * 0.5 - 0.09, oo * (th + 0.055))
					next += 2.9
				for i in posts.size():
					var f := (posts[i].x - u0.x) / (u1.x - u0.x) if absf(u1.x - u0.x) > 0.01 else -1.0
					var key := Vector2i(signi(roundi(u0.y)), i)
					if f < 0.0 or f > 1.0 or absf(u0.y) > 10.8 or stands.has(key) or masts.has(key):
						continue
					# Postament: breiter als die Lisene, eigene Platte. Die Glocken hängen längs zur Brücke.
					var pp := line[k].lerp(line[k + 1], f)
					(masts if posts[i].y > 0.0 else stands)[key] = Transform3D(Basis(Vector3.UP.cross(dv).normalized(), Vector3.UP, dv.slide(Vector3.UP).normalized()), pp + Vector3(0, h + 0.13, 0))
					pn.set_part(K_WALL, 1.0, 0.38)
					_block(pn, pp + Vector3(0, h * 0.5 - 0.02, 0), dv * 0.36, h * 0.5 + 0.02, oo * (th + 0.13))
					pn.set_part(K_SLAB, 1.0)
					pn.box(pp + Vector3(0, h + 0.065, 0), dv * 0.42, Vector3(0, 0.065, 0), oo * (th + 0.19), false)
			s += seg_len
		if mar:
			# Pfosten teilen die Brüstung der Kanzel in drei Felder
			var n := maxi(roundi(s / 2.5), 1)
			var run := 0.0
			var m := 1
			for k in line.size() - 1:
				var L := line[k].distance_to(line[k + 1])
				while m < n and s * float(m) / float(n) < run + L:
					var dv := (line[k + 1] - line[k]) / L
					var pp := line[k] + dv * (s * float(m) / float(n) - run)
					var oo := Vector3.UP.cross(dv).normalized()
					var pn := BridgePen.at(pens, pp)
					pn.top_y = pp.y + h
					pn.base_y = pp.y
					pn.set_part(K_WALL, 1.0, 0.3)
					_block(pn, pp + Vector3(0, h * 0.5 - 0.01, 0), dv * 0.21, h * 0.5 - 0.15, oo * (th + 0.065))
					pn.set_part(K_SLAB, 1.0)
					pn.box(pp + Vector3(0, h - 0.07, 0), dv * 0.25, Vector3(0, 0.095, 0), oo * (th + 0.12))
					m += 1
				run += L
		# Stirnen an den Enden
		for e in [0, line.size() - 1]:
			var p := line[e]
			var dirv := (line[1] - line[0]) if e == 0 else (line[e] - line[e - 1])
			dirv = Vector3(dirv.x, 0, dirv.z).normalized() * (-1.0 if e == 0 else 1.0)
			var o := side[e].normalized()
			var pn := BridgePen.at(pens, p)
			pn.set_part(K_SLAB, 1.0)
			pn.top_y = p.y + h
			pn.base_y = p.y
			# Endpfosten: kräftiger als die Brüstung, mit eigener Platte
			var c := p - dirv * 0.18
			pn.box(c + Vector3(0, h * 0.5 + 0.02, 0), dirv * 0.24, Vector3(0, h * 0.5 + 0.02, 0), o * (th + 0.07), false)
			pn.box(c + Vector3(0, h + 0.10, 0), dirv * 0.29, Vector3(0, 0.06, 0), o * (th + 0.12))
	BridgePen.flush(pens, parent, material(), 900.0)
	if not tubes.is_empty():
		BridgePen.flush(tubes, parent, BridgeParts.steel(Color("#8f9393")), 260.0)
	if not stands.is_empty():
		_candelabra(parent, stands.values())
	if not masts.is_empty():
		BridgeMasts.augustus(parent, masts)


static func aug_posts() -> PackedVector2Array:
	## Lagen auf der Achse, y = 1 für einen Mast
	var out := PackedVector2Array()
	for e: Array in AUG_CROWNS:
		out.append(Vector2(e[0], 1.0 if float(e[1]) > 0.0 else 0.0))
		if float(e[1]) > 0.0:
			out.append(Vector2(float(e[0]) - float(e[1]), 0.0))
			out.append(Vector2(float(e[0]) + float(e[1]), 0.0))
	return out


static var _cand: Array = []
static var _cand_lock := Mutex.new()


static func _candelabra(parent: Node3D, stands: Array) -> void:
	## Kandelaber der Augustusbrücke (Foto 2022): gusseiserner Fuß, heller Steinschaft, gusseiserner Kopf mit zwei
	## hängenden Opalglocken längs zur Brücke, 3,3 m über der Brüstung
	_cand_lock.lock()
	if _cand.is_empty():
		_cand = [_cand_shaft(), _cand_iron(), _cand_glass()]
	var meshes := _cand
	_cand_lock.unlock()
	for part: Array in [[meshes[0], BridgeParts.steel(BridgeMasts.AUG_PAINT), 700.0], [meshes[1], BridgeParts.steel(BridgeMasts.AUG_IRON), 420.0],
			[meshes[2], load("res://assets/materials/bridge_lamp_opal.tres"), 1600.0]]:
		var mm := MultiMesh.new()
		RenderUtil.fill_multimesh(mm, stands)
		mm.mesh = part[0]
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.material_override = part[1]
		mi.visibility_range_end = float(part[2]) + 170.0        # gemessen wird zur Mitte der ganzen Reihe
		parent.add_child(mi)
	var pool: Array = []
	for xf: Transform3D in stands:
		BridgeParts.add_lamp(xf.origin + Vector3(0, 2.7, 0))
		# Lichtfleck auf dem Gehweg, zur Fahrbahn hin versetzt: jenseits der Brüstung schwebte er über dem Wasser
		var q := Vector2(xf.origin.x - AUG_AXIS[0], xf.origin.z - AUG_AXIS[1])
		var v: float = q.y * AUG_AXIS[2] - q.x * AUG_AXIS[3]
		var inward := Vector3(AUG_AXIS[3], 0, -AUG_AXIS[2]) * signf(v)
		pool.append(Transform3D(Basis().scaled(Vector3(9.4, 1, 9.4)), xf.origin + inward * 4.9 + Vector3(0, -1.0, 0)))
	BridgeMasts.pools(parent, pool)


static func _cand_pen(kind: int) -> BridgePen:
	var pn := BridgePen.new()
	pn.top_y = 3.4
	pn.base_y = 0.0
	pn.set_part(kind, 1.0, 0.12)
	return pn


static func _cand_shaft() -> Mesh:
	var pn := _cand_pen(0)
	_lathe(pn, Vector3.ZERO, PackedVector2Array([Vector2(0.128, 0.44), Vector2(0.094, 2.78)]), 8, true)
	return pn.mesh()


static func _cand_iron() -> Mesh:
	var pn := _cand_pen(BridgeParts.S_CAST)
	_lathe(pn, Vector3.ZERO, PackedVector2Array([Vector2(0.25, -0.02), Vector2(0.25, 0.09), Vector2(0.20, 0.13), Vector2(0.185, 0.27), Vector2(0.21, 0.30), Vector2(0.20, 0.34), Vector2(0.150, 0.39), Vector2(0.142, 0.48), Vector2(0.10, 0.49)]), 8, true)
	_lathe(pn, Vector3.ZERO, PackedVector2Array([Vector2(0.09, 2.74), Vector2(0.115, 2.75), Vector2(0.120, 2.80), Vector2(0.085, 2.84), Vector2(0.075, 3.02), Vector2(0.10, 3.06), Vector2(0.10, 3.12), Vector2(0.055, 3.17),
		Vector2(0.045, 3.22), Vector2(0.062, 3.27), Vector2(0.040, 3.33), Vector2(0.0, 3.36)]), 12)
	_cand_arms(pn, 0.0)
	return pn.mesh()


static func _cand_arms(pn: BridgePen, off: float) -> void:
	## off: um so viel dicker ist der Schaft als beim Kandelaber (Mast der Augustusbrücke)
	for sg: float in [-1.0, 1.0]:
		# Schwanenhals: aus dem Kopf waagerecht heraus, im Bogen nach unten zur Glocke
		var line := PackedVector3Array()
		for p: Vector2 in [Vector2(0.06, 3.09), Vector2(0.20, 3.115), Vector2(0.31, 3.115), Vector2(0.385, 3.085), Vector2(0.425, 3.02), Vector2(0.43, 2.94)]:
			line.append(Vector3(0, p.y, (p.x + off) * sg))
		_tube(pn, line, 0.028, 8)
		_lathe(pn, Vector3(0, 0, (0.43 + off) * sg), PackedVector2Array([Vector2(0.150, 2.785), Vector2(0.172, 2.79), Vector2(0.168, 2.82), Vector2(0.125, 2.87), Vector2(0.060, 2.90), Vector2(0.048, 2.96), Vector2(0.0, 2.985)]), 14)


static func _cand_glass() -> Mesh:
	var pn := _cand_pen(0)
	_cand_globes(pn, 0.0)
	return pn.mesh()


static func _cand_globes(pn: BridgePen, off: float) -> void:
	for sg: float in [-1.0, 1.0]:
		_lathe(pn, Vector3(0, 0, (0.43 + off) * sg), PackedVector2Array([Vector2(0.0, 2.565), Vector2(0.055, 2.575), Vector2(0.105, 2.61), Vector2(0.142, 2.67), Vector2(0.158, 2.735), Vector2(0.155, 2.80)]), 14)


static func _tube(pn: BridgePen, line: PackedVector3Array, r: float, ns: int) -> void:
	## Rundrohr entlang einer ebenen Linie
	var fr: Array = []
	for i in line.size():
		var t := (line[mini(i + 1, line.size() - 1)] - line[maxi(i - 1, 0)]).normalized()
		var x := Vector3.RIGHT if absf(t.x) < 0.9 else Vector3.UP
		x = (x - t * x.dot(t)).normalized()
		fr.append([x, t.cross(x)])
	for i in line.size() - 1:
		for k in ns:
			var c := [cos(TAU * k / ns), sin(TAU * k / ns), cos(TAU * (k + 1) / ns), sin(TAU * (k + 1) / ns)]
			var n00: Vector3 = fr[i][0] * c[0] + fr[i][1] * c[1]
			var n01: Vector3 = fr[i][0] * c[2] + fr[i][1] * c[3]
			var n10: Vector3 = fr[i + 1][0] * c[0] + fr[i + 1][1] * c[1]
			var n11: Vector3 = fr[i + 1][0] * c[2] + fr[i + 1][1] * c[3]
			pn.quad_n(line[i] + n00 * r, line[i] + n01 * r, line[i + 1] + n11 * r, line[i + 1] + n10 * r, n00, n01, n11, n10, (n01 - n00).normalized(),
				Vector2(0, 0), Vector2(0.03, 0), Vector2(0.03, 0.05), Vector2(0, 0.05), pn.color, pn.color, pn.color, pn.color)
