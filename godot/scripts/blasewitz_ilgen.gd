extends RefCounted
## Villa Ilgen, Loschwitzer Straße 37 in Blasewitz: Haus mit Portikus, Giebelreliefs und Greifen, Pavillon, Einfriedung und Garten. Aufgerufen
## von blasewitz.gd, vor dem Teil "platz". Modelle: tools/blasewitz/ilgen/{villa,pavillon,garten}.py, Verzeichnis modelle.json {Kachel: [{datei,
## ort, weg}]}. garten.json {Kachel: {umriss, behalten, wege, flaechen, baeume, straeucher}} setzt dieses Skript auf dem Gelände des Spiels

const VILLEN := preload("res://scripts/blasewitz_villen.gd")
const DIR := "res://assets/models/blasewitz/ilgen/"
const BILDWERK := {"IlgenRelief": "Stein#c6b89c", "IlgenReliefW": "Stein#c6b89c", "IlgenGreif": "Altstein#9d8768", "IlgenSchwarz": "Altstein#3b3834"}      # Werkstoff: Farbton

# Abweichungen vom Werkstoff des Viertels: Putz und Stein der Villa sind gepflegt und ruhig, dafür ist die Kruste in Kehlen und an Unterseiten dunkler.
# kruste: Anteil des Grundtons an den dunkelsten Stellen
const RUHIG := {
	"Putz#e5e3de": {"wolken": 0.20, "fahnen": 0.07, "korn": 0.22, "jung": 0.30, "kruste": 0.62}, "Putz#d3bbae": {"wolken": 0.15, "fahnen": 0.0, "korn": 0.15, "jung": 0.30, "kruste": 0.62},
	"Stein#c2b59f": {"wolken": 0.50, "fahnen": 0.24, "korn": 0.40, "kruste": 0.30}, "Stein#cdc6b8": {"wolken": 0.40, "fahnen": 0.22, "korn": 0.35, "kruste": 0.30},
	"Stein#c8b99d": {"wolken": 0.45, "fahnen": 0.22, "korn": 0.35, "kruste": 0.30}, "Altstein#857c6b": {"wolken": 0.55, "fahnen": 0.16, "kruste": 0.26},
}
const ZAUN_NAH := 55.0             # ab hier Zaunstäbe ohne Ringe
const FELD := 20.0                 # Sträucher je Feld zusammen
# Rasenstreifen am Westende der Loschwitzer Straße, den die Karte als Wald führt. Er steht hier, weil nur _rasen die Maske dieser Kachel neu schreibt
const WESTENDE := [[4048.0, -310.0], [4060.0, -310.0], [4060.0, -293.0], [4048.0, -293.0]]
const WEG := {"kies": ["gravel", Color(1.04, 0.90, 0.70)], "pflaster": ["cobble", Color(0.80, 0.71, 0.57)],
	"beet": ["forest_floor", Color(0.075, 0.085, 0.10)]}      # Art: Textur, Tönung


static func _garten(key: String) -> Dictionary:
	var d = JSON.parse_string(FileAccess.get_file_as_string(DIR + "garten.json")) if FileAccess.file_exists(DIR + "garten.json") else null
	return (d as Dictionary).get(key, {}) if d is Dictionary else {}


static func daten(tile: Tile) -> void:
	## Bäume auf dem Grundstück nach Fotos und Luftbild statt nach der groben Höhenkarte
	var d := _garten(tile.key)
	if d.is_empty() or not VILLEN.enabled:
		return
	var ring := _ring(d["umriss"])
	var behalten := _ring(d["behalten"])
	tile.city["trees"] = (tile.city.get("trees", []) as Array).filter(func(b: Array) -> bool:
		var p := Vector2(b[0], b[1])
		return not Geometry2D.is_point_in_polygon(p, ring) or Array(behalten).any(func(q: Vector2) -> bool: return q.distance_to(p) < 0.8))
	for b: Array in d["baeume"]:
		(tile.city["trees"] as Array).append([b[0], b[1], 1.3, b[2], int(b[3]), b[4], b[5], true])


static func vor(tile: Tile, noise: Texture2D) -> void:
	if not VILLEN.enabled or VILLEN.modelle(DIR, tile.key).is_empty():
		return
	_abtragen(tile.terrain, _garten(tile.key).get("absenken", []))
	werkstoffe(noise)
	var ab := tile._mods.size()
	VILLEN.vor(tile, noise, DIR)
	for i in range(ab, tile._mods.size()):
		zaunstufen(tile._mods[i])


static func _abtragen(t: Terrain, punkte: Array) -> void:
	## Der Hügel an der Straßenecke läuft im Höhenmodell unter dem Zaun hindurch auf den Gehweg. Seinen Fuß abtragen, im sichtbaren Raster
	## und in der Kollision, bevor terrain.gd den Straßenraum rechnet (Liste aus tools/blasewitz/ilgen/garten.py)
	if punkte.size() != 2 or t == null:
		return
	if t._job >= 0:                              # liest noch das Kollisionsraster
		Terrain.Parallel.wait(t._job)
		t._job = -1
	var o := t.center - Vector2.ONE * t.world_size * 0.5
	for k in 2:
		var w := t.grid_w + k
		var h := t.heights if k == 0 else t._col
		if h.size() != w * w:
			continue
		if k == 0:
			t.heights = PackedFloat32Array()     # einzige Referenz, sonst kopiert der Schreibzugriff das ganze Feld
		else:
			t._col = PackedFloat32Array()
		for q: Array in punkte[k]:
			var i := floori(q[1] - o.y) * w + floori(q[0] - o.x)
			h[i] = minf(h[i], q[2])
		if k == 0:
			t.heights = h
		else:
			t._col = h


static func zaunstufen(zaun: Node) -> void:
	## Einfriedung und Mauern: aus der Ferne unsichtbar klein, die dünnen Stäbe schon früher vereinfacht
	if not String(zaun.name).left(4) in ["Zaun", "Tor", "Hof", "Auff"]:
		return
	for c in zaun.get_children():
		if String(c.name).ends_with("_fern"):
			(c as MeshInstance3D).visibility_range_end = 1200.0
		if not String(zaun.name).begins_with("Zaun"):
			continue
		if String(c.name).ends_with("_nah"):
			(c as MeshInstance3D).visibility_range_end = ZAUN_NAH
		elif String(c.name).ends_with("_mittel"):
			(c as MeshInstance3D).visibility_range_begin = ZAUN_NAH


static func nach(tile: Tile, _noise: Texture2D) -> void:
	var d := _garten(tile.key)
	if d.is_empty() or not VILLEN.enabled:
		return
	GroundCover.haeuser_sperren(tile.terrain, [[d["umriss"]]], Color(1, 0, 1))
	var kahl: Array = (d["flaechen"] as Array).map(func(f: Array) -> Array: return [f[1]])
	for w: Array in d["wege"]:
		for i in (w[2] as Array).size() - 1:
			var a := Vector2(w[2][i][0], w[2][i][1])
			var b := Vector2(w[2][i + 1][0], w[2][i + 1][1])
			var q := (b - a).normalized().orthogonal() * (float(w[1]) * 0.5 + 0.1)
			kahl.append([[a + q, b + q, b - q, a - q].map(func(p: Vector2) -> Array: return [p.x, p.y])])
	GroundCover.haeuser_sperren(tile.terrain, kahl)
	_rasen(tile.terrain, [_ring(d["umriss"]), _ring(WESTENDE)], d["wege"])
	var knoten := Node3D.new()
	knoten.name = "IlgenGarten"
	tile._mods.append(knoten)
	bepflanzen(knoten, d, tile.terrain.height_at)


static func _rasen(t: Terrain, umrisse: Array[PackedVector2Array], wege: Array) -> void:
	## Geschlossener Rasen in den Umrissen, zuerst auf dem Grundstück: Die Wiesenmaske der Karte (splat1, Rot) besteht hier aus Flecken, dazwischen stünden Grundboden
	## und Waldboden. Das Bild liegt in Blöcken zu 4 x 4 Punkten vor (BC3: 8 Byte Wasser, zwei Farben, 16 Zeiger), nur die Blöcke der
	## Umrisse werden neu geschrieben. Unter den Wegen bleibt der Boden kahl, sonst wüchsen Halme durch den Kies
	var fn := t.data_dir + String(Terrain.BAKED["s1"])
	if not FileAccess.file_exists(fn):
		return
	var im := ResourceLoader.load(fn, "Image", ResourceLoader.CACHE_MODE_IGNORE) as Image
	if im == null or im.get_format() != Image.FORMAT_DXT5 or not im.has_mipmaps():
		return
	var kahl: Array[PackedVector2Array] = []
	for w: Array in wege:
		if float(w[1]) > 0.8:
			kahl.append_array(Geometry2D.offset_polyline(_ring(w[2]), float(w[1]) * 0.5 - 0.35, Geometry2D.JOIN_ROUND, Geometry2D.END_BUTT))
	var o := t.center - Vector2.ONE * t.world_size * 0.5
	var b := im.get_data()
	for umriss in umrisse:
		var ring := Geometry2D.offset_polygon(umriss, 0.6)[0]
		var bb := Rect2(ring[0], Vector2.ZERO)
		for q in ring:
			bb = bb.expand(q)
		for stufe in 6:
			var breit := im.get_width() >> stufe
			var m := t.world_size / breit                    # Meter je Punkt
			var ab := im.get_mipmap_offset(stufe)
			var von := Vector2i(((bb.position - o) / m / 4.0).floor())
			var bis := Vector2i(((bb.end - o) / m / 4.0).floor())
			for by in range(von.y, bis.y + 1):
				for bx in range(von.x, bis.x + 1):
					_block(b, ab + (by * ceili(breit / 4.0) + bx) * 16 + 8, o + Vector2(bx, by) * 4.0 * m, m, ring, kahl)
	t.material.set_shader_parameter("splat1", ImageTexture.create_from_image(Image.create_from_data(im.get_width(), im.get_height(), true, Image.FORMAT_DXT5, b)))


static func _block(b: PackedByteArray, i: int, ecke: Vector2, m: float, ring: PackedVector2Array, kahl: Array[PackedVector2Array]) -> void:
	## Farbteil eines Blocks: Farbe 0 Rasen, Farbe 1 nackter Boden oder außerhalb der Mittelwert der bisherigen Punkte
	var alt := [Vector3.ZERO, Vector3.ZERO, Vector3.ZERO, Vector3.ZERO]
	for k in 2:
		var c := b.decode_u16(i + 2 * k)
		alt[k] = Vector3(c >> 11, (c >> 5) & 63, c & 31)
	alt[2] = (alt[0] * 2.0 + alt[1]) / 3.0
	alt[3] = (alt[0] + alt[1] * 2.0) / 3.0
	var zeiger := b.decode_u32(i + 4)
	var neu := 0
	var rest := Vector3.ZERO
	var aussen := 0
	var innen := 0
	for k in 16:
		var p := ecke + Vector2(k % 4 + 0.5, k / 4 + 0.5) * m
		if not Geometry2D.is_point_in_polygon(p, ring):
			rest += alt[(zeiger >> (2 * k)) & 3]
			aussen += 1
			neu |= 1 << (2 * k)
			continue
		innen += 1
		if m < 1.5 and kahl.any(func(w: PackedVector2Array) -> bool: return Geometry2D.is_point_in_polygon(p, w)):
			neu |= 1 << (2 * k)
	if innen == 0:
		return
	rest /= maxi(aussen, 1)
	b.encode_u16(i, 0xF800)
	b.encode_u16(i + 2, (roundi(rest.x) << 11) | (roundi(rest.y) << 5) | roundi(rest.z))
	b.encode_u32(i + 4, neu)


static func bepflanzen(knoten: Node3D, d: Dictionary, hoehe: Callable) -> void:
	for i in (d["wege"] as Array).size():
		var w: Array = d["wege"][i]
		knoten.add_child(_weg(_ring(w[2]), float(w[1]), String(w[0]), hoehe, 0.030 + 0.003 * i))
	for f: Array in d["flaechen"]:
		var r := _ring(f[1])
		knoten.add_child(_weg(PackedVector2Array([(r[0] + r[3]) * 0.5, (r[1] + r[2]) * 0.5]), r[0].distance_to(r[3]), String(f[0]), hoehe, 0.052, r[1].distance_to(r[2])))
	var felder := {}
	for s: Array in (d["straeucher"] as Array) + (d["schalen"] as Array):
		var stufen := TreeModels.raw_lods(s[0])
		if stufen.is_empty():
			continue
		var k: AABB = (stufen[0] as Mesh).get_aabb()
		var p := Vector2(s[1], s[2])
		var fuss: float = float(hoehe.call(p.x, p.y)) - 0.05
		var masse := Vector2(s[3], s[4])
		if d["schalen"].has(s):                  # steht in einer Schale, die Höhe liegt fest
			fuss = s[3]
			masse = Vector2(s[4], s[5])
		elif s.size() > 5:
			fuss += float(s[5])
		var breit := masse.x / maxf(k.size.x, k.size.z)
		var dreh := Basis(Vector3.UP, TreeModels.hash01(p.x, p.y) * TAU) * Basis.from_scale(Vector3(breit, masse.y / k.end.y, breit))
		var feld := [s[0], floori(p.x / FELD), floori(p.y / FELD)]
		if not felder.has(feld):
			felder[feld] = []
		(felder[feld] as Array).append(Transform3D(dreh, Vector3(p.x, fuss, p.y)))
	for feld: Array in felder:
		GroundCover.add_shrubs(knoten, feld[0], felder[feld], FELD * 0.75)
	var efeu := {}
	for q: Array in d.get("efeu", []):
		var hang := Vector3(float(hoehe.call(q[0] - 0.5, q[1])) - float(hoehe.call(q[0] + 0.5, q[1])), 1.0, float(hoehe.call(q[0], q[1] - 0.5)) - float(hoehe.call(q[0], q[1] + 0.5))).normalized()
		var lage := Basis(Quaternion(Vector3.UP, hang)) * Basis(Vector3.UP, q[2]) * Basis.from_scale(Vector3.ONE * float(q[3]))
		var f := Vector2i(floori(q[0] / FELD), floori(q[1] / FELD))
		if not efeu.has(f):
			efeu[f] = []
		(efeu[f] as Array).append(Transform3D(lage, Vector3(q[0], float(hoehe.call(q[0], q[1])) + 0.045, q[1])))
	for f: Vector2i in efeu:
		for teil: Node3D in TreeModels.boden_knoten("efeu_a", efeu[f], FELD * 0.75):
			knoten.add_child(teil)


static func _ring(punkte: Array) -> PackedVector2Array:
	var r := PackedVector2Array()
	for q: Array in punkte:
		r.append(Vector2(q[0], q[1]))
	return r


static func _weg(linie: PackedVector2Array, breit: float, art: String, hoehe: Callable, ueber: float, breit_ende := -1.0) -> MeshInstance3D:
	## Wegedecke knapp über dem Rasen, alle 0,5 m längs und quer auf das Gelände gelegt; breit_ende: läuft bis dahin schmaler oder breiter zu
	var ecken := PackedVector3Array()
	var normalen := PackedVector3Array()
	var farben := PackedColorArray()
	var folge := PackedInt32Array()
	var ton: Color = WEG[art][1]
	var q := maxi(4, ceili(breit / 0.5))
	for i in linie.size() - 1:
		var a := linie[i]
		var b := linie[i + 1]
		var n := maxi(1, ceili(a.distance_to(b) / 0.5))
		for k in range(0 if i == 0 else 1, n + 1):
			var m := a.lerp(b, float(k) / n)
			var t := (b - a).normalized()
			if k == n and i + 2 < linie.size():
				t = (t + (linie[i + 2] - b).normalized()).normalized()
			for j in q + 1:
				var p := m + t.orthogonal() * lerpf(breit, breit if breit_ende < 0.0 else breit_ende, (i + float(k) / n) / (linie.size() - 1)) * (float(j) / q - 0.5)
				var y := float(hoehe.call(p.x, p.y))
				ecken.append(Vector3(p.x, y + (ueber if j > 0 and j < q else -0.01), p.y))
				normalen.append(Vector3(float(hoehe.call(p.x - 0.4, p.y)) - float(hoehe.call(p.x + 0.4, p.y)), 0.8, float(hoehe.call(p.x, p.y - 0.4)) - float(hoehe.call(p.x, p.y + 0.4))).normalized())
				farben.append(ton)
			var e := ecken.size() - 2 * (q + 1)
			if e >= 0:
				for j in q:
					folge.append_array([e + j, e + j + 1, e + j + q + 1, e + j + 1, e + j + q + 2, e + j + q + 1])
	var felder := []
	felder.resize(Mesh.ARRAY_MAX)
	felder[Mesh.ARRAY_VERTEX] = ecken
	felder[Mesh.ARRAY_NORMAL] = normalen
	felder[Mesh.ARRAY_COLOR] = farben
	felder[Mesh.ARRAY_INDEX] = folge
	var netz := ArrayMesh.new()
	netz.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, felder)
	Ladetakt.netz(felder)
	netz.surface_set_material(0, _decke(art))
	var mi := MeshInstance3D.new()
	mi.mesh = netz
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	mi.visibility_range_end = 260.0
	return mi


static func _decke(art: String) -> StandardMaterial3D:
	var m: StandardMaterial3D = TexLib.tri_material(WEG[art][0], 1.0).duplicate()
	m.vertex_color_use_as_albedo = true
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m


static func werkstoffe(noise: Texture2D) -> void:
	## Glas der Dachflächen: spiegelt den Himmel, dahinter ist es dunkel. Die Scheiben der Wände (GlasHaus) zeigen dagegen einen Raum
	VILLEN.NORD.werkstoffe(noise)
	var mats := StadtteilBauten._mats
	StadtteilBauten._schloss.lock()
	if not mats.has("Oberlichtglas"):
		var g := StandardMaterial3D.new()
		g.albedo_color = Color(0.20, 0.27, 0.31)
		g.metallic = 0.35
		g.roughness = 0.10
		mats["Oberlichtglas"] = g
	StadtteilBauten._schloss.unlock()
	VILLEN.werkstoffe(RUHIG.keys())
	StadtteilBauten._schloss.lock()
	for nm: String in RUHIG:
		var w: ShaderMaterial = mats[nm]
		for k: String in RUHIG[nm]:
			if k == "kruste":
				w.set_shader_parameter("c_dunkel", (w.get_shader_parameter("c_mittel") as Vector3) * float(RUHIG[nm][k]) * Vector3(0.97, 1.0, 1.04))
			else:
				w.set_shader_parameter(k, RUHIG[nm][k])
	StadtteilBauten._schloss.unlock()
	# Bildwerk: Stein wie am Haus, dazu Normalen und Verschattung aus der gemeinsamen Karte (tools/blasewitz/ilgen/bildwerk.py)
	VILLEN.werkstoffe(BILDWERK.values())
	StadtteilBauten._schloss.lock()
	for nm: String in BILDWERK:
		if not mats.has(nm):
			var ton: ShaderMaterial = mats[BILDWERK[nm]]
			var m := VILLEN._wie("Sandstein")
			for k: String in ["c_hell", "c_mittel", "c_dunkel", "wolken", "fahnen", "jung"]:
				var w = ton.get_shader_parameter(k)
				if w != null:
					m.set_shader_parameter(k, w)
			if nm == "IlgenReliefW":             # zur Prellerstraße trägt der helle Stein schwarze Krusten auf Schoß und Falten (Foto 1615)
				m.set_shader_parameter("c_dunkel", (m.get_shader_parameter("c_mittel") as Vector3) * Vector3(0.20, 0.21, 0.23))
				m.set_shader_parameter("jung", 0.06)
			m.set_shader_parameter("korn", 0.10 if nm.begins_with("IlgenRelief") else 0.25)
			m.set_shader_parameter("figur", true)
			m.set_shader_parameter("fig_tex", load(DIR + "relief.png"))
			mats[nm] = m
	StadtteilBauten._schloss.unlock()
