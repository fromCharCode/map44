class_name BridgeParts
extends RefCounted
## Beton-, Stahl- und Geländerbauteile der Brücken (Gegenstück zu BridgeMasonry für Sandstein).
## Materialien: bridge_concrete (Schalbretter, Ankerlöcher, Ablaufspuren), bridge_steel (Anstrich, Nieten bzw.
## Schweißnähte, Rost, Schmutzläufer). Lackierter Stahl ist kein Metall im Sinn des Shaders: metallic = 0.

# Bauteilarten bridge_concrete
const C_SIDE := 0          # Stirn, Steg: Bretter längs
const C_PIER := 1          # Pfeiler, Widerlager: Bretter senkrecht
const C_SOFFIT := 2        # Untersicht
const C_KAPPE := 3         # Kappe: glatt, heller
const C_CURB := 4          # Bordstein aus Granit
# Bauteilarten bridge_steel
const S_WELD := 0
const S_RIVET := 1
const S_CAST := 2
const S_RAIL := 3


static func concrete(world_mode := false, wall_uv := false, panels := false) -> Material:
	## wall_uv: Rampenwände der Karte mit Dehnfugen, Abdeckung und durchlaufender Strecke (walls.gd)
	## panels: Rampen am Wiener Platz, unter der Brüstung mit dunklen Schallschluckplatten verkleidet
	var key := ("bridge_concrete_wien" if panels else "bridge_concrete_wall") if wall_uv else ("bridge_concrete_w" if world_mode else "bridge_concrete")
	var m := TexLib.get_shared(key)
	if m != null:
		return m
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/bridge_concrete.gdshader")
	sm.set_shader_parameter("board_albedo", TexLib.texture("concrete_boards", "albedo"))
	sm.set_shader_parameter("board_normal", TexLib.texture("concrete_boards", "normal"))
	sm.set_shader_parameter("board_rough", TexLib.texture("concrete_boards", "rough"))
	sm.set_shader_parameter("world_mode", world_mode)
	sm.set_shader_parameter("wall_uv", wall_uv)
	sm.set_shader_parameter("panels", panels)
	return TexLib.shared_material(key, sm)


# Blaues Wunder: Kennung des LoD2-Decks, Lage und halbe Länge des Modells (assets/models/landmarks/blaues_wunder.json)
const WONDER_ID := "DESNATPU10001UEf"
const WONDER_MID := Vector3(5603.191, 0.0, -235.633)
const WONDER_DIR := Vector3(0.8585, 0.0, -0.5128)
const WONDER_HALF := 135.7


static func in_wonder(p: Vector3) -> bool:
	## nur auf dem Deck (4,5 bis 6,2 m): Geländer der Uferwege darunter bleiben stehen
	var d := p - WONDER_MID
	return p.y > 3.5 and absf(d.dot(WONDER_DIR)) < WONDER_HALF and absf(d.dot(Vector3(-WONDER_DIR.z, 0, WONDER_DIR.x))) < 14.0


static func outside_wonder(flat: Array, keep: float) -> Array:
	## Dreiecke außerhalb des Modells: jenseits der Trägerenden ganz, dazwischen nur bis keep m neben der Achse
	var out: Array = []
	var side := Vector3(-WONDER_DIR.z, 0, WONDER_DIR.x)
	for i in range(0, flat.size() - 8, 9):
		var poly := PackedVector3Array([Vector3(flat[i], flat[i + 1], flat[i + 2]), Vector3(flat[i + 3], flat[i + 4], flat[i + 5]), Vector3(flat[i + 6], flat[i + 7], flat[i + 8])])
		var parts: Array = [_half(poly, WONDER_DIR, WONDER_HALF), _half(poly, -WONDER_DIR, WONDER_HALF)]
		if keep > 0.0:
			var m := _half(_half(poly, -WONDER_DIR, -WONDER_HALF), WONDER_DIR, -WONDER_HALF)
			parts.append(_half(_half(m, -side, -keep), side, -keep))
		for q: PackedVector3Array in parts:
			for k in range(1, q.size() - 1):
				for v: Vector3 in [q[0], q[k], q[k + 1]]:
					out.append_array([v.x, v.y, v.z])
	return out


static func _half(poly: PackedVector3Array, dir: Vector3, d: float) -> PackedVector3Array:
	## Teil des Vielecks mit (p - Mitte) · dir > d
	var out := PackedVector3Array()
	for i in poly.size():
		var a := poly[i]
		var b := poly[(i + 1) % poly.size()]
		var da := (a - WONDER_MID).dot(dir) - d
		var db := (b - WONDER_MID).dot(dir) - d
		if da > 0.0:
			out.append(a)
		if (da > 0.0) != (db > 0.0):
			out.append(a.lerp(b, da / (da - db)))
	return out


static func steel(color: Color, lamp_part := 1.0) -> Material:
	## lamp_part: Anteil des Laternenlichts, für Masten neben ihrer eigenen Leuchte
	var key := "bridge_steel|%s|%.2f" % [color.to_html(false), lamp_part]
	var m := TexLib.get_shared(key)
	if m != null:
		return m
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/bridge_steel.gdshader")
	sm.set_shader_parameter("paint", color)
	sm.set_shader_parameter("lamp_part", lamp_part)
	return TexLib.shared_material(key, sm)


static func _bars(color: Color, ornate: bool) -> Material:
	var key := "bridge_bars|%s|%s" % [color.to_html(false), ornate]
	var m := TexLib.get_shared(key)
	if m != null:
		return m
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/bridge_bars.gdshader")
	sm.set_shader_parameter("paint", color)
	sm.set_shader_parameter("ornate", ornate)
	return TexLib.shared_material(key, sm)


static func _glass() -> Material:
	var m := TexLib.get_shared("bridge_glass")
	if m != null:
		return m
	var gm := StandardMaterial3D.new()
	gm.albedo_color = Color(0.62, 0.72, 0.72, 0.20)
	gm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	gm.roughness = 0.08
	gm.metallic_specular = 0.6
	gm.cull_mode = BaseMaterial3D.CULL_DISABLED
	return TexLib.shared_material("bridge_glass", gm)


# --- Flächen aus der Pipeline -----------------------------------------------------------------------------

static func soup(pens: Dictionary, flat: Array, kind: int) -> void:
	## Dreiecksliste eines LoD2-Decks (Stirn, Untersicht): Bauteilachse = längste Ausdehnung, damit Schalbretter
	## längs der Brücke laufen
	var cnt := flat.size() / 9
	if cnt == 0:
		return
	var axis := _long_axis(flat)
	for i in cnt:
		var o := i * 9
		var a := Vector3(flat[o], flat[o + 1], flat[o + 2])
		var b := Vector3(flat[o + 3], flat[o + 4], flat[o + 5])
		var c := Vector3(flat[o + 6], flat[o + 7], flat[o + 8])
		var nn := -(b - a).cross(c - a)
		if nn.length_squared() < 1e-9:
			continue
		nn = nn.normalized()
		var pn := BridgePen.at(pens, (a + b + c) / 3.0)
		var t := axis
		var w := Vector3(-axis.z, 0, axis.x)
		if absf(nn.y) < 0.6:
			t = Vector3(-nn.z, 0, nn.x).normalized()
			w = Vector3.UP
			pn.set_part(kind, 1.0)
		else:
			pn.set_part(kind if nn.y > 0.0 else C_SOFFIT, 1.0 if nn.y > 0.0 else 0.55)
		pn.top_y = maxf(a.y, maxf(b.y, c.y)) if absf(nn.y) < 0.6 else a.y + 1.0
		pn.base_y = pn.top_y - 40.0
		pn.tri(a, b, c, nn, t, Vector2(a.dot(t), a.dot(w)), Vector2(b.dot(t), b.dot(w)), Vector2(c.dot(t), c.dot(w)))


static func slab_sides(pens: Dictionary, sv: PackedVector3Array, sn: PackedVector3Array) -> void:
	## Stirnseiten und Untersicht der OSM-Plattenbrücken (je 4 Punkte ein Viereck)
	for i in sv.size() / 4:
		var k := i * 4
		var r := [sv[k], sv[k + 1], sv[k + 2], sv[k + 3], sn[k]]
		_concrete_face(pens, r, null)


static func barriers(parent: Node3D, rails: Array, h: float) -> void:
	## Betonschutzwand mit geböschtem Fuß, Stoßfugen im Schalungsraster
	var segs: Array = []
	for r in rails:
		var a := Vector3(r[0], r[4], r[1])
		var b := Vector3(r[2], r[4], r[3])
		if a.distance_to(b) >= 0.3:
			segs.append([a, b])
	var prof := PackedVector2Array([Vector2(0.24, -0.05), Vector2(0.24, 0.08), Vector2(0.17, 0.30), Vector2(0.11, h - 0.03), Vector2(0.09, h),
		Vector2(-0.09, h), Vector2(-0.11, h - 0.03), Vector2(-0.17, 0.30), Vector2(-0.24, 0.08), Vector2(-0.24, -0.05)])
	var pens := {}
	for line: PackedVector3Array in BridgePen.chains(segs):
		var side := BridgePen.miter(line, 1.0)
		var s := 0.0
		for k in line.size() - 1:
			var pn := BridgePen.at(pens, line[k])
			pn.top_y = line[k].y + h
			pn.base_y = line[k].y
			pn.set_part(C_KAPPE, 1.0)
			pn.sweep(PackedVector3Array([line[k], line[k + 1]]), PackedVector3Array([side[k], side[k + 1]]), prof, false, s, 0.0)
			s += line[k].distance_to(line[k + 1])
	BridgePen.flush(pens, parent, concrete(), 900.0)


static func _long_axis(flat: Array) -> Vector3:
	var n := flat.size() / 3
	var mx := 0.0
	var mz := 0.0
	for i in n:
		mx += float(flat[i * 3])
		mz += float(flat[i * 3 + 2])
	mx /= n
	mz /= n
	var xx := 0.0
	var zz := 0.0
	var xz := 0.0
	for i in n:
		var dx := float(flat[i * 3]) - mx
		var dz := float(flat[i * 3 + 2]) - mz
		xx += dx * dx
		zz += dz * dz
		xz += dx * dz
	var ang := 0.5 * atan2(2.0 * xz, xx - zz)
	return Vector3(cos(ang), 0, sin(ang))


static func piers(parent: Node3D, list: Array, new_fmt: bool, terrain: Terrain) -> PackedVector3Array:
	## Pfeilerscheiben mit halbrunden Köpfen, Auflagerbank und Lagern. Rückgabe: Kollisionsflächen (wie bisher Quader)
	var pens := {}
	var faces := PackedVector3Array()
	for pr in list:
		var w := float(pr[3]) if new_fmt else float(pr[3]) * 0.85
		var top := float(pr[4])
		var bot := float(pr[5])
		var th := float(pr[6]) * 0.5 if pr.size() > 6 else 1.1
		if top - bot < 1.0:
			continue
		var bs := Basis(Vector3.UP, float(pr[2]))
		var c := Vector3(float(pr[0]), 0, float(pr[1]))
		var ax := bs * Vector3(1, 0, 0)          # quer zur Brücke
		var az := bs * Vector3(0, 0, 1)          # längs
		_box_faces(faces, c, ax * w * 0.5, az * th, bot, top)
		var gnd := terrain.height_at(c.x, c.z, false) if terrain != null else bot + 1.0
		var ey := BridgeMasonry.elbe_y(c.x, c.z)
		var wet := 1.0 if gnd < ey + 0.05 and gnd > ey - 1.0 else 0.0
		if wet > 0.5:
			gnd = ey
		var hw := w * 0.5
		# Grundriss: Rechteck mit runden Köpfen, wenn die Scheibe breit genug ist
		var plan := PackedVector3Array()
		var nr := PackedVector3Array()
		var head := minf(th, hw)
		if hw > th * 1.3:
			for sg: float in [1.0, -1.0]:
				for k in 13:
					var a := -PI * 0.5 + PI * float(k) / 12.0
					var d := (ax * cos(a) + az * sin(a)) * sg
					plan.append(ax * (hw - head) * sg + d * head)
					nr.append(d)
		else:
			for s: Vector2 in [Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1), Vector2(-1, -1)]:
				plan.append(ax * hw * s.x + az * th * s.y)
				nr.append(Vector3.ZERO)
		var pn := BridgePen.at(pens, c)
		pn.base_y = gnd
		pn.top_y = top
		var cap := minf(0.55, (top - bot) * 0.2)
		var y_cap := top - cap
		var lay := [[1.0, bot, 1.0, y_cap - 0.12, C_PIER], [1.0, y_cap - 0.12, 1.045, y_cap, C_KAPPE], [1.045, y_cap, 1.045, top - 0.14, C_KAPPE]]
		var m := plan.size()
		for l in lay:
			pn.set_part(int(l[4]), 1.0, 0.0, wet)
			var u := 0.0
			for k in m:
				var k1 := (k + 1) % m
				var p0 := plan[k]
				var p1 := plan[k1]
				var du := p0.distance_to(p1)
				if du < 0.001:
					continue
				var t := (p1 - p0) / du
				var fn := t.cross(Vector3.UP)
				if fn.dot(p0 + p1) < 0.0:
					fn = -fn
				var n0 := nr[k] if nr[k] != Vector3.ZERO else fn
				var n1 := nr[k1] if nr[k1] != Vector3.ZERO else fn
				var A := c + p0 * float(l[0]) + Vector3(0, l[1], 0)
				var B := c + p1 * float(l[0]) + Vector3(0, l[1], 0)
				var C := c + p1 * float(l[2]) + Vector3(0, l[3], 0)
				var D := c + p0 * float(l[2]) + Vector3(0, l[3], 0)
				pn.quad_n(A, B, C, D, n0, n1, n1, n0, t, Vector2(u, l[1]), Vector2(u + du, l[1]), Vector2(u + du, l[3]), Vector2(u, l[3]), pn.color, pn.color, pn.color, pn.color)
				u += du
		# Oberseite der Auflagerbank
		pn.set_part(C_KAPPE, 0.5)
		for k in range(1, m - 1):
			var A := c + plan[0] * 1.045 + Vector3(0, top - 0.14, 0)
			var B := c + plan[k] * 1.045 + Vector3(0, top - 0.14, 0)
			var C := c + plan[k + 1] * 1.045 + Vector3(0, top - 0.14, 0)
			pn.tri(A, B, C, Vector3.UP, ax, Vector2(A.dot(ax), A.dot(az)), Vector2(B.dot(ax), B.dot(az)), Vector2(C.dot(ax), C.dot(az)))
		# Elastomerlager auf Mörtelsockeln
		var nb := clampi(int(w / 3.2), 1, 8)
		for k in nb:
			var x := (float(k) + 0.5) / float(nb) * (w - head) - (w - head) * 0.5
			pn.set_part(C_KAPPE, 0.5)
			pn.box(c + ax * x + Vector3(0, top - 0.10, 0), ax * 0.36, Vector3(0, 0.06, 0), az * 0.36, false)
			pn.set_part(C_SIDE, 0.18)
			pn.box(c + ax * x + Vector3(0, top + 0.04, 0), ax * 0.28, Vector3(0, 0.09, 0), az * 0.28, false)
	BridgePen.flush(pens, parent, concrete(), 2200.0)
	return faces


static func _box_faces(f: PackedVector3Array, c: Vector3, ax: Vector3, az: Vector3, y0: float, y1: float) -> void:
	var p := [c - ax - az, c + ax - az, c + ax + az, c - ax + az]
	for k in 4:
		var a: Vector3 = p[k] + Vector3(0, y0, 0)
		var b: Vector3 = p[(k + 1) % 4] + Vector3(0, y0, 0)
		var h := Vector3(0, y1 - y0, 0)
		f.append_array([a, b, b + h, a, b + h, a + h])


static func group(parent: Node3D, gr: Dictionary, terrain: Terrain) -> void:
	## Trägergruppen der Pipeline: Blechträger, Gussstützen, Kastenträger, Betonstirnen
	var mat := String(gr.get("mat", ""))
	var q := BridgePen.quads_of(gr.get("tris", []), gr.get("n", []))
	var pens := {}
	if mat == "concrete":
		for r in q:
			_concrete_face(pens, r, terrain)
		BridgePen.flush(pens, parent, concrete(), 1800.0)
		return
	var kind := S_RIVET
	if mat == "steelbox":
		kind = S_WELD
	elif mat == "cast":
		kind = S_CAST
	for r in q:
		steel_face(pens, r, kind)
	BridgePen.flush(pens, parent, steel(Color(String(gr.get("color", "#4a4846")))), 1800.0)


static func steel_group(parent: Node3D, st: Dictionary) -> void:
	## Bogen, Hänger und Streben der Waldschlößchenbrücke (geschweißte Kästen)
	var pens := {}
	for r in BridgePen.quads_of(st.get("tris", []), st.get("n", [])):
		steel_face(pens, r, S_WELD)
	BridgePen.flush(pens, parent, steel(Color(String(st.get("color", "#c9ccd0")))), 3000.0)


static func _concrete_face(pens: Dictionary, r: Array, terrain: Terrain) -> void:
	var nn: Vector3 = r[4]
	var a: Vector3 = r[0]
	var pn := BridgePen.at(pens, a)
	var hi := a.y
	for k in 4:
		if r[k] != null:
			hi = maxf(hi, (r[k] as Vector3).y)
	pn.top_y = hi
	pn.base_y = terrain.height_at(a.x, a.z, false) if terrain != null else hi - 40.0
	if nn.y < -0.35:
		pn.set_part(C_SOFFIT, 0.5)
	elif nn.y > 0.6:
		pn.set_part(C_KAPPE, 1.0)
	else:
		pn.set_part(C_SIDE, 1.0)
	if r[3] == null or absf(nn.y) < 0.6:
		BridgeMasonry._generic(pn, r)
		return
	# Untersicht: Bretter in Längsrichtung = lange Kante quer zum Feld ist die Brückenbreite -> kurze Kante
	var e0: Vector3 = (r[1] as Vector3) - a
	var e1: Vector3 = (r[3] as Vector3) - a
	var t := (e1 if e0.length() > e1.length() else e0).normalized()
	var w := Vector3(-t.z, 0, t.x)
	pn.quad(r[0], r[1], r[2], r[3], nn, t, _uvp(r[0], t, w), _uvp(r[1], t, w), _uvp(r[2], t, w), _uvp(r[3], t, w))


static func _uvp(p: Vector3, t: Vector3, w: Vector3) -> Vector2:
	return Vector2(p.dot(t), p.dot(w))


static func steel_face(pens: Dictionary, r: Array, kind: int) -> void:
	## Blech: UV.x läuft entlang der langen Kante (durchgehend über Teilstücke), UV.y ab Blechkante, die Blechbreite
	## steht in COLOR.b. Damit sitzen Nietreihen und Kantenrost an den Rändern jedes Blechs.
	var a: Vector3 = r[0]
	var pn := BridgePen.at(pens, a)
	pn.top_y = a.y + 1.0
	pn.base_y = a.y - 20.0
	var nn: Vector3 = r[4]
	var ao := 0.55 if nn.y < -0.5 else 1.0
	if r[3] == null:
		pn.set_part(kind, ao, 0.4)
		BridgeMasonry._generic(pn, r)
		return
	var p := [r[0], r[1], r[2], r[3]]
	var e0: float = (p[1] as Vector3).distance_to(p[0])
	var e1: float = (p[3] as Vector3).distance_to(p[0])
	if e1 > e0:
		p = [r[1], r[2], r[3], r[0]]
	var A: Vector3 = p[0]
	var B: Vector3 = p[1]
	var C: Vector3 = p[2]
	var D: Vector3 = p[3]
	var t := (B - A).normalized()
	var wd := A.distance_to(D)
	# UV.y nach oben, wenn das Blech steht: Schmutzläufer hängen dann von der Oberkante
	if (D - A).y < -0.01:
		var x := A
		A = D
		D = x
		x = B
		B = C
		C = x
	pn.top_y = maxf(C.y, D.y)
	pn.base_y = minf(A.y, B.y)
	pn.set_part(kind, ao, minf(wd, 2.0))
	var u0 := A.dot(t)
	var u1 := B.dot(t)
	pn.quad(A, B, C, D, nn, t, Vector2(u0, 0), Vector2(u1, 0), Vector2(C.dot(t), wd), Vector2(D.dot(t), wd))


# --- Geländer ---------------------------------------------------------------------------------------------

## Rohrgeländer der Bahn: drei waagerechte Rohre ohne Füllstäbe. Kenntlich an der Farbe, wie die übrigen Sonderformen:
## Flügelweg (verzinkt), Eschenstraße (dunkelgrau), Tannenstraße (graubraun)
const TUBES := ["#7c848b", "#54585b", "#7a7469"]


static func railings(parent: Node3D, rails: Array, faces: PackedVector3Array) -> void:
	## Stahl- und Gussgeländer: Pfosten mit Fußplatte, Handlauf, Ober- und Untergurt, Füllstäbe. Nah (bis 60 m)
	## echte Stäbe (MultiMesh), darüber hinaus eine Fläche mit berechneter Stabdeckung (kein Flimmern dünner
	## Alpha-Kanten). Gusseiserne Geländer (#2a2e36): Zierfries aus Ringen, Kugelknäufe und Sandsteinpostamente. Albert- und
	## Marienbrücke haben eigene Bauformen nach Fotos.
	var by_col := {}
	var kap_stone := {}
	var alb := _alb_cut(rails)
	if not (alb["posts"] as Array).is_empty():
		_alb_balconies(parent, alb["posts"], faces, kap_stone)
	for r in alb["rails"]:
		var c := String(r[6]) if r.size() > 6 else "#6E7378"
		var h: float = clampf(float(r[7]) if r.size() > 7 else 1.1, 0.9, 4.5)
		var glass: bool = r.size() > 5 and String(r[5]) == "glass"
		var a := Vector3(r[0], r[4], r[1])
		var b := Vector3(r[2], r[8] if r.size() > 8 else r[4], r[3])      # achter Wert: Höhe am Ende, wenn die Kante steigt
		var is_alb: bool = _is_alb(r)
		var key := "%s|%s|%.2f|%s" % [c, glass, h, is_alb]
		if not by_col.has(key):
			by_col[key] = {"col": c, "glass": glass, "h": h, "alb": is_alb, "segs": []}
		if a.distance_to(b) < 0.3:
			continue
		if not in_wonder((a + b) * 0.5):                     # dort steht das Geländer des Modells
			(by_col[key]["segs"] as Array).append([a, b])
		# Kollision wie bisher: dünne Wand bis Oberkante
		var hv := Vector3(0, h + 0.22, 0)
		faces.append_array([a, b, b + hv, a, b + hv, a + hv])
	var kap := {}
	for key in by_col:
		var g: Dictionary = by_col[key]
		var marien := String(g["col"]).to_lower() == "#2b2b2e"
		var ornate: bool = String(g["col"]).to_lower() == "#2a2e36"
		var pens := {}
		var fill := {}
		var gls := {}
		var inst := {}                     # Bauteil -> Zelle -> [Transform3D]
		for raw: PackedVector3Array in BridgePen.chains(g["segs"]):
			var line := _cut(raw)
			if g["alb"]:
				_rail_albert(line, pens, inst, fill, kap_stone)
			elif marien:
				_rail_marien(line, pens, inst, fill, kap_stone)
			else:
				_rail_line(line, float(g["h"]), bool(g["glass"]), ornate, pens, inst, fill, gls, kap_stone if ornate else kap, TUBES.has(g["col"]))
		var col := Color(String(g["col"]))
		# Gestrichener Stahl bleicht aus: Die Farbangaben stammen von frischem Lack und stachen neben dem Tragwerk hervor
		col = Color.from_hsv(col.h, col.s * 0.66, col.v)
		if g["alb"]:
			col = ALB_PAINT
			ornate = false
		var wonder := String(g["col"]).to_lower() == "#6fa9d4"
		# Blaues Wunder: gleicher Lack wie am Modell, im erneuerten Mittelteil kräftiger
		var m: Material = load("res://assets/materials/bridge_steel_rail.tres") if wonder else steel(col)
		BridgePen.flush(pens, parent, m, 420.0)
		var hull := _hulls(inst, fill)
		for part: String in inst:
			var near: bool = part in ["bar", "ring", "alb_field", "alb_post", "mar_bar"]
			for cell in inst[part]:
				var mm := MultiMesh.new()
				RenderUtil.fill_multimesh(mm, inst[part][cell])
				mm.mesh = _part_mesh(part)
				var mi := MultiMeshInstance3D.new()
				mi.multimesh = mm
				mi.material_override = m
				# Nah- und Fernfassung wechseln bei genau derselben Entfernung, ohne Rand und mit derselben Hülle (gemessen wird
				# zu deren Mitte): Mit Rändern blieb nach frischem Laden zwischen 57 und 67 m keine von beiden sichtbar
				mi.visibility_range_end = SWAP if near else 260.0
				if part.ends_with("_far"):
					mi.visibility_range_begin = SWAP
				if near or part.ends_with("_far"):
					mi.custom_aabb = hull[cell]
				if near and part != "alb_post":                     # die dicken Pfosten werfen deutliche Schatten auf den Gehweg
					mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
					mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
				parent.add_child(mi)
		# die ferne Fläche beginnt dort, wo die Einzelstäbe enden
		var n0 := parent.get_child_count()
		var bars := _bars(col, ornate)
		if wonder:
			for k: String in ["paint", "zone", "zone_half", "zone_paint"]:
				(bars as ShaderMaterial).set_shader_parameter(k, (m as ShaderMaterial).get_shader_parameter(k))
		BridgePen.flush(fill, parent, bars, 420.0, false)
		for i in range(n0, parent.get_child_count()):
			var fi := parent.get_child(i) as MeshInstance3D
			fi.visibility_range_begin = SWAP
			fi.custom_aabb = hull[fill.keys()[i - n0]]
			fi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		BridgePen.flush(gls, parent, _glass(), 500.0, false)
	BridgePen.flush(kap, parent, concrete(), 900.0)
	BridgePen.flush(kap_stone, parent, BridgeMasonry.material(), 900.0)


static func wonder_fill(parent: Node3D) -> void:
	## Füllung der Gehweggeländer am Blauen Wunder: Flachstäbe 30 x 12 mm alle 15 cm. Die Linien schreibt das Modellskript
	## (tools/blender/blaueswunder) nach blaues_wunder.json, damit Bauteile und Stäbe zusammenpassen.
	var js: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://assets/models/landmarks/blaues_wunder.json"))
	if not js is Dictionary or not (js as Dictionary).has("bars"):
		return
	var d: Dictionary = js
	var xf := Transform3D(Basis(Vector3.UP, deg_to_rad(float(d["yaw_deg"]))), Vector3(d["x"], d["y"], d["z"]))
	var inst := {}
	var fill := {}
	const STEP := 0.15
	for l: Dictionary in d["bars"]:
		var lo := float(l["lo"])
		var h := float(l["hi"]) - lo
		var pts := PackedVector3Array()
		for q: Array in l["pts"]:
			pts.append(xf * Vector3(q[0], q[1], q[2]))
		pts = _cut(pts)
		var acc := STEP * 0.5
		var s := 0.0
		for i in pts.size() - 1:
			var a := pts[i]
			var b := pts[i + 1]
			var L := a.distance_to(b)
			if L < 0.02:
				continue
			var t := (b - a) / L
			var o := t.cross(Vector3.UP).normalized()
			var up := Vector3(0, lo, 0)
			var hv := Vector3(0, h, 0)
			while acc <= L:
				var p := a + t * acc + up
				_put(inst, "flat", a, Transform3D(Basis(t, hv, o), p))
				acc += STEP
			acc -= L
			var fp := _fill_at(fill, a)
			fp.top_y = a.y + lo + h
			fp.base_y = a.y
			fp.quad(a + up, b + up, b + up + hv, a + up + hv, o, t, Vector2(s, 0), Vector2(s + L, 0), Vector2(s + L, h), Vector2(s, h))
			s += L
	var m := load("res://assets/materials/bridge_steel_rail.tres") as ShaderMaterial
	var hull := _hulls(inst, fill)
	for cell in inst["flat"]:
		var mm := MultiMesh.new()
		RenderUtil.fill_multimesh(mm, inst["flat"][cell])
		mm.mesh = _part_mesh("flat")
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.material_override = m
		mi.visibility_range_end = SWAP
		mi.custom_aabb = hull[cell]
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		parent.add_child(mi)
	var bars := TexLib.get_shared("bridge_bars|wonder") as ShaderMaterial
	if bars == null:
		var sm := ShaderMaterial.new()
		sm.shader = load("res://shaders/bridge_bars.gdshader")
		for k: String in ["paint", "zone", "zone_half", "zone_paint"]:
			sm.set_shader_parameter(k, m.get_shader_parameter(k))
		sm.set_shader_parameter("bar_step", STEP)
		sm.set_shader_parameter("bar", 0.030)
		sm.set_shader_parameter("flat_depth", 0.012)
		bars = TexLib.shared_material("bridge_bars|wonder", sm) as ShaderMaterial
	var n0 := parent.get_child_count()
	BridgePen.flush(fill, parent, bars, 900.0, false)
	for i in range(n0, parent.get_child_count()):
		var fi := parent.get_child(i) as MeshInstance3D
		fi.visibility_range_begin = SWAP
		fi.custom_aabb = hull[fill.keys()[i - n0]]
		fi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	var lights: Array = d.get("lights", [])
	for i in range(0, lights.size() - 1, 2):                    # je Doppellaterne eine Lichtquelle in Leuchtenhöhe
		var q := (Vector3(lights[i][0], lights[i][1], lights[i][2]) + Vector3(lights[i + 1][0], lights[i + 1][1], lights[i + 1][2])) * 0.5
		add_lamp(xf * (q + Vector3(0, 4.7, 0)))


static var _lamps := {}
static var _lamp_lock := Mutex.new()      # eigene Sperre: light_tile läuft im Hauptfaden und darf nie auf den Bau der Netze (_parts_lock) warten


static func add_lamp(p: Vector3, kind := 1) -> void:
	## kind: Leuchtentyp nach street_lights.gd, 0 LED-Mastleuchte, 1 Kandelaber (2700 K)
	_lamp_lock.lock()
	_lamps[Vector3i(p * 10.0)] = [p, kind]
	_lamp_lock.unlock()


static func light_tile(tile: Tile) -> void:
	## Brückenlaternen der Kachel in den Lichtvorrat der Straßenbeleuchtung geben (street_lights.gd liest Dressing.lamp_heads).
	## Aufgerufen, wenn die Kachel eingehängt wird: Dressing entsteht erst nach den Brücken.
	if tile == null or tile.dressing == null or tile.terrain == null:
		return
	_lamp_lock.lock()
	for l: Array in _lamps.values():
		var p: Vector3 = l[0]
		if tile.terrain.contains(p.x, p.z):
			tile.dressing.lamp_heads.append(p)
			tile.dressing.lamp_kinds.append(int(l[1]))
	_lamp_lock.unlock()


const NO_LAMPS := ["motorway", "motorway_link", "trunk", "trunk_link"]      # ohne Straßenbeleuchtung: Der Mast gehört zur Straße darunter
const CLEAR := 10.0                  # so hoch muss ein Deck über dem Mastfuß liegen (Mast, Leuchte, Fahrbahnplatte), wie in tools/lamp_fill.py


static func lift_lamps(city: Dictionary) -> void:
	## Laternen der Kartendaten, die zu einem Brückendeck gehören, aber auf dem Gelände darunter stehen (stadtweit 54 von 78 Masten
	## im Umkreis der Decks). Sie bekommen Lage und Höhe des Deckrands, an fünfter Stelle steht dann die Deckhöhe. Unten bleibt ein
	## Mast, wenn die nächste Fahrbahn unten näher liegt als die auf dem Deck oder oben eine Straße ohne Beleuchtung verläuft.
	## Umgekehrt stehen einzelne Masten auf einem Deck, obwohl sie am Rand der Straße darunter aufgereiht sind (Bahnbrücken,
	## Autobahn): Sie kommen hinunter oder entfallen, wenn das Deck dafür zu niedrig liegt. Bahnsteigleuchten bleiben, die nächste
	## Straße ist dort über 4 m entfernt.
	var lamps: Array = city.get("lamps", [])
	var off: Array = []
	for bm: Dictionary in city.get("bridge_meshes", []):
		var tris := PackedVector3Array()
		for key: String in ["top", "top_walk", "top_conc"]:
			var t: Array = bm.get(key, [])
			for i in range(0, t.size() - 2, 3):
				tris.append(Vector3(t[i], t[i + 1], t[i + 2]))
		if tris.size() < 3:
			continue
		var bb := Rect2(tris[0].x, tris[0].z, 0, 0)
		for p in tris:
			bb = bb.expand(Vector2(p.x, p.z))
		bb = bb.grow(3.0)
		var segs: Array = []                          # Straßenstücke im Umkreis, erst suchen, wenn ein Mast sie braucht
		for l: Array in lamps:
			var p := Vector2(l[0], l[1])
			if not bb.has_point(p):
				continue
			var q := _deck_point(tris, p)
			var d := Vector2(q.x, q.z).distance_to(p)
			var on := d < 0.05 and absf(q.y - float(l[2])) < 1.0
			if d > 3.0 or (q.y - float(l[2]) < 1.0 and not on):
				continue
			if segs.is_empty():
				segs = _near_roads(city, bb.grow(25.0))
			var up := INF                              # Abstand zum Rand der nächsten Fahrbahn oben und unten
			var down := INF
			var foot := 0.0                            # Höhe der unteren
			var lit := true
			for g: Array in segs:
				var a: Vector2 = g[0]
				var b: Vector2 = g[1]
				var c := Geometry2D.get_closest_point_to_segment(p, a, b)
				var e := c.distance_to(p) - float(g[4])
				if e > 25.0:
					continue
				var y := lerpf(float(g[2]), float(g[3]), clampf(a.distance_to(c) / maxf(a.distance_to(b), 0.01), 0.0, 1.0))
				if absf(y - q.y) < 1.2:
					if e < up:
						up = e
						lit = g[5]
				elif y < q.y and e < down and (g[5] or not on):
					down = e
					foot = y
			if on:
				if down < 2.5 and (down < up or not lit):
					if q.y - foot < CLEAR:
						off.append(l)
					else:
						l[2] = foot
				continue
			if up > 8.0 or up > down or not lit:
				continue
			if d > 0.0:                                 # neben dem Deck: auf die Kappe rücken
				var n := p + (Vector2(q.x, q.z) - p) * (1.0 + 0.4 / d)
				var m := _deck_point(tris, n)
				if Vector2(m.x, m.z).distance_to(n) < 0.05:
					q = m
				l[0] = q.x
				l[1] = q.z
			l[2] = q.y - 0.03
			if l.size() == 3:
				l.append(-1)
			if l.size() == 4:
				l.append(0.0)
			l[4] = q.y
	for l: Array in off:
		lamps.erase(l)


static func _near_roads(city: Dictionary, bb: Rect2) -> Array:
	## Straßenstücke, die das Rechteck berühren: [Anfang, Ende, Höhen an beiden, halbe Breite, beleuchtet]
	var out: Array = []
	for r: Dictionary in city.get("roads", []):
		var pts: Array = r["pts"]
		for i in pts.size() - 1:
			var a := Vector2(pts[i][0], pts[i][1])
			var b := Vector2(pts[i + 1][0], pts[i + 1][1])
			if minf(a.x, b.x) > bb.end.x or maxf(a.x, b.x) < bb.position.x or minf(a.y, b.y) > bb.end.y or maxf(a.y, b.y) < bb.position.y:
				continue
			out.append([a, b, float(pts[i][2]), float(pts[i + 1][2]), float(r["width"]) * 0.5, not String(r["cls"]) in NO_LAMPS])
	return out


static func _deck_point(tris: PackedVector3Array, p: Vector2) -> Vector3:
	## nächster Punkt einer Dreiecksfläche im Grundriss
	var best := Vector3(INF, 0, INF)
	var bd := INF
	for i in range(0, tris.size() - 2, 3):
		var a := Vector2(tris[i].x, tris[i].z)
		var b := Vector2(tris[i + 1].x, tris[i + 1].z)
		var c := Vector2(tris[i + 2].x, tris[i + 2].z)
		var f := (b - a).cross(c - a)
		if absf(f) < 1e-6:
			continue
		var q := p
		if not Geometry2D.point_is_inside_triangle(p, a, b, c):
			q = Geometry2D.get_closest_point_to_segment(p, a, b)
			for o: Vector2 in [Geometry2D.get_closest_point_to_segment(p, b, c), Geometry2D.get_closest_point_to_segment(p, c, a)]:
				if o.distance_squared_to(p) < q.distance_squared_to(p):
					q = o
		var d := q.distance_squared_to(p)
		var v := (q - a).cross(c - a) / f
		var w := (b - a).cross(q - a) / f
		var y := tris[i].y + (tris[i + 1].y - tris[i].y) * v + (tris[i + 2].y - tris[i].y) * w
		if d < bd - 1e-6 or (d < bd + 1e-6 and y > best.y):
			bd = d
			best = Vector3(q.x, y, q.y)
	return best


const SWAP := 66.0                      # Entfernung, bei der Einzelstäbe in die gerechnete Fläche übergehen
const RAIL_CELL := 36.0                 # kleiner als BridgePen.CELL: Der Wechsel liegt sonst bis zu 50 m neben der Zellmitte


static func _cut(line: PackedVector3Array) -> PackedVector3Array:
	## Lange gerade Stücke teilen (bis 170 m am Stück): Eine Zelle reichte sonst weit über ihre 36 m hinaus, und direkt vor
	## der Kamera stand die Fernfläche statt der Stäbe
	var out := PackedVector3Array()
	for i in line.size() - 1:
		var n := maxi(ceili(line[i].distance_to(line[i + 1]) / 12.0), 1)
		for k in n:
			out.append(line[i].lerp(line[i + 1], float(k) / n))
	out.append(line[-1])
	return out


static func _fill_at(fill: Dictionary, p: Vector3) -> BridgePen:
	var cell := Vector2i(floori(p.x / RAIL_CELL), floori(p.z / RAIL_CELL))
	if not fill.has(cell):
		fill[cell] = BridgePen.new()
	return fill[cell]


static func _hulls(inst: Dictionary, fill: Dictionary) -> Dictionary:
	## gemeinsame Hülle aller Bauteile je Zelle
	var out := {}
	for cell in fill:
		var v: PackedVector3Array = (fill[cell] as BridgePen).v
		var bb := AABB(v[0], Vector3.ZERO)
		for p in v:
			bb = bb.expand(p)
		out[cell] = bb.grow(0.4)
	for part: String in inst:
		for cell in inst[part]:
			for xf: Transform3D in inst[part][cell]:
				var bb := AABB(xf.origin, Vector3.ZERO).grow(0.4).expand(xf.origin + xf.basis.y).expand(xf.origin + xf.basis.x * 2.6)
				out[cell] = (out[cell] as AABB).merge(bb) if out.has(cell) else bb
	return out


static func _put(inst: Dictionary, part: String, p: Vector3, xf: Transform3D) -> void:
	## p bestimmt die Zelle. Bei Füllstäben ist das der Anfang ihres Geländerstücks, damit sie mit der Fernfläche wechseln
	var cell := Vector2i(floori(p.x / RAIL_CELL), floori(p.z / RAIL_CELL))
	if not inst.has(part):
		inst[part] = {}
	if not inst[part].has(cell):
		inst[part][cell] = []
	(inst[part][cell] as Array).append(xf)


static var _parts := {}
static var _parts_lock := Mutex.new()


static func _part_mesh(part: String) -> Mesh:
	# Kacheln werden in mehreren Threads gebaut
	_parts_lock.lock()
	if not _parts.has(part):
		_parts[part] = _make_part(part)
	var m: Mesh = _parts[part]
	_parts_lock.unlock()
	return m


static func _make_part(part: String) -> Mesh:
	## Einheitsbauteile: x längs, y hoch (Stab und Pfosten 1 m, über die Instanz gestreckt), z quer
	var pn := BridgePen.new()
	pn.top_y = 1.0
	pn.base_y = 0.0
	var X := Vector3(1, 0, 0)
	var Y := Vector3(0, 1, 0)
	var Z := Vector3(0, 0, 1)
	match part:
		"bar":
			pn.set_part(S_RAIL, 1.0, 0.03)
			_bar(pn, Vector3.ZERO, Y, X * 0.0075, Z * 0.0075)
		"flat":
			pn.set_part(S_RAIL, 1.0, 0.03)
			pn.box(Y * 0.5, X * 0.015, Y * 0.5, Z * 0.006, false)
		"ring":
			pn.set_part(S_CAST, 1.0, 0.03)
			_ring(pn, Vector3.ZERO, X, 0.052, Z * 0.007)
		"post":
			pn.set_part(S_RAIL, 1.0, 0.07)
			pn.box(Y * 0.5, X * 0.007, Y * 0.5, Z * 0.032, false)
		"post_glass":
			pn.set_part(S_RAIL, 1.0, 0.10)
			pn.box(Y * 0.5, X * 0.03, Y * 0.5, Z * 0.05, false)
		"post_cast":
			pn.set_part(S_CAST, 1.0, 0.07)
			pn.box(Y * 0.5, X * 0.032, Y * 0.5, Z * 0.032, false)
		"foot":
			pn.set_part(S_RAIL, 1.0, 0.14)
			pn.box(Y * 0.008, X * 0.07, Y * 0.008, Z * 0.07, false)
			for q: Vector2 in [Vector2(1, 1), Vector2(1, -1), Vector2(-1, 1), Vector2(-1, -1)]:
				pn.box(X * 0.05 * q.x + Z * 0.05 * q.y + Y * 0.024, X * 0.009, Y * 0.012, Z * 0.009, false)
		"foot_cast":
			pn.set_part(S_CAST, 1.0, 0.11)
			pn.box(Y * 0.07, X * 0.055, Y * 0.07, Z * 0.055, false)
		"ball":
			pn.set_part(S_CAST, 1.0, 0.1)
			_ball(pn, Y * 0.055, 0.055)
		"mar_bar":
			_mar_bar(pn)
		"alb_post":
			_alb_post(pn, 10)
		"alb_post_far":
			_alb_post(pn, 6)
		"alb_field":
			_alb_field(pn)
	return pn.mesh()


# --- Geländer der Albertbrücke ----------------------------------------------------------------------------
# Nachguss der Balusterpfosten von 1877, dazwischen Schmiedefelder mit Knaufstäben und Voluten, außen davor die schlichten
# Flachstahlpfosten mit erhöhtem Handlauf der Sanierung (Foto „Albertbrücke nach Sanierung 07“, Wikimedia Commons)

const ALB_PITCH := 1.17
const ALB_PAINT := Color(0.30, 0.31, 0.33)    # Eisenglimmer der Neufassung von 2016
const ALB_Y := 0.0                       # die Geländerhöhe der Kartendaten ist hier die Gehwegoberfläche


static func _is_alb(r: Array) -> bool:
	return r.size() > 6 and String(r[6]).to_lower() == "#2a2e36" and BridgeMasonry.style_at(Vector3(r[0], r[4], r[1])) == BridgeMasonry.ST_ALBERT


static func _alb_cut(rails: Array) -> Dictionary:
	## Geländer der Albertbrücke an den großen Kanzeln auftrennen: Dort steht eine steinerne Brüstung mit eckigem Grundriss
	## statt des Halbkreises der Kartendaten. posts = [Pfeilerlage, Seite, Anfang, Ende] mit Gehweghöhe
	const HALF := 4.3
	var out: Array = []
	var ends := {}
	for r: Array in rails:
		if not _is_alb(r):
			out.append(r)
			continue
		var a := Vector3(r[0], r[4], r[1])
		var b := Vector3(r[2], r[4], r[3])
		var s0 := BridgeMasonry.alb_st(a)
		var s1 := BridgeMasonry.alb_st(b)
		var keep: Array[Vector2] = [Vector2(0.0, 1.0)]
		for sp: float in BridgeMasonry.ALB_KANZELN:
			var ds := s1.x - s0.x
			if absf(s0.x - sp) < HALF and absf(s1.x - sp) < HALF:
				keep.clear()
				break
			if absf(ds) < 0.05:
				continue
			var f0 := (sp - HALF - s0.x) / ds
			var f1 := (sp + HALF - s0.x) / ds
			for e: Array in [[f0, 0], [f1, 1]]:
				if e[0] >= 0.0 and e[0] <= 1.0 and absf(s0.y) > 9.0:
					ends["%.0f|%d|%d" % [sp, int(signf(s0.y)), e[1]]] = a.lerp(b, e[0])
			var lo := minf(f0, f1)
			var hi := maxf(f0, f1)
			var nxt: Array[Vector2] = []
			for v in keep:
				if hi <= v.x or lo >= v.y:
					nxt.append(v)
					continue
				if lo > v.x:
					nxt.append(Vector2(v.x, lo))
				if hi < v.y:
					nxt.append(Vector2(hi, v.y))
			keep = nxt
		for v in keep:
			var p := a.lerp(b, v.x)
			var q := a.lerp(b, v.y)
			var e := r.duplicate()
			e[0] = p.x
			e[1] = p.z
			e[2] = q.x
			e[3] = q.z
			out.append(e)
	var posts: Array = []
	for sp: float in BridgeMasonry.ALB_KANZELN:
		for sd: int in [-1, 1]:
			var k := "%.0f|%d|" % [sp, sd]
			if ends.has(k + "0") and ends.has(k + "1"):
				posts.append([sp, sd, ends[k + "0"], ends[k + "1"]])
	return {"rails": out, "posts": posts}


static func _alb_balconies(parent: Node3D, posts: Array, faces: PackedVector3Array, kap: Dictionary) -> void:
	## Kanzeln mit Boden, Brüstung, eingestellten Gusspfosten, aufgesetztem Handlauf und Kollision
	var stone := {}
	var pens := {}
	var up := Vector3.UP
	for e: Array in posts:
		var a: Vector3 = e[2]
		var b: Vector3 = e[3]
		var t := Vector3(b.x - a.x, 0, b.z - a.z).normalized()
		var o := Vector3(-BridgeMasonry.ALB_AXIS[3], 0, BridgeMasonry.ALB_AXIS[2]) * float(e[1])
		o = (o - t * o.dot(t)).normalized()
		var p := (a + b) * 0.5 - up * 0.14
		BridgeMasonry.alb_balcony(stone, kap, p, t, o)
		# Boden in der Neigung des Gehwegs, hinten an dessen Kante
		var slope := (b.y - a.y) / a.distance_to(b)
		var fl := PackedVector3Array()
		for v: Vector2 in [Vector2(-4.3, -0.10), Vector2(-4.3, 0.02), Vector2(-1.25, 2.68), Vector2(1.25, 2.68), Vector2(4.3, 0.02), Vector2(4.3, -0.10)]:
			fl.append(p + t * v.x + o * v.y + up * (0.15 + slope * v.x))
		var pk := BridgePen.at(stone, p)
		pk.set_part(BridgeMasonry.K_FLOOR, 1.0)
		pk.top_y = p.y + 1.2
		pk.base_y = p.y - 9.0
		for k in range(1, 5):
			pk.tri(fl[0], fl[k], fl[k + 1], up, t, Vector2.ZERO, Vector2((fl[k] - fl[0]).dot(t), (fl[k] - fl[0]).dot(o)), Vector2((fl[k + 1] - fl[0]).dot(t), (fl[k + 1] - fl[0]).dot(o)))
			faces.append_array([fl[0], fl[k], fl[k + 1]])
		var path := BridgeMasonry.alb_path(p, t, o)
		var hv := up * 1.42
		for k in path.size() - 1:
			faces.append_array([path[k], path[k + 1], path[k + 1] + hv, path[k], path[k + 1] + hv, path[k] + hv])
		# Handlauf auf kurzen Stützen, in jeder Einschwingung zwei Gusspfosten
		var sd := BridgePen.miter(path, 1.0)
		if sd[1].dot(o) < 0.0:
			for k in sd.size():
				sd[k] = -sd[k]
		var pn := BridgePen.at(pens, p)
		pn.top_y = p.y + 1.6
		pn.base_y = p.y
		pn.set_part(S_RAIL, 1.0, 0.05)
		pn.sweep(path, sd, PackedVector2Array([Vector2(-0.10, 1.41), Vector2(-0.10, 1.43), Vector2(-0.16, 1.43), Vector2(-0.16, 1.41)]), true, 0.0, 0.0)
		var xf: Array = []
		for k in 3:
			var ft := (path[k + 1] - path[k]).normalized()
			var fo := ft.cross(up)
			if fo.dot(o) < 0.0:
				fo = -fo
			var m := (path[k] + path[k + 1]) * 0.5
			for x: float in ([-1.85, -1.07, -0.5, 0.5, 1.07, 1.85] if k != 1 else [-1.1, 0.0, 1.1]):
				var h0 := BridgeMasonry.ALB_DIP if k != 1 and absf(x) < 1.0 else 1.22
				pn.box(m + ft * x - fo * 0.13 + up * (h0 + 1.41) * 0.5, ft * 0.012, up * (1.41 - h0) * 0.5, fo * 0.020, false)
			if k != 1:
				for x: float in [-0.22, 0.22]:
					xf.append(Transform3D(Basis(ft, up, ft.cross(up)).scaled_local(Vector3.ONE * 0.64), m + ft * x - fo * 0.13 + up * BridgeMasonry.ALB_DIP))
		var inst := MultiMesh.new()
		RenderUtil.fill_multimesh(inst, xf)
		inst.mesh = _part_mesh("alb_post")
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = inst
		mi.material_override = steel(ALB_PAINT)
		mi.visibility_range_end = 260.0
		parent.add_child(mi)
		if absf(float(e[0])) < 1.0:
			_alb_signs(parent, pens, p, t, o)
	BridgePen.flush(stone, parent, BridgeMasonry.material(), 2200.0)
	BridgePen.flush(pens, parent, steel(ALB_PAINT), 420.0)


static func _alb_signs(parent: Node3D, pens: Dictionary, p: Vector3, t: Vector3, o: Vector3) -> void:
	## Schifffahrtszeichen der Stromöffnung nördlich des Mittelpfeilers (Foto vom 3. Juli 2018): rot-weiße Rauten an beiden
	## Rändern der Durchfahrt, die weiße Hälfte zeigt zur Fahrrinne, dazu ein Ausleger mit Radarreflektor
	var up := Vector3.UP
	var ax := Vector3(BridgeMasonry.ALB_AXIS[2], 0, BridgeMasonry.ALB_AXIS[3])
	var wall := p - o * (BridgeMasonry.ALB_IN - 0.02)
	var paint := [{}, {}]
	var pn := BridgePen.at(pens, p)
	pn.set_part(S_RAIL, 1.0, 0.05)
	for q: Array in [[-5.2, -1.0], [-33.4, 1.0]]:
		var m := wall + ax * float(q[0]) + o * 0.24 - up * 2.35
		const R := 0.66
		for h in 2:
			var bp := BridgePen.at(paint[h], m)
			var sd := ax * float(q[1]) * (1.0 if h == 1 else -1.0)      # 0 rot, 1 weiß zur Fahrrinne
			for f: float in [1.0, -1.0]:
				var b := m + o * 0.012 * f
				bp.tri(b - up * R, b + up * R, b + sd * R, o * f, t, Vector2.ZERO, Vector2(0, 1), Vector2(1, 0))
		pn.box(m - o * 0.12 + up * 0.25, ax * 0.03, up * 0.03, o * 0.11)
		pn.box(m - o * 0.12 - up * 0.25, ax * 0.03, up * 0.03, o * 0.11)
	var a := wall + ax * -7.2 - up * 3.1
	var d := (o * 0.90 + up * 0.44).normalized()
	BridgeMasonry._tube(pn, PackedVector3Array([a, a + d * 5.5]), 0.075, 8)
	BridgeMasonry._tube(pn, PackedVector3Array([a + d * 5.4, a + d * 10.5]), 0.052, 8)
	pn.box(a + o * 0.03, ax * 0.16, up * 0.16, o * 0.03)
	var tip := a + d * 10.75
	for w: Array in [[ax, up, o], [up, o, ax], [o, ax, up]]:
		pn.box(tip, (w[0] as Vector3) * 0.36, (w[1] as Vector3) * 0.36, (w[2] as Vector3) * 0.004)
	for sg: float in [-1.0, 1.0]:
		BridgeMasonry._tube(pn, PackedVector3Array([a + ax * 2.6 * sg + up * 1.9, a + d * 6.0]), 0.007, 3)
	for h in 2:
		BridgePen.flush(paint[h], parent, BridgeMasonry.sign_material(h), 700.0)


static func _alb_post(pn: BridgePen, ns: int) -> void:
	pn.set_part(S_CAST, 1.0, 0.1)
	pn.top_y = 1.17
	var prof: Array = [[0.080, 0.0], [0.088, 0.02], [0.088, 0.05], [0.066, 0.075], [0.090, 0.12], [0.072, 0.165], [0.062, 0.18], [0.086, 0.225], [0.064, 0.27], [0.092, 0.315],
		[0.108, 0.37], [0.098, 0.43], [0.070, 0.462], [0.092, 0.475], [0.092, 0.50], [0.072, 0.515], [0.047, 0.79], [0.058, 0.80], [0.058, 0.82], [0.042, 0.835], [0.040, 0.875],
		[0.066, 0.915], [0.094, 0.935], [0.094, 0.95], [0.050, 0.962], [0.030, 0.985], [0.046, 1.02], [0.050, 1.055], [0.040, 1.105], [0.018, 1.145], [0.0, 1.155]]
	if ns < 8:
		prof = [[0.085, 0.0], [0.085, 0.24], [0.108, 0.37], [0.085, 0.49], [0.047, 0.79], [0.042, 0.87], [0.094, 0.94], [0.032, 0.98], [0.050, 1.05], [0.0, 1.155]]
	var pv := PackedVector2Array()
	for v: Array in prof:
		pv.append(Vector2(v[0], v[1]))
	BridgeMasonry._lathe(pn, Vector3.ZERO, pv, ns)


static func _alb_field(pn: BridgePen) -> void:
	## Ein Feld ohne die durchlaufenden Gurte: x längs (0 bis ALB_PITCH, Pfosten bei 0), z zur Außenseite
	var X := Vector3(1, 0, 0)
	var Y := Vector3(0, 1, 0)
	var Z := Vector3(0, 0, 1)
	pn.set_part(S_RAIL, 1.0, 0.03)
	pn.top_y = 1.3
	for x: float in [0.25, 0.92]:
		pn.box(X * x + Y * 0.45, X * 0.017, Y * 0.45, Z * 0.006, false)
		# Pfosten des erhöhten Handlaufs auf Fußplatte
		pn.box(X * x + Y * 0.635 + Z * 0.055, X * 0.020, Y * 0.635, Z * 0.011, false)
		pn.box(X * x + Y * 0.008 + Z * 0.060, X * 0.075, Y * 0.008, Z * 0.050, false)
	for k in 4:
		var c := X * (0.384 + 0.134 * k)
		_bar(pn, c + Y * 0.09, c + Y * 0.845, X * 0.0085, Z * 0.0085)
		_ball(pn, c + Y * 0.858, 0.023, 6, 4)
	for m: Array in [[0.25, -1.0], [0.92, 1.0]]:
		for q: Array in [[0.77, -1.0], [0.40, 1.0], [0.37, -1.0]]:
			# Volute: vom Rahmenstab weg und in sich eingerollt. q = (Ansatzhöhe, nach oben oder unten)
			var line := PackedVector3Array()
			for k in 9:
				var a := TAU * 1.15 * float(k) / 8.0
				var rad := lerpf(0.062, 0.012, float(k) / 8.0)
				line.append(Vector3(float(m[0]) + float(m[1]) * (0.082 - cos(a) * rad), float(q[0]) + float(q[1]) * (0.115 + sin(a) * rad), 0))
			line.insert(0, Vector3(float(m[0]) + float(m[1]) * 0.010, float(q[0]), 0))
			BridgeMasonry._tube(pn, line, 0.0075, 3)


static func _rail_albert(line: PackedVector3Array, pens: Dictionary, inst: Dictionary, fill: Dictionary, kap: Dictionary) -> void:
	var up := Vector3.UP
	var out_s := signf(BridgeMasonry.alb_st(line[line.size() / 2]).y)
	var lat := Vector3(-BridgeMasonry.ALB_AXIS[3], 0, BridgeMasonry.ALB_AXIS[2]) * out_s
	# Laufrichtung so drehen, dass t × oben nach außen zeigt: Die Felder sind nicht spiegelbildlich
	if (line[line.size() - 1] - line[0]).cross(up).dot(lat) < 0.0:
		line = line.duplicate()
		line.reverse()
	var side := BridgePen.miter(line, 1.0)
	if side[0].dot((line[1] - line[0]).cross(up)) < 0.0:
		for k in side.size():
			side[k] = -side[k]
	var s := 0.0
	var arc := PackedFloat32Array([0.0])
	# Gurte und Handlauf laufen durch, am Postament verschwinden sie im Stein. [Mitte quer, Mitte hoch, halbe Breite, halbe Dicke]
	var belts := [[0.0, 0.905, 0.024, 0.005], [0.0, 0.79, 0.013, 0.005], [0.0, 0.47, 0.013, 0.005], [0.0, 0.395, 0.013, 0.005], [0.0, 0.09, 0.013, 0.005], [0.055, 1.28, 0.030, 0.010]]
	for i in line.size() - 1:
		var a := line[i]
		var b := line[i + 1]
		var L := a.distance_to(b)
		arc.append(s + L)
		if L < 0.02:
			continue
		var two := PackedVector3Array([a, b])
		var sdv := PackedVector3Array([side[i], side[i + 1]])
		var t := (b - a) / L
		var o := t.cross(up).normalized()
		# Randstreifen aus Beton, bündig mit den Granitplatten
		var pk := BridgePen.at(kap, a)
		pk.top_y = a.y + 0.22
		pk.base_y = a.y - 30.0
		pk.set_part(BridgeMasonry.K_SLAB, 1.0)
		pk.sweep(two, sdv, PackedVector2Array([Vector2(0.30, ALB_Y - 0.03), Vector2(0.28, ALB_Y + 0.008), Vector2(-0.16, ALB_Y + 0.012), Vector2(-0.17, ALB_Y - 0.03)]), false, s, 0.0)
		var pn := BridgePen.at(pens, a)
		pn.top_y = a.y + 1.45
		pn.base_y = a.y
		pn.set_part(S_RAIL, 1.0, 0.05)
		for v: Array in belts:
			var y: float = ALB_Y + float(v[1])
			var z: float = v[0]
			var w: float = v[2]
			var d: float = v[3]
			pn.sweep(two, sdv, PackedVector2Array([Vector2(z + w, y - d), Vector2(z + w, y + d), Vector2(z - w, y + d), Vector2(z - w, y - d)]), true, s, 0.0)
		var fp := _fill_at(fill, a)
		fp.top_y = a.y + 1.1
		fp.base_y = a.y
		var f0 := ALB_Y + 0.09
		var f1 := ALB_Y + 0.86
		fp.quad(a + up * f0, b + up * f0, b + up * f1, a + up * f1, o, t, Vector2(s, 0), Vector2(s + L, 0), Vector2(s + L, f1 - f0), Vector2(s, f1 - f0))
		s += L
	# Felder: Pfosten auf der Linie, dazwischen gerade Stücke. Die Teilung passt sich der Länge an, damit kein Rest bleibt.
	var n := maxi(1, roundi(s / ALB_PITCH))
	var pts := PackedVector3Array()
	var i := 0
	for k in n + 1:
		var d := s * float(k) / float(n)
		while i < line.size() - 2 and arc[i + 1] < d:
			i += 1
		pts.append(line[i].lerp(line[i + 1], clampf((d - arc[i]) / maxf(arc[i + 1] - arc[i], 0.001), 0.0, 1.0)) + up * ALB_Y)
	for k in n + 1:
		if _at_bay(pts[k], 1.30):
			continue
		var e := pts[mini(k + 1, n)] - pts[maxi(k, 1) - 1]
		var t := Vector3(e.x, 0, e.z).normalized()
		var xf := Transform3D(Basis(t, up, t.cross(up)), pts[k])
		_put(inst, "alb_post", pts[k], xf)
		_put(inst, "alb_post_far", pts[k], xf)
	for k in n:
		if _at_bay((pts[k] + pts[k + 1]) * 0.5, 0.75):
			continue
		var x := (pts[k + 1] - pts[k]) / ALB_PITCH
		var fl := Vector3(x.x, 0, x.z).normalized()
		_put(inst, "alb_field", pts[k], Transform3D(Basis(x, up, fl.cross(up)), pts[k]))


# --- Geländer der Marienbrücke ----------------------------------------------------------------------------
# Flache Pfosten, Rohrhandlauf und darunter mit Abstand ein Gitter aus eng stehenden Gussstäben mit Knoten, die oben und
# unten durch kleine Bögen verbunden sind (Fotos vom 20. Mai 2026 und 4. September 2025, Wikimedia Commons)

const MAR_STEP := 0.132
const MAR_LO := 0.16
const MAR_HI := 0.90


static func _mar_bar(pn: BridgePen) -> void:
	## Stab in wahrer Höhe, dazu die Bogenhälften nach rechts zum Nachbarstab
	var X := Vector3(1, 0, 0)
	var Y := Vector3(0, 1, 0)
	var Z := Vector3(0, 0, 1)
	pn.set_part(S_RAIL, 1.0, 0.03)
	pn.top_y = 1.15
	_bar(pn, Y * MAR_LO, Y * MAR_HI, X * 0.0085, Z * 0.0065)
	for y: float in [0.31, 0.55]:
		# Knoten: Doppelpyramide
		var c := Y * y
		for sg: float in [-1.0, 1.0]:
			for k in 4:
				var a := (X * cos(TAU * k / 4.0) + Z * sin(TAU * k / 4.0)) * 0.021
				var b := (X * cos(TAU * (k + 1) / 4.0) + Z * sin(TAU * (k + 1) / 4.0)) * 0.021
				var tip := Y * 0.032 * sg
				pn.tri(c + a, c + b, c + tip, (a + b + tip).normalized(), (b - a).normalized(), Vector2.ZERO, Vector2(0.03, 0), Vector2(0.015, 0.03))
	for e: Array in [[MAR_HI, -1.0], [MAR_LO, 1.0]]:
		var m := X * MAR_STEP * 0.5 + Y * (float(e[0]) + float(e[1]) * MAR_STEP * 0.5)
		for k in 6:
			var d0 := X * cos(PI * k / 6.0) - Y * float(e[1]) * sin(PI * k / 6.0)
			var d1 := X * cos(PI * (k + 1) / 6.0) - Y * float(e[1]) * sin(PI * (k + 1) / 6.0)
			for sg: float in [-1.0, 1.0]:
				pn.quad(m + d0 * 0.066 + Z * 0.006 * sg, m + d1 * 0.066 + Z * 0.006 * sg, m + d1 * 0.050 + Z * 0.006 * sg, m + d0 * 0.050 + Z * 0.006 * sg, Z * sg, (d1 - d0).normalized(),
					Vector2.ZERO, Vector2(0.03, 0), Vector2(0.03, 0.02), Vector2(0, 0.02))


static func _rail_marien(line: PackedVector3Array, pens: Dictionary, inst: Dictionary, fill: Dictionary, kap: Dictionary) -> void:
	const POST := 2.2
	const TOP := 1.12
	var up := Vector3.UP
	var side := BridgePen.miter(line, 1.0)
	var hand := PackedVector2Array()
	for k in 10:
		var a := TAU * float(k) / 10.0 - PI * 0.5
		hand.append(Vector2(cos(a) * 0.032, TOP + sin(a) * 0.032))
	var s := 0.0
	var acc := 0.10
	var bar := 0.03
	for i in line.size() - 1:
		var a := line[i]
		var b := line[i + 1]
		var L := a.distance_to(b)
		if L < 0.02:
			continue
		var t := (b - a) / L
		var o := t.cross(up).normalized()
		var two := PackedVector3Array([a, b])
		var sdv := PackedVector3Array([side[i], side[i + 1]])
		# niedriger Randstreifen auf der Gesimsplatte statt einer hohen Kappe
		var pk := BridgePen.at(kap, a)
		pk.top_y = a.y + 0.10
		pk.base_y = a.y - 30.0
		pk.set_part(BridgeMasonry.K_SLAB, 1.0)
		pk.sweep(two, sdv, PackedVector2Array([Vector2(0.18, -0.20), Vector2(0.18, 0.05), Vector2(0.16, 0.065), Vector2(-0.16, 0.065), Vector2(-0.18, 0.05), Vector2(-0.18, -0.20)]), true, s, 0.0)
		var pn := BridgePen.at(pens, a)
		pn.top_y = a.y + TOP
		pn.base_y = a.y
		pn.set_part(S_RAIL, 1.0, 0.08)
		pn.sweep(two, sdv, hand, true, s, 0.0, true)
		for y: float in [MAR_LO, MAR_HI]:
			pn.sweep(two, sdv, PackedVector2Array([Vector2(0.017, y - 0.005), Vector2(0.017, y + 0.005), Vector2(-0.017, y + 0.005), Vector2(-0.017, y - 0.005)]), true, s, 0.0)
		while acc <= L:
			var p := a + t * acc + up * 0.06
			_put(inst, "post", p, Transform3D(Basis(t, up * (TOP - 0.08), o), p))
			_put(inst, "foot", p, Transform3D(Basis(t, up, o), p))
			acc += POST
		acc -= L
		var fp := _fill_at(fill, a)
		fp.top_y = a.y + TOP
		fp.base_y = a.y
		fp.quad(a + up * MAR_LO, b + up * MAR_LO, b + up * MAR_HI, a + up * MAR_HI, o, t, Vector2(s, 0), Vector2(s + L, 0), Vector2(s + L, MAR_HI - MAR_LO), Vector2(s, MAR_HI - MAR_LO))
		while bar <= L:
			var p := a + t * bar
			_put(inst, "mar_bar", a, Transform3D(Basis(t, up, o), p))
			bar += MAR_STEP
		bar -= L
		s += L


static func _at_bay(p: Vector3, half: float) -> bool:
	## steht die Stelle in einem der Postamente über den Pfeilern der Albertbrücke?
	var q := BridgeMasonry.alb_st(p).x
	for sp: float in BridgeMasonry.ALB_PIERS:
		if absf(q - sp) < half:
			return true
	return false


static func _close(pn: BridgePen, line: PackedVector3Array, side: PackedVector3Array, prof: PackedVector2Array) -> void:
	## Stirnflächen an beiden Enden: Kappe und Rohre waren dort hohl
	for e: int in [0, line.size() - 1]:
		var t := (line[0] - line[1]) if e == 0 else (line[e] - line[e - 1])
		t = Vector3(t.x, 0.0, t.z).normalized()
		var o := side[e].normalized()
		var p: Array[Vector3] = []
		for q in prof:
			p.append(line[e] + side[e] * q.x + Vector3.UP * q.y)
		for k in range(1, prof.size() - 1):
			pn.tri(p[0], p[k], p[k + 1], t, o, prof[0], prof[k], prof[k + 1])


static func _rail_line(line: PackedVector3Array, h: float, glass: bool, ornate: bool, pens: Dictionary, inst: Dictionary, fill: Dictionary, gls: Dictionary, kap: Dictionary, tube := false) -> void:
	var side := BridgePen.miter(line, 1.0)
	var y0 := 0.22
	var top := h + 0.22
	var post := 2.0 if not ornate else 2.4
	# Kappe mit Wassernase und leicht geneigter Oberseite
	var kp := PackedVector2Array([Vector2(0.17, -0.22), Vector2(0.17, 0.19), Vector2(0.145, 0.215), Vector2(-0.145, 0.225), Vector2(-0.17, 0.20), Vector2(-0.17, -0.22)])
	# Handlauf: ovales Rohr; Gurte: Flachstahl
	var hand := PackedVector2Array()
	for k in 10:
		var a := TAU * float(k) / 10.0 - PI * 0.5
		hand.append(Vector2(cos(a) * 0.038, top - 0.028 + sin(a) * 0.026))
	var frieze := 0.20 if ornate else 0.0
	var belts := [y0 + 0.10, top - 0.11]
	if ornate:
		belts = [y0 + 0.09, top - 0.11 - frieze, top - 0.09]
	var pipe := PackedVector2Array()
	if tube:
		belts = []
		for k in 8:
			pipe.append(Vector2.from_angle(TAU * float(k) / 8.0 - PI * 0.5) * 0.021)
	var s := 0.0
	var acc := 0.0
	var bar_acc := 0.06
	var stone_acc := 0.0
	var up := Vector3.UP
	var f0 := y0 + 0.10
	var f1 := top - 0.11
	if line.size() > 1:
		var pk := BridgePen.at(kap, line[0])
		pk.top_y = line[0].y + 0.22
		pk.base_y = line[0].y - 30.0
		pk.set_part(BridgeMasonry.K_SLAB if ornate else C_KAPPE, 1.0)
		_close(pk, line, side, kp)
		var pn := BridgePen.at(pens, line[0])
		pn.top_y = line[0].y + top
		pn.base_y = line[0].y
		pn.set_part(S_RAIL, 1.0, 0.08)
		_close(pn, line, side, hand)
	for i in line.size() - 1:
		var a := line[i]
		var b := line[i + 1]
		var L := a.distance_to(b)
		if L < 0.02:
			continue
		var t := (b - a) / L
		var o := t.cross(Vector3.UP).normalized()
		var two := PackedVector3Array([a, b])
		var sdv := PackedVector3Array([side[i], side[i + 1]])
		var pk := BridgePen.at(kap, a)
		pk.top_y = a.y + 0.22
		pk.base_y = a.y - 30.0
		pk.set_part(BridgeMasonry.K_SLAB if ornate else C_KAPPE, 1.0)
		pk.sweep(two, sdv, kp, true, s, 0.0)
		var pn := BridgePen.at(pens, a)
		pn.top_y = a.y + top
		pn.base_y = a.y
		pn.set_part(S_RAIL, 1.0, 0.08)
		pn.sweep(two, sdv, hand, true, s, 0.0, true)
		for y: float in belts:
			var bp := PackedVector2Array([Vector2(0.02, y - 0.006), Vector2(0.02, y + 0.006), Vector2(-0.02, y + 0.006), Vector2(-0.02, y - 0.006)])
			pn.sweep(two, sdv, bp, true, s, 0.0)
		if tube:
			for f: float in [0.36, 0.69]:
				var pp := PackedVector2Array()
				for q in pipe:
					pp.append(q + Vector2(0.0, lerpf(y0, top, f)))
				pn.sweep(two, sdv, pp, true, s, 0.0, true)
		var ph := top - 0.05 - y0
		while acc <= L:
			var p := a + t * acc + up * y0
			_put(inst, "post_cast" if ornate else ("post_glass" if glass or tube else "post"), p, Transform3D(Basis(t, up * ph, o), p))
			_put(inst, "foot_cast" if ornate else "foot", p, Transform3D(Basis(t, up, o), p))
			if ornate:
				_put(inst, "ball", p, Transform3D(Basis(t, up, o), p + up * (top - y0)))
			acc += post
		acc -= L
		if tube:
			s += L
			continue
		if glass:
			var gp := BridgePen.at(gls, a)
			gp.quad(a + up * (y0 + 0.06), b + up * (y0 + 0.06), b + up * (top - 0.06), a + up * (top - 0.06), o, t, Vector2(0, 0), Vector2(L, 0), Vector2(L, 1), Vector2(0, 1))
			s += L
			continue
		# ferne Füllung
		var fp := _fill_at(fill, a)
		fp.top_y = a.y + top
		fp.base_y = a.y
		fp.quad(a + up * f0, b + up * f0, b + up * f1, a + up * f1, o, t, Vector2(s, 0), Vector2(s + L, 0), Vector2(s + L, f1 - f0), Vector2(s, f1 - f0))
		# nahe Füllung: einzelne Stäbe Ø 14 mm alle 12 cm
		while bar_acc <= L:
			var p := a + t * bar_acc
			_put(inst, "bar", a, Transform3D(Basis(t, up * (f1 - frieze - f0), o), p + up * f0))
			if ornate:
				_put(inst, "ring", a, Transform3D(Basis(t, up, o), p + up * (f1 - frieze * 0.5)))
			bar_acc += 0.12
		bar_acc -= L
		# Sandsteinpostamente der Gussgeländer
		if ornate:
			while stone_acc <= L:
				var p := a + t * stone_acc
				var sn := BridgePen.at(kap, p)
				sn.top_y = p.y + top + 0.2
				sn.base_y = p.y
				sn.set_part(BridgeMasonry.K_SLAB, 1.0)
				sn.box(p + up * ((top + 0.06) * 0.5), t * 0.27, up * ((top + 0.06) * 0.5), o * 0.25, false)
				sn.box(p + up * (top + 0.12), t * 0.33, up * 0.07, o * 0.31)
				sn.box(p + up * 0.14, t * 0.31, up * 0.14, o * 0.29, false)
				stone_acc += 9.6
			stone_acc -= L
		s += L


static func _bar(pn: BridgePen, a: Vector3, b: Vector3, x: Vector3, z: Vector3) -> void:
	## Vierkantstab mit runden Normalen (wirkt als Rundstab, nur 8 Dreiecke)
	var c := [x + z, x - z, -x - z, -x + z]
	for k in 4:
		var p: Vector3 = c[k]
		var q: Vector3 = c[(k + 1) % 4]
		var np := p.normalized()
		var nq := q.normalized()
		pn.quad_n(a + p, a + q, b + q, b + p, np, nq, nq, np, (q - p).normalized(), Vector2(0, 0), Vector2(0.02, 0), Vector2(0.02, a.distance_to(b)), Vector2(0, a.distance_to(b)), pn.color, pn.color, pn.color, pn.color)


static func _ring(pn: BridgePen, c: Vector3, t: Vector3, r: float, z: Vector3) -> void:
	const N := 10
	for k in N:
		var a0 := TAU * float(k) / N
		var a1 := TAU * float(k + 1) / N
		var d0 := t * cos(a0) + Vector3.UP * sin(a0)
		var d1 := t * cos(a1) + Vector3.UP * sin(a1)
		pn.quad_n(c + d0 * r - z, c + d1 * r - z, c + d1 * r + z, c + d0 * r + z, d0, d1, d1, d0, (d1 - d0).normalized(), Vector2.ZERO, Vector2(0.03, 0), Vector2(0.03, 0.02), Vector2(0, 0.02), pn.color, pn.color, pn.color, pn.color)
		var zn := z.normalized()
		for sg: float in [1.0, -1.0]:
			pn.quad(c + d0 * r + z * sg, c + d1 * r + z * sg, c + d1 * (r - 0.012) + z * sg, c + d0 * (r - 0.012) + z * sg, zn * sg, (d1 - d0).normalized(), Vector2.ZERO, Vector2(0.03, 0), Vector2(0.03, 0.012), Vector2(0, 0.012))


static func _ball(pn: BridgePen, c: Vector3, r: float, NU := 10, NV := 6) -> void:
	for j in NV:
		var p0 := PI * float(j) / NV - PI * 0.5
		var p1 := PI * float(j + 1) / NV - PI * 0.5
		for k in NU:
			var a0 := TAU * float(k) / NU
			var a1 := TAU * float(k + 1) / NU
			var n00 := Vector3(cos(a0) * cos(p0), sin(p0), sin(a0) * cos(p0))
			var n10 := Vector3(cos(a1) * cos(p0), sin(p0), sin(a1) * cos(p0))
			var n11 := Vector3(cos(a1) * cos(p1), sin(p1), sin(a1) * cos(p1))
			var n01 := Vector3(cos(a0) * cos(p1), sin(p1), sin(a0) * cos(p1))
			pn.quad_n(c + n00 * r, c + n10 * r, c + n11 * r, c + n01 * r, n00, n10, n11, n01, Vector3(-sin(a0), 0, cos(a0)), Vector2.ZERO, Vector2(0.05, 0), Vector2(0.05, 0.05), Vector2(0, 0.05), pn.color, pn.color, pn.color, pn.color)
