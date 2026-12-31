extends RefCounted
## Pflanzbeete in Parkanlagen (assets/models/vegetation/beete.json): niedrige geschnittene Kante am Umriss, Sommerblumen in
## Reihen und einfarbigen Feldern auf dunkler Erde, dazwischen einzelne Formgehölze.
##
## Umrisse und Gehölze sind am Luftbild gemessen. Es stammt aus dem Vorfrühling und zeigt nur Erde: Art, Verteilung und Farben
## der Blumen (Gelb, Violett, Rot, Weiß) sind eine Annahme, ebenso die Art der Gehölze.

const Gaerten := preload("res://scripts/park_gardens.gd")
const KANTE := Vector2(0.31, 0.32)             # Höhe und Dicke der geschnittenen Kante
const RAND := 0.42                            # so weit bleiben die Blumen vom Umriss weg
const REIHE := 0.21                            # Abstand der Pflanzreihen; die Polster sind breiter, das Beet schließt sich
const PFLANZE := 0.22                          # Abstand in der Reihe
const FELD := 2.6                              # Länge eines Farbfelds
const SAUM := 0.50                             # Breite der gelben Einfassung
const ERDE := 0.03                             # die Beeterde liegt so weit über dem Gelände
const SICHT := 130.0

static var _daten = null
static var _erdstoff: ShaderMaterial


static func daten() -> Array:
	if _daten == null:
		var f := TreeModels.DIR + "beete.json"
		_daten = JSON.parse_string(FileAccess.get_file_as_string(f))["beete"] if FileAccess.file_exists(f) else []
	return _daten


static func release() -> void:
	_erdstoff = null


## Beete einer Kachel. Läuft im Kachel-Thread (dressing.gd _trees), bevor der Knoten im Szenenbaum hängt
static func build(eltern: Node3D, t: Terrain) -> void:
	for b: Dictionary in daten():
		if t.contains(float(b["umriss"][0][0]), float(b["umriss"][0][1])):
			beet(eltern, t, b)


## Ein Beet mit grüner Kante: {name, umriss [[x, z], …], gehoelze [[x, z], …], rasen [[x, z], …], rund}, gehoelze und rasen dürfen fehlen.
## rasen = Umriss der Rasenfläche um das Beet: Unter Baumkronen gälte sie sonst als Waldboden mit Farn und Kraut. Mit rund = true liegen
## die Farben in Ringen, sonst in Feldern entlang der Formgehölze. Auch für andere Parks gedacht, Aufruf im Kachel-Thread vor GroundCover.add_terrain
static func beet(eltern: Node3D, t: Terrain, b: Dictionary) -> void:
	var ring := PackedVector2Array()
	for p: Array in b["umriss"]:
		ring.append(Vector2(p[0], p[1]))
	var knoten := Node3D.new()
	knoten.name = "Beet_" + String(b["name"]).replace(" ", "_")
	eltern.add_child(knoten)
	# Der Waldrand kann daneben liegen: In das Beet wächst nichts von selbst
	if b.has("rasen"):
		GroundCover.haeuser_sperren(t, [[b["rasen"]]], Color(1, 0, 1))
	GroundCover.haeuser_sperren(t, [[b["umriss"]]])
	_erde(knoten, t, ring)
	# Mittellinie der Kante: halbe Dicke innerhalb des Umrisses
	for linie: PackedVector2Array in Geometry2D.offset_polygon(ring, -KANTE.y * 0.5):
		linie.append(linie[0])
		# am gemeinsamen Knoten der Kachel, damit nicht jedes Beet seine eigene Verwaltung mitbringt
		Gaerten.hecken(eltern, t, [{"art": "buchs", "hoehe": KANTE.x, "breite": KANTE.y, "punkte": Array(linie).map(func(p: Vector2) -> Array: return [p.x, p.y])}], 140.0)
	var gehoelze := PackedVector2Array()
	for p: Array in b.get("gehoelze", []):
		gehoelze.append(Vector2(p[0], p[1]))
	if not gehoelze.is_empty():
		_gehoelze(knoten, t, gehoelze)
	_blumen(knoten, t, ring, gehoelze, b.get("rund", false))


static func _boden(t: Terrain, p: Vector2, y := 0.0) -> Vector3:
	return Vector3(p.x, t.height_at(p.x, p.y) + y, p.y)


static func _gehoelze(knoten: Node3D, t: Terrain, orte: PackedVector2Array) -> void:
	# Rund geschnittenes Formgehölz, etwa einen Meter breit
	var xfs: Array = []
	for p in orte:
		var r := TreeModels.hash01(p.x, p.y)
		var b := lerpf(0.96, 1.10, fposmod(r * 5.7, 1.0))
		xfs.append(Transform3D(Basis(Vector3.UP, r * TAU) * Basis.from_scale(Vector3(b, lerpf(0.90, 1.05, r), b)), _boden(t, p, -0.03)))
	GroundCover.add_shrubs(knoten, "buchs_a", xfs, 11.0, 400.0)


static func _erde(knoten: Node3D, t: Terrain, ring: PackedVector2Array) -> void:
	# Eigene Fläche in Feldern von 0,7 m, damit sie dem Gelände folgt. Ihr Rand liegt unter der grünen Kante
	var innen := Geometry2D.offset_polygon(ring, -0.16)
	if innen.is_empty():
		return
	var hof := Rect2(ring[0], Vector2.ZERO)
	for p in ring:
		hof = hof.expand(p)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_normal(Vector3.UP)
	st.set_uv2(Vector2(4.0, 2.0))                  # Bauteil Beeterde in garden.gdshader
	for i in int(hof.size.x / 0.7) + 1:
		for j in int(hof.size.y / 0.7) + 1:
			var o := hof.position + Vector2(i, j) * 0.7
			var feld := PackedVector2Array([o, o + Vector2(0.7, 0.0), o + Vector2(0.7, 0.7), o + Vector2(0.0, 0.7)])
			for stueck: PackedVector2Array in Geometry2D.intersect_polygons(feld, innen[0]):
				var ecken := Geometry2D.triangulate_polygon(stueck)
				for k in range(0, ecken.size(), 3):
					var a := stueck[ecken[k]]
					var b := stueck[ecken[k + 1]]
					var c := stueck[ecken[k + 2]]
					# von oben gesehen im Uhrzeigersinn, das ist in Godot die Vorderseite
					for p: Vector2 in ([a, b, c] if (b - a).cross(c - a) > 0.0 else [a, c, b]):
						st.set_uv(p)
						st.add_vertex(_boden(t, p, ERDE))
	if _erdstoff == null:
		_erdstoff = ShaderMaterial.new()
		_erdstoff.shader = load("res://shaders/garden.gdshader")
		_erdstoff.set_shader_parameter("noise_tex", t.material.get_shader_parameter("noise_tex"))
	var mi := MeshInstance3D.new()
	mi.name = "Erde"
	mi.mesh = st.commit()
	Ladetakt.menge(Ladetakt.NETZ * 2)
	mi.material_override = _erdstoff
	mi.visibility_range_end = 400.0
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	knoten.add_child(mi)


static func _blumen(knoten: Node3D, t: Terrain, ring: PackedVector2Array, gehoelze: PackedVector2Array, rund: bool) -> void:
	var innen := Geometry2D.offset_polygon(ring, -RAND)
	# Außen die gelbe Einfassung, dann eine Handbreit Erde, innen die höheren Farbfelder
	var saum := Geometry2D.offset_polygon(ring, -RAND - SAUM)
	var kern := Geometry2D.offset_polygon(ring, -RAND - SAUM - 0.12)
	if innen.is_empty():
		return
	var mitte := Vector2.ZERO
	for p in ring:
		mitte += p / ring.size()
	var radius := mitte.distance_to(innen[0][0])
	# Die Reihen laufen längs, entlang der Linie durch die Formgehölze
	var laengs := (gehoelze[-1] - gehoelze[0]).normalized() if gehoelze.size() > 1 else Vector2.RIGHT
	var anfang := gehoelze[0] if gehoelze.size() > 1 else mitte
	var quer := laengs.orthogonal()
	var lo := Vector2(INF, INF)
	var hi := -lo
	for p in innen[0]:
		var q := Vector2((p - anfang).dot(laengs), (p - anfang).dot(quer))
		lo = lo.min(q)
		hi = hi.max(q)
	var lagen: Array = []
	var farben: Array = []
	for j in range(floori(lo.y / REIHE), ceili(hi.y / REIHE) + 1):
		for i in range(floori(lo.x / PFLANZE), ceili(hi.x / PFLANZE) + 1):
			var u := (i + 0.5 * absi(j % 2)) * PFLANZE        # auf Lücke gepflanzt
			var p := anfang + laengs * u + quer * (j * REIHE)
			var r := TreeModels.hash01(p.x * 3.1, p.y * 1.7)
			var r2 := fposmod(r * 13.7, 1.0)
			var r3 := fposmod(r * 5.3, 1.0)
			p += Vector2(r - 0.5, r2 - 0.5) * 0.11
			if not Geometry2D.is_point_in_polygon(p, innen[0]):
				continue
			var frei := true
			for q in gehoelze:
				frei = frei and p.distance_to(q) > 0.72
			if not frei:
				continue
			var farbe := 3.0
			# Die Einfassung wächst ungleich: einzelne Polster sind deutlich kleiner
			var gross := lerpf(0.24, 0.35, r3) * (0.72 if r2 > 0.86 else 1.0)
			var hoch := gross * lerpf(0.60, 0.76, r2)
			if not saum.is_empty() and Geometry2D.is_point_in_polygon(p, saum[0]):
				if kern.is_empty() or not Geometry2D.is_point_in_polygon(p, kern[0]):
					continue
				# Die Grenze zwischen zwei Feldern verläuft um eine Pflanze versetzt, nicht schnurgerade
				var feld := floori((u + (r3 - 0.5) * 0.16) / FELD)
				if rund:
					feld = floori(3.0 * (p.distance_to(mitte) + (r3 - 0.5) * 0.10) / radius) + 1
				farbe = [1.0, 4.0, 2.0][posmod(feld, 3)]
				gross = lerpf(0.33, 0.42, r3)
				hoch = lerpf(0.30, 0.38, r2)
			lagen.append(Transform3D(Basis(Vector3.UP, r * TAU).scaled(Vector3(gross, hoch, gross)), _boden(t, p, ERDE - 0.01)))
			farben.append(Color(0.0, r2, farbe, 0.0))
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = Gaerten.polster_netz()
	RenderUtil.fill_multimesh(mm, lagen, Transform3D.IDENTITY, [], farben)
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.material_override = Gaerten.polster_stoff()
	mi.visibility_range_end = SICHT
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	knoten.add_child(mi)
