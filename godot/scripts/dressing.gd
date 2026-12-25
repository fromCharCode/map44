class_name Dressing
extends Node3D
## Straßenausstattung: Bäume, Laternen, Ampeln, Bänke usw. (MultiMesh je Zelle und Modell).

const PROPS := "res://assets/models/props/"
const CELL := 125.0
const ALTMARKT := Vector2(494.0, 12.0)

var terrain: Terrain
var index: RoadIndex
var lamp_mats: Array = []
var lamp_heads: Array[Vector3] = []
var _deck_heads := {}          # Leuchtenkopf über einem Brückendeck -> Deckhöhe
var lamp_kinds := PackedByteArray()       # Leuchtentyp je Kopf (Lichtquellen: street_lights.gd)
var signal_sets := [{}, {}]        # je Gruppe: {"red": Mat, "yellow": Mat, "green": Mat}
var signal_nodes: Array = []        # {pos: Vector2, group: int}
static var _part_cache := {}   # statisch: einmal im Haupt-Thread vorgeladen (prewarm), Kachel-Thread liest nur
static var _model_h := {}
static var _sig_parts: Array = []
static var _lamp_fill := {}    # Kachel -> zusätzliche Laternen an dunklen Kreuzungen (tools/lamp_fill.py)


## Im Haupt-Thread vor dem ersten Kachelaufbau: alle Modelle einmal zerlegen (gleichzeitiges Instanziieren
## derselben Szene im Kachel-Thread und im Haupt-Thread (TreeLOD, KI) führte zu Abstürzen).
static func prewarm() -> void:
	var fill: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://assets/lamp_fill.json"))
	_lamp_fill = fill if fill is Dictionary else {}
	var d := Dressing.new()
	for nm in LAMP_MODELS + LAMP_NEAR.values() + [
			"traffic_light", "bench", "bin", "bike_rack"]:
		d._parts(nm)
	d._signal_head_parts()
	TreeModels.prewarm()
	d.free()
var night := 0.0
static var clock := 0.0     # gemeinsame Ampeluhr (vom World-Manager gesetzt)


func build(t: Terrain, city: Dictionary, idx: RoadIndex) -> void:
	terrain = t
	index = idx
	if OS.has_environment("DRESDEN_TRACE"): print("  T _trees")
	# Aufrufzeilen gruen: vor die Hauswand gerückte Bäume (FacadeParts._fell) tragen noch die Fußhöhe ihres alten Orts
	for b: Array in city.get("versetzt", []):
		b[2] = t.height_at(float(b[0]), float(b[1]))
	_trees(city["trees"], city["lamps"], city["barriers"])
	GroundCover.haeuser_sperren(t, (city.get("boden", []) as Array) + (city.get("boden_frei", []) as Array))      # Aufrufzeile gruen: kein Bewuchs in ergänzten Häusern und auf begehbaren Flächen (boden_frei: Terrassen, Treppen)
	_iron(city)
	if OS.has_environment("DRESDEN_TRACE"): print("  T _lamps")
	# an die Kachel anhängen, damit auch Fußgänger die Masten kennen
	(city["lamps"] as Array).append_array(_lamp_fill.get(Tile.key_at(t.center.x, t.center.y), []))
	BridgeParts.lift_lamps(city)          # Brücken (bruecken): Masten auf das Deck statt auf das Gelände darunter
	_lamps(city["lamps"])
	if city.has("signal_heads"):
		if OS.has_environment("DRESDEN_TRACE"): print("  T _signal_heads")
		_signal_heads(city["signal_heads"], city.get("graph", {}).get("ctls", []))
	else:
		_signals(city["signals"])
	# Bänke/Mülleimer/Radständer setzt bei vorhandenem Straßenleben street_life.gd (sonst doppelt)
	if city.get("life", {}).get("furniture", []).is_empty():
		_props(city["props"])


# --- Schachtdeckel, Straßenabläufe ---------------------------------------------------------------------------
static var _iron_mesh: PlaneMesh


func _iron(city: Dictionary) -> void:
	## Deckel liegen bündig in der Fahrbahn, Abläufe in der Rinne direkt am Bordstein. Die Listen werden danach geleert:
	## parked_cars.gd zeichnete daraus schwebende Scheiben.
	var items: Array = []
	var tram := {}                                   # Gleisabschnitte je 16-m-Feld
	for r in city.get("rails", []):
		if String(r["kind"]) != "tram" or bool(r["bridge"]):
			continue
		var rp: Array = r["pts"]
		for i in rp.size() - 1:
			var a := Vector2(rp[i][0], rp[i][1])
			var b := Vector2(rp[i + 1][0], rp[i + 1][1])
			for j in int(a.distance_to(b) / 8.0) + 2:
				var q := a.move_toward(b, 8.0 * float(j))
				var k := Vector2i(floori(q.x / 16.0), floori(q.y / 16.0))
				if not tram.has(k):
					tram[k] = []
				if (tram[k] as Array).is_empty() or tram[k][-1] != [a, b]:
					tram[k].append([a, b])
	for m in city.get("manholes", []):
		var x := float(m[0])
		var z := float(m[1])
		var near := 9.0
		for oz in range(-1, 2):
			for ox in range(-1, 2):
				for sg: Array in tram.get(Vector2i(floori(x / 16.0) + ox, floori(z / 16.0) + oz), []):
					near = minf(near, Geometry2D.get_closest_point_to_segment(Vector2(x, z), sg[0], sg[1]).distance_to(Vector2(x, z)))
		if near > 0.25 and near < 1.25:
			continue                                 # läge auf einer Schiene
		var q := _hash01(x, z)
		items.append([ground_xf(terrain, x, z, q * TAU), 0.0, fposmod(q * 7.31, 1.0), 0.80, 0.80])
		# daneben gelegentlich eine Schieberkappe (Wasser, Gas)
		if q > 0.6:
			items.append([ground_xf(terrain, x + 1.3 * cos(q * 40.0), z + 1.3 * sin(q * 40.0), 0.0), 3.0, q, 0.19, 0.19])
	var grid := {}
	for ci in terrain.curbs.size():
		var p: PackedVector2Array = terrain.curbs[ci]["p"]
		for i in p.size() - 1:
			var c := (p[i] + p[i + 1]) * 0.5
			var k := Vector2i(floori(c.x / 8.0), floori(c.y / 8.0))
			if not grid.has(k):
				grid[k] = []
			grid[k].append([p[i], p[i + 1]])
	for g in city.get("grates", []):
		var q := Vector2(float(g[0]), float(g[1]))
		var yaw := float(g[2])
		var best := 3.0
		var k := Vector2i(floori(q.x / 8.0), floori(q.y / 8.0))
		var pos := q
		for dz in range(-1, 2):
			for dx in range(-1, 2):
				for sg: Array in grid.get(k + Vector2i(dx, dz), []):
					var a: Vector2 = sg[0]
					var b: Vector2 = sg[1]
					var h := Geometry2D.get_closest_point_to_segment(q, a, b)
					var d := h.distance_to(q)
					if d < best:
						best = d
						var t := (b - a).normalized()
						pos = h - Vector2(t.y, -t.x) * 0.165          # Fahrbahn liegt rechts der Laufrichtung
						yaw = atan2(t.x, t.y)
		items.append([ground_xf(terrain, pos.x, pos.y, yaw), 1.0, _hash01(q.x, q.y), 0.31, 0.50])
	spawn_iron(self, terrain, items)
	city["manholes"] = []
	city["grates"] = []


static func ground_xf(t: Terrain, x: float, z: float, yaw: float) -> Transform3D:
	## auf die Oberfläche gelegt, mit deren Neigung
	var hx := t.height_at(x + 0.4, z) - t.height_at(x - 0.4, z)
	var hz := t.height_at(x, z + 0.4) - t.height_at(x, z - 0.4)
	var up := Vector3(-hx, 0.8, -hz).normalized()
	var fw := Vector3(sin(yaw), 0.0, cos(yaw))
	var side := up.cross(fw).normalized()
	return Transform3D(Basis(side, up, side.cross(up).normalized()), Vector3(x, t.height_at(x, z) + 0.012, z))


static func spawn_iron(parent: Node3D, t: Terrain, items: Array) -> void:
	## items: [Transform3D, Art, Zufall, Breite, Länge] (shaders/street_iron.gdshader), je 125-m-Zelle ein MultiMesh
	if items.is_empty():
		return
	if _iron_mesh == null:
		var pm := PlaneMesh.new()
		pm.size = Vector2.ONE
		_iron_mesh = pm
	var mat := ShaderMaterial.new()
	mat.shader = load("res://shaders/street_iron.gdshader")
	mat.set_shader_parameter("noise_tex", t.material.get_shader_parameter("noise_tex"))
	mat.render_priority = 2
	var cells := {}
	for it in items:
		var o: Vector3 = (it[0] as Transform3D).origin
		var k := Vector2i(floori((o.x + 1000.0) / CELL), floori((o.z + 1000.0) / CELL))
		if not cells.has(k):
			cells[k] = []
		cells[k].append(it)
	for k in cells:
		var xf: Array = []
		var cd: Array = []
		for it: Array in cells[k]:
			var x: Transform3D = it[0]
			xf.append(Transform3D(x.basis * Basis.from_scale(Vector3(it[3], 1.0, it[4])), x.origin))
			cd.append(Color(it[1], it[2], it[3], it[4]))
		var teil := Nahteile.Teil.new()
		teil.netz = _iron_mesh
		teil.stoff = mat
		teil.eigen = true
		teil.bis = RenderUtil.cell_range(170.0, RenderUtil.half_extent(xf))
		teil.rand = 20.0
		Nahteile.an(parent).legen(teil, xf, Transform3D.IDENTITY, [], cd)


func _parts(name: String) -> Array:
	if _part_cache.has(name):
		return _part_cache[name]
	var res: Array = []
	var ps := load(PROPS + name + ".glb") as PackedScene
	if ps == null:
		_part_cache[name] = res
		return res
	var root := ps.instantiate()
	var top := 0.0
	var stack: Array = [[root, Transform3D.IDENTITY]]
	while not stack.is_empty():
		var it: Array = stack.pop_back()
		var n: Node = it[0]
		var xf: Transform3D = it[1]
		if n is Node3D and n != root:
			xf = xf * (n as Node3D).transform
		if n is MeshInstance3D and (n as MeshInstance3D).mesh != null:
			var mi := n as MeshInstance3D
			res.append({"mesh": mi.mesh, "xf": xf})
			top = maxf(top, (xf * mi.get_aabb()).end.y)
		for c in n.get_children():
			stack.append([c, xf])
	root.free()
	_model_h[name] = maxf(top, 0.1)
	_part_cache[name] = res
	return res


func _cell(x: float, z: float) -> Vector2i:
	return Vector2i(floori((x + 1000.0) / CELL), floori((z + 1000.0) / CELL))


func _spawn(name: String, by_cell: Dictionary, range_end: float, shadows: bool = true, parts_override: Array = [], brk: Array = []) -> Array:
	## brk = [Radius, Höhe, Masse kg, Bruchgeschwindigkeit km/h, Sachschaden €]: Mast als Zylinder, fest und ab der
	## Bruchgeschwindigkeit umfahrbar (Breakables). Rückgabe: Kollisionsformen in der Reihenfolge der Zellen
	var shapes: Array = []
	var parts := parts_override if not parts_override.is_empty() else _parts(name)
	for key in by_cell:
		var xfs: Array = by_cell[key]
		var mms: Array = []
		if not brk.is_empty():
			var body := StaticBody3D.new()
			body.collision_layer = 1 | Breakables.LAYER
			var cy := CylinderShape3D.new()
			cy.radius = brk[0]
			cy.height = brk[1]
			for i in xfs.size():
				var cs := CollisionShape3D.new()
				cs.shape = cy
				var base := xfs[i] as Transform3D
				cs.transform = Transform3D(Basis(), base.origin + Vector3(0, float(brk[1]) * 0.5, 0))
				Breakables.tag(cs, mms, i, parts, base, brk[2], brk[3], brk[4])
				body.add_child(cs)
				shapes.append(cs)
			add_child(body)
		var shown := RenderUtil.cell_range(range_end, RenderUtil.half_extent(xfs))
		for part in parts:
			var teil := Nahteile.Teil.new()
			mms.append(teil)
			teil.netz = part["mesh"]
			teil.bis = shown
			teil.rand = range_end * 0.15
			if shadows:
				teil.schatten = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			Nahteile.an(self).legen(teil, xfs, part["xf"])
	return shapes


func _hash01(a: float, b: float) -> float:
	return fposmod(sin(a * 12.9898 + b * 78.233) * 43758.5453, 1.0)


var tree_data := {}


func _trees(trees: Array, lamps: Array, barriers: Array) -> void:
	## Darstellung der Bäume übernimmt TreeLOD (TreeModels.build_tile); hier bleiben Lage und Stammkörper.
	preload("res://scripts/park_gardens.gd").baeume(terrain, trees)
	TreeModels.bereinige(trees, lamps)
	TreeModels.auf_gelaende(trees, terrain, barriers)
	preload("res://scripts/park_beds.gd").build(self, terrain)
	preload("res://scripts/park_gardens.gd").build(self, terrain)
	preload("res://scripts/baumscheiben.gd").build(self, terrain, trees)
	var pos := PackedVector3Array()
	var xfs: Array = []
	for t in trees:
		var p := Vector3(t[0], float(t[2]) - 0.1, t[1])
		pos.append(p)
		xfs.append(Transform3D(Basis(), p))
	tree_data = {"pos": pos, "xf": xfs}
	# Stämme als Hindernis: nur Bäume im Umkreis von 25 m einer Straße (erreichbar), nicht IN der Fahrbahn
	# (Laserscan-Bäume stehen vereinzelt auf Straßen). Kleine Bäume (< 6,5 m) umfahrbar, große fest.
	for i in pos.size():
		var hit := index.nearest(pos[i].x, pos[i].z, 25.0)
		if hit.is_empty():
			TreeModels.frei(trees[i], INF, terrain)
			continue
		var dd := Vector2(float(hit["px"]) - pos[i].x, float(hit["pz"]) - pos[i].z).length()
		TreeModels.frei(trees[i], dd - float(hit["road"]["width"]) * 0.5, terrain)
		var fest: bool = trees[i].size() > 7 and trees[i][7]       # von Hand geprüfter Standort, auch im Parkstreifen (TreeModels.pick)
		if dd < float(hit["road"]["width"]) * 0.5 + 0.6 and not fest:
			continue
		var hint: String = trees[i][6] if trees[i].size() > 6 else ""
		var small := int(trees[i][4]) == 0 and float(trees[i][3]) < 6.5 and (hint == "" or hint.begins_with("tree_small"))
		(_trunk_small if small else _trunk_big).append(i)


var _trunk_small := PackedInt32Array()
var _trunk_big := PackedInt32Array()
var _trunk_rids: Array = []
static var _trunk_shapes: Array = []       # [groß, klein] gemeinsame Zylinder


func _enter_tree() -> void:
	if not _trunk_rids.is_empty() or tree_data.is_empty():
		return
	if _trunk_shapes.is_empty():
		for r in [[0.22, 3.0], [0.07, 2.4]]:
			var cy := CylinderShape3D.new()
			cy.radius = r[0]
			cy.height = r[1]
			_trunk_shapes.append(cy)
	var pos: PackedVector3Array = tree_data["pos"]
	var space := get_world_3d().space
	for k in 2:
		var list: PackedInt32Array = _trunk_big if k == 0 else _trunk_small
		if list.is_empty():
			continue
		var cy: CylinderShape3D = _trunk_shapes[k]
		var rid := PhysicsServer3D.body_create()
		PhysicsServer3D.body_set_mode(rid, PhysicsServer3D.BODY_MODE_STATIC)
		PhysicsServer3D.body_set_collision_layer(rid, 1 if k == 0 else (1 | Breakables.LAYER))
		PhysicsServer3D.body_set_collision_mask(rid, 0)
		for e in list:
			PhysicsServer3D.body_add_shape(rid, cy.get_rid(), Transform3D(Basis(), pos[e] + Vector3(0, cy.height * 0.5, 0)))
		PhysicsServer3D.body_set_space(rid, space)
		_trunk_rids.append(rid)
		if k == 1:
			Breakables.tree_bodies[rid] = [self, list]


func _exit_tree() -> void:
	for rid in _trunk_rids:
		Breakables.tree_bodies.erase(rid)
		PhysicsServer3D.free_rid(rid)
	_trunk_rids.clear()


func fell_tree(rid: RID, shape_idx: int, car: RigidBody3D, v: Vector3, sp: float) -> void:
	## kleiner Baum wird umgefahren: Form aus, Baum aus der Darstellung, dafür ein kippender Körper
	var tb = Breakables.tree_bodies.get(rid)
	if tb == null or shape_idx >= (tb[1] as PackedInt32Array).size() or TreeLOD.instance == null:
		return
	var e: int = (tb[1] as PackedInt32Array)[shape_idx]
	if (tree_data.get("dead", {}) as Dictionary).has(e):
		return
	PhysicsServer3D.body_set_shape_disabled(rid, shape_idx, true)
	var parts := TreeLOD.instance.remove_tree(self, e)
	var xf: Transform3D = tree_data["xf"][e]
	var cy: CylinderShape3D = _trunk_shapes[1]
	Breakables.spawn(car, cy, Transform3D(Basis(), xf.origin + Vector3(0, cy.height * 0.5, 0)), parts, xf, 70.0, v, sp, 1800.0)


func _yaw_arm_neg_z(d: Vector2) -> float:
	return atan2(-d.x, -d.y)


# Leuchtentypen (Pipeline build_lamps): 0 moderne Mastleuchte (LED), 1 historischer Kandelaber, 2 Gaslaterne,
# 3 DDR-Peitschenmast (Natriumdampf). Kopf = Lichtpunkt im Modell (Ausleger zeigt nach -Z zur Fahrbahn).
const LampNear := preload("res://scripts/lamp_near.gd")
const LAMP_NEAR := {"streetlamp_old": "streetlamp_old_nah"}      # Nahhülle je Modell (tools/laternenfuss.py)
const LAMP_MODELS := ["streetlamp", "streetlamp_old", "streetlamp_gas", "streetlamp_whip"]
const LAMP_HEAD := [Vector3(0, 7.6, -2.5), Vector3(0, 3.9, 0), Vector3(0, 3.4, 0), Vector3(0, 8.9, -2.29)]
const LAMP_COLOR := [Color(0.98, 0.95, 0.88), Color(1.0, 0.82, 0.55), Color(1.0, 0.86, 0.62), Color(1.0, 0.66, 0.3)]


func _lamps(lamps: Array) -> void:
	var groups := {}
	for nm in LAMP_MODELS:
		groups[nm] = {}
	for l in lamps:
		var p := Vector2(l[0], l[1])
		var hit := index.nearest(p.x, p.y, 30.0)
		var yaw := _hash01(l[0], l[1]) * TAU
		if not hit.is_empty():
			var d := Vector2(hit["px"] - p.x, hit["pz"] - p.y)
			if d.length() > 0.1:
				yaw = _yaw_arm_neg_z(d.normalized())
		var lt := int(l[3]) if l.size() > 3 and int(l[3]) >= 0 else (1 if p.distance_to(ALTMARKT) < 380.0 else 0)
		if lt >= LAMP_MODELS.size() or not ResourceLoader.exists(PROPS + String(LAMP_MODELS[lt]) + ".glb"):
			lt = 0
		var name: String = LAMP_MODELS[lt]
		var xf := Transform3D(Basis(Vector3.UP, yaw), Vector3(l[0], maxf(l[2], terrain.height_at(l[0], l[1])), l[1]))
		var cell := _cell(p.x, p.y)
		if not groups[name].has(cell):
			groups[name][cell] = []
		groups[name][cell].append(xf)
		lamp_heads.append(xf * (LAMP_HEAD[lt] as Vector3))
		lamp_kinds.append(lt)
		if l.size() > 4:                     # Brücken (bruecken): Lichtfleck auf dem Deck, siehe BridgeParts.lift_lamps
			_deck_heads[lamp_heads[-1]] = float(l[4])
	for name in groups:
		if (groups[name] as Dictionary).is_empty():
			continue
		var parts := _parts(name)
		var col: Color = LAMP_COLOR[LAMP_MODELS.find(name)]
		for part in parts:
			var mesh: Mesh = part["mesh"]
			for s in mesh.get_surface_count():
				var m := mesh.surface_get_material(s)
				if m is StandardMaterial3D and m.resource_name == "LampEmit":
					m.emission_enabled = true
					m.emission = col
					m.emission_energy_multiplier = 0.0
					if not lamp_mats.has(m):
						lamp_mats.append(m)
		# dünne Masten: keine Schatten (tausende Leuchten je Kachel)
		# Mast fest, ab 45 km/h umfahrbar (Kandelaber/Gaslaterne aus Guss: schwerer, erst ab 55)
		var cast: bool = name in ["streetlamp_old", "streetlamp_gas"]
		var shapes := _spawn(name, groups[name], 560.0, false, [], [0.11 if cast else 0.08, 3.5, 260.0 if cast else 170.0, 55.0 if cast else 45.0, 4500.0])
		var hull: Array = _parts(LAMP_NEAR[name]) if LAMP_NEAR.has(name) else []
		if not hull.is_empty():
			var xfs: Array = []
			for key in groups[name]:
				xfs.append_array(groups[name][key])
			for cs in shapes:
				# umgefahren fliegt das runde Modell weg, nicht das sparsame
				((cs as Node).get_meta("brk") as Array)[2] = parts + hull
			var near := LampNear.new()
			near.name = "LampNear"
			near.setup(shapes, xfs, hull, parts)
			add_child(near)
	_light_pools()
	if not lamp_heads.is_empty():
		var cols := PackedColorArray()
		for i in lamp_heads.size():
			# Leuchten altern verschieden: leichte Streuung in Helligkeit und Ton
			var j := _hash01(lamp_heads[i].x, lamp_heads[i].z)
			var c: Color = LAMP_COLOR[lamp_kinds[i]]
			cols.append(Color(c.r, c.g * lerpf(0.94, 1.03, j), c.b * lerpf(0.85, 1.08, j)) * lerpf(0.75, 1.15, fposmod(j * 7.31, 1.0)))
		add_child(FarLights.build(PackedVector3Array(lamp_heads), cols))


func _light_pools() -> void:
	## Weicher Lichtfleck unter jeder Laterne (nur nachts sichtbar, kostet fast nichts)
	if lamp_heads.is_empty():
		return
	var quad := PlaneMesh.new()
	quad.size = Vector2(1, 1)
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/light_pool.gdshader")
	quad.material = m
	var by_cell := {}
	var all: Array = []
	for h in lamp_heads:
		var c := _cell(h.x, h.z)
		if not by_cell.has(c):
			by_cell[c] = []
		by_cell[c].append(h)
	for c in by_cell:
		var list: Array = by_cell[c]
		var lx: Array = []
		for i in list.size():
			var h: Vector3 = list[i]
			var gy: float = _deck_heads.get(h, terrain.height_at(h.x, h.z))
			var r := clampf((h.y - gy) * 0.75, 2.5, 6.5)
			lx.append(Transform3D(Basis().scaled(Vector3(r * 2.0, 1.0, r * 2.0)), Vector3(h.x, gy + 0.05, h.z)))
		var teil := Nahteile.Teil.new()
		teil.netz = quad
		teil.bis = 520.0                                   # Lichtkegel der Laternen (vorher 260 m)
		teil.rand = 60.0
		Nahteile.an(self).legen(teil, lx)
		all.append_array(lx)
	# Dahinter die Flecken der ganzen Kachel in einem Aufruf, sonst liegen ferne Straßen nachts im Dunkeln
	var fm: ShaderMaterial = m.duplicate()
	fm.set_shader_parameter("begin", Vector2(450.0, 520.0))
	var fq := PlaneMesh.new()
	fq.size = Vector2(1.6, 1.6)
	fq.material = fm
	var far := MultiMesh.new()
	far.transform_format = MultiMesh.TRANSFORM_3D
	far.mesh = fq
	RenderUtil.fill_multimesh(far, all)
	var fi := MultiMeshInstance3D.new()
	fi.multimesh = far
	fi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(fi)


func _signal_parts(group: int) -> Array:
	var base := _parts("traffic_light")
	var out: Array = []
	for part in base:
		var mesh: Mesh = (part["mesh"] as Mesh).duplicate()
		for s in mesh.get_surface_count():
			var m := mesh.surface_get_material(s)
			if m is StandardMaterial3D:
				var mm := m.duplicate() as StandardMaterial3D
				var rn := String(m.resource_name)
				mesh.surface_set_material(s, mm)
				var key := ""
				match rn:
					"LightRed": key = "red"
					"LightYellow": key = "yellow"
					"LightGreen": key = "green"
				if key != "":
					mm.emission_enabled = true
					mm.emission = {"red": Color(1, 0.1, 0.05), "yellow": Color(1, 0.7, 0.05), "green": Color(0.1, 1, 0.3)}[key]
					mm.emission_energy_multiplier = 0.0
					signal_sets[group][key] = mm
		out.append({"mesh": mesh, "xf": part["xf"]})
	return out


static var _lamp_mats := {}


static func _lamp_mat(key: String) -> ShaderMaterial:
	if not _lamp_mats.has(key):
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/signal_lamp.gdshader")
		var idx := {"red": 0, "yellow": 1, "green": 2}[key] as int
		m.set_shader_parameter("lamp", idx)
		m.set_shader_parameter("lamp_col", [Vector3(1.0, 0.1, 0.05), Vector3(1.0, 0.68, 0.05), Vector3(0.12, 1.0, 0.35)][idx])
		_lamp_mats[key] = m
	return _lamp_mats[key]


func _signal_head_parts() -> Array:
	if not _sig_parts.is_empty():
		return _sig_parts
	var res: Array = []
	for part in _parts("traffic_light"):
		var mesh: Mesh = (part["mesh"] as Mesh).duplicate()
		for si in mesh.get_surface_count():
			var m := mesh.surface_get_material(si)
			if m == null:
				continue
			match String(m.resource_name):
				"LightRed": mesh.surface_set_material(si, _lamp_mat("red"))
				"LightYellow": mesh.surface_set_material(si, _lamp_mat("yellow"))
				"LightGreen": mesh.surface_set_material(si, _lamp_mat("green"))
		res.append({"mesh": mesh, "xf": part["xf"]})
	_sig_parts = res
	return res


func _signal_heads(heads: Array, ctls: Array) -> void:
	## Ampelmasten je Zufahrt (tools/junctions.py): Leuchtzustand berechnet der Shader aus dem Umlauf der
	## Steuerung (INSTANCE_CUSTOM) und der Ampeluhr – synchron zur KI (SignalCtl.state).
	var parts := _signal_head_parts()
	if parts.is_empty() or heads.is_empty():
		return
	var by_cell := {}
	for h in heads:
		var ci := int(h[5])
		if ci < 0 or ci >= ctls.size():
			continue
		var c: Array = ctls[ci]
		var xf := Transform3D(Basis(Vector3.UP, float(h[3])), Vector3(float(h[0]), terrain.height_at(float(h[0]), float(h[1])), float(h[1])))
		var cell := _cell(float(h[0]), float(h[1]))
		if not by_cell.has(cell):
			by_cell[cell] = []
		by_cell[cell].append([xf, Color(float(c[0]), float(h[4]), float(c[1]), float(c[2]) if c.size() > 2 else 9.0)])
	for cell in by_cell:
		var list: Array = by_cell[cell]
		var mms: Array = []
		for part in parts:
			var teil := Nahteile.Teil.new()
			mms.append(teil)
			teil.netz = part["mesh"]
			teil.eigen = true
			teil.bis = 420.0
			teil.rand = 30.0
			teil.schatten = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			var sx: Array = []
			var sc: Array = []
			for it in list:
				sx.append(it[0])
				sc.append(it[1])
			Nahteile.an(self).legen(teil, sx, part["xf"], [], sc)
		# Kollision: Mast als dünner Zylinder
		var body := StaticBody3D.new()
		body.collision_layer = 1 | Breakables.LAYER
		add_child(body)
		for i in list.size():
			var e: Array = list[i]
			var cs := CollisionShape3D.new()
			var cy := CylinderShape3D.new()
			cy.radius = 0.09
			cy.height = 4.0
			cs.shape = cy
			cs.transform = (e[0] as Transform3D) * Transform3D(Basis(), Vector3(0, 2.0, 0))
			# Ampelmast: ab 35 km/h umfahrbar (Stahlrohr mit Sollbruchstelle am Fuß)
			Breakables.tag(cs, mms, i, parts, e[0], 110.0, 35.0, 6000.0)
			body.add_child(cs)


func _signals(sigs: Array) -> void:
	var groups := [{}, {}]
	for sgn in sigs:
		var p := Vector2(sgn[0], sgn[1])
		var hit := index.nearest(p.x, p.y, 8.0)
		if hit.is_empty():
			continue
		var t := Vector2(hit["tx"], hit["tz"])
		var n := Vector2(-t.y, t.x)
		var w: float = hit["road"]["width"]
		var pos := Vector2(hit["px"], hit["pz"]) + n * (w * 0.5 + 0.9)
		var d := -n
		var yaw := atan2(-d.y, d.x)
		var group := 0 if absf(t.x) > absf(t.y) else 1
		var xf := Transform3D(Basis(Vector3.UP, yaw), Vector3(pos.x, terrain.height_at(pos.x, pos.y), pos.y))
		var cell := _cell(pos.x, pos.y)
		if not groups[group].has(cell):
			groups[group][cell] = []
		groups[group][cell].append(xf)
		signal_nodes.append({"pos": p, "group": group})
	for g in 2:
		_spawn("traffic_light", groups[g], 420.0, true, _signal_parts(g))


func _props(props: Array) -> void:
	var groups := {}
	var names := {"bench": "bench", "waste_basket": "bin", "bicycle_parking": "bike_rack"}
	for pr in props:
		var name: String = names.get(pr[3], "")
		if name == "":
			continue
		var p := Vector2(pr[0], pr[1])
		var hit := index.nearest(p.x, p.y, 25.0)
		var yaw := _hash01(p.x, p.y) * TAU
		if not hit.is_empty():
			var d := Vector2(hit["px"] - p.x, hit["pz"] - p.y)
			if d.length() > 0.1:
				yaw = _yaw_arm_neg_z(d.normalized())
		var xf := Transform3D(Basis(Vector3.UP, yaw), Vector3(p.x, pr[2], p.y))
		if not groups.has(name):
			groups[name] = {}
		var cell := _cell(p.x, p.y)
		if not groups[name].has(cell):
			groups[name][cell] = []
		groups[name][cell].append(xf)
	for name in groups:
		_spawn(name, groups[name], 140.0)


func set_night(n: float) -> void:
	night = n
	for m in lamp_mats:
		(m as StandardMaterial3D).emission_energy_multiplier = n * 9.0


func signal_state(group: int) -> String:
	## "green", "yellow" oder "red" für die jeweilige Gruppe (0: Ost-West, 1: Nord-Süd).
	var t := fposmod(Dressing.clock, 40.0)
	var a := t
	if group == 1:
		a = fposmod(t - 20.0, 40.0)
	if a < 16.0:
		return "green"
	if a < 19.0:
		return "yellow"
	return "red"


func _process(delta: float) -> void:
	for g in 2:
		var st := signal_state(g)
		var set_: Dictionary = signal_sets[g]
		if set_.has("red"):
			(set_["red"] as StandardMaterial3D).emission_energy_multiplier = 4.0 if st == "red" else 0.0
			(set_["yellow"] as StandardMaterial3D).emission_energy_multiplier = 4.0 if st == "yellow" else 0.0
			(set_["green"] as StandardMaterial3D).emission_energy_multiplier = 4.0 if st == "green" else 0.0
