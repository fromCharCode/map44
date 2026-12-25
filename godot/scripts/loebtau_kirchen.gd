extends RefCounted
## Löbtau, Teil Kirchen und Friedhöfe. Aufgerufen von loebtau.gd im Faden der Kachel, daher ohne Zugriff auf den Szenenbaum.
##
## Die Kirchen selbst setzt loebtau_kirchbau.gd vor den Gebäuden ein.
##
## Annenfriedhöfe: Lage der Gräber, Hecken und Splittwege aus assets/models/loebtau/kirchen/annen_{neu,alt}.json, erzeugt von
## tools/loebtau/kirchen/friedhof.py aus Luftbild und OpenStreetMap. Wege liegen schon in der Bodenmaske, Bäume und Bänke in den
## Kacheldaten. Steine tragen keine Namen, ihre Schrift ist unleserlich.

const GartenLod := preload("res://scripts/garten_lod.gd")
const ParkGardens := preload("res://scripts/park_gardens.gd")
const Bauten := preload("res://scripts/loebtau_kirchbau.gd")
const ORDNER := "res://assets/models/loebtau/kirchen/"
const FRIEDHOEFE := {"408_5654": ["annen_neu", "annen_alt"]}

## Stufen der Steine in Metern ab der Kamera: volle Form mit Sockel und Fase, einfache Form, Kasten. Die flachen Teile enden früher
const NAH := 15.0
const MITTE := 55.0
const FERN := 210.0
const FERN_FLACH := 120.0
const SCHATTEN := 60.0
const FLACH := ["platte", "pult", "beet_klein", "beet_gross"]
const SICHT_HECKEN := 320.0

static var _sperre := Mutex.new()
static var _stoffe: Array = []             # nah, mittel, fern, fern flach, Schatten
static var _splitt: StandardMaterial3D


static func vor(tile: Tile, noise: Texture2D) -> void:
	Bauten.einbauen(tile, noise)


static func nach(tile: Tile, noise: Texture2D) -> void:
	for name: String in FRIEDHOEFE.get(tile.key, []):
		_friedhof(tile, noise, name)


static func _lesen(name: String) -> Dictionary:
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(ORDNER + name + ".json"))
	return d if d is Dictionary else {}


static func _friedhof(tile: Tile, noise: Texture2D, name: String) -> void:
	var d := _lesen(name)
	var netze := _netze()
	if d.is_empty() or netze.is_empty():
		push_warning("Friedhof %s fehlt" % name)
		return
	_werkstoffe(noise)
	var knoten := Node3D.new()
	knoten.name = name.to_pascal_case()
	tile.add_child(knoten)
	var t: Terrain = tile.terrain
	var lod := GartenLod.new()
	lod.feld = 110.0
	knoten.add_child(lod)

	var lagen := {}                        # Form -> [Lagen, Zusatzwerte]
	var formen: Array = d["formen"]
	for s: Array in d["steine"]:
		var form: String = formen[int(s[3])]
		var mass: Vector3 = netze[form][3]
		var streck := Vector3(float(s[4]) / mass.x, float(s[5]) / mass.y, float(s[6]) / mass.z)
		var b := Basis(Vector3.UP, deg_to_rad(float(s[2]))) * Basis.from_euler(Vector3(deg_to_rad(float(s[8])), 0.0, deg_to_rad(float(s[9]))))
		var x := float(s[0])
		var z := float(s[1])
		var art := int(s[7])
		var zufall := float(s[10])
		# Sandstein ist am stärksten verwittert, polierter Granit kaum; die Streuung steckt im Zufallswert des Steins
		var alter: float = clampf([0.10, 0.25, 0.20, 0.62, 0.45, 0.5][art] + (zufall - 0.5) * 0.7, 0.0, 1.0)
		_dazu(lagen, form, Transform3D(b * Basis.from_scale(streck), Vector3(x, t.height_at(x, z), z)), Color(art / 8.0, alter, zufall, 0.0))
	for g: Array in d["beete"]:
		var form := "beet_gross" if float(g[3]) > 1.4 else "beet_klein"
		var mass: Vector3 = netze[form][3]
		var x := float(g[0])
		var z := float(g[1])
		var b := _am_hang(t, x, z, deg_to_rad(float(g[2])), float(g[3]) * 0.5, float(g[4]) * 0.5)
		var zufall := TreeModels.hash01(x, z)
		_dazu(lagen, form, Transform3D(b * Basis.from_scale(Vector3(float(g[3]) / mass.x, 1.0, float(g[4]) / mass.z)), Vector3(x, t.height_at(x, z), z)),
				Color((1.0 if zufall < 0.6 else 0.0 if zufall < 0.8 else 2.0) / 8.0, 0.25 + 0.4 * zufall, zufall, float(g[5]) / 8.0))
	for form: String in lagen:
		_einsetzen(lod, form, netze[form], lagen[form][0], lagen[form][1])

	_bepflanzen(lod, t, d["beete"])
	var hecken: Array = []
	for h: Array in d["hecken"]:
		hecken.append({"art": "schnitt", "hoehe": h[4], "breite": h[5], "punkte": [[h[0], h[1]], [h[2], h[3]]]})
	if not hecken.is_empty():
		ParkGardens.hecken(knoten, t, hecken, SICHT_HECKEN)
	if not (d["splitt"] as Array).is_empty():
		_splittwege(lod, t, d["splitt"])


static func _dazu(lagen: Dictionary, form: String, xf: Transform3D, zusatz: Color) -> void:
	if not lagen.has(form):
		lagen[form] = [[], []]
	lagen[form][0].append(xf)
	lagen[form][1].append(zusatz)


## Drehung um die Senkrechte, dazu die Neigung des Geländes unter dem Beet: Große Einfassungen stünden sonst auf einer Seite frei
static func _am_hang(t: Terrain, x: float, z: float, winkel: float, halb_b: float, halb_l: float) -> Basis:
	var r := Vector2(cos(winkel), -sin(winkel))
	var f := Vector2(sin(winkel), cos(winkel))
	var dr := (t.height_at(x + r.x * halb_b, z + r.y * halb_b) - t.height_at(x - r.x * halb_b, z - r.y * halb_b)) / (2.0 * halb_b)
	var df := (t.height_at(x + f.x * halb_l, z + f.y * halb_l) - t.height_at(x - f.x * halb_l, z - f.y * halb_l)) / (2.0 * halb_l)
	var bx := Vector3(r.x, clampf(dr, -0.2, 0.2), r.y).normalized()
	var by := Vector3(f.x, clampf(df, -0.2, 0.2), f.y).cross(bx).normalized()
	return Basis(bx, by, bx.cross(by))


## Trägt eine Form mit eigenen Netzen und Stoffen in die Stufenverwaltung der Gärten ein. Den Wechsel rechnet der Shader je Stein
static func _einsetzen(lod: GartenLod, form: String, netze: Array, xfs: Array, zusatz: Array) -> void:
	var a := GartenLod.Art.new()
	a.breite = 16
	a.fest = true
	a.netze = [netze[0], netze[1], netze[2]]
	a.stoffe = [_stoffe[0], _stoffe[1], _stoffe[4]]
	a.stufen = [[0, false, 0.0, NAH], [1, false, NAH, MITTE]]
	if form not in FLACH:
		a.stufen.append([2, true, 0.0, SCHATTEN])
	lod.arten[form] = a
	GartenLod._einsortieren(a, xfs, zusatz)
	var flach := form in FLACH
	lod.fern(form, xfs, netze[2], _stoffe[3 if flach else 2], FERN_FLACH if flach else FERN, false, zusatz)


## Kleine Polster und Buchskugeln auf etwa jedem dritten offenen Beet, aus dem Bestand der Vorgärten
static func _bepflanzen(lod: GartenLod, t: Terrain, beete: Array) -> void:
	var gruppen := {}
	for g: Array in beete:
		if int(g[5]) > 1:
			continue
		var x := float(g[0])
		var z := float(g[1])
		var w := deg_to_rad(float(g[2]))
		var gross := float(g[3]) > 1.4
		for i in (3 if gross else 1):
			var r := TreeModels.hash01(x + i * 3.1, z - i * 1.7)
			if r > 0.42:
				continue
			var q := Vector2((i - 1) * 0.62 if gross else (r - 0.2) * 0.4, (fposmod(r * 17.0, 1.0) - 0.5) * 0.4)
			var px := x + cos(w) * q.x + sin(w) * q.y
			var pz := z - sin(w) * q.x + cos(w) * q.y
			var art: String = ["polster_grau", "buchs_a", "polster_rot"][int(r * 7.1) % 3]
			var g0 := lerpf(0.42, 0.62, fposmod(r * 29.0, 1.0)) * (0.5 if art == "buchs_a" else 1.0)
			if not gruppen.has(art):
				gruppen[art] = []
			gruppen[art].append(Transform3D(Basis(Vector3.UP, r * TAU * 3.0) * Basis.from_scale(Vector3.ONE * g0), Vector3(px, t.height_at(px, pz) + 0.04, pz)))
	for art: String in gruppen:
		lod.stuecke(art, gruppen[art], 110.0, true)


## Rote Splittwege zwischen den Familiengräbern, 2 cm über dem Rasen und in Stücken von höchstens 1,2 m, damit sie dem Gelände folgen
static func _splittwege(lod: GartenLod, t: Terrain, liste: Array) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for v: Array in liste:
		var e: Array = v.map(func(p: Array) -> Vector2: return Vector2(p[0], p[1]))
		var n := maxi(1, ceili((e[0] as Vector2).distance_to(e[1]) / 1.2))
		for i in n:
			var a: Vector2 = (e[0] as Vector2).lerp(e[1], float(i) / n)
			var b: Vector2 = (e[0] as Vector2).lerp(e[1], float(i + 1) / n)
			var c: Vector2 = (e[3] as Vector2).lerp(e[2], float(i + 1) / n)
			var f: Vector2 = (e[3] as Vector2).lerp(e[2], float(i) / n)
			for p: Vector2 in [a, b, c, a, c, f]:
				st.set_normal(Vector3.UP)
				st.set_uv(p / 1.6)
				st.add_vertex(Vector3(p.x, t.height_at(p.x, p.y) + 0.02, p.y))
	st.generate_tangents()
	lod.einzeln(st.commit(), _splitt, 260.0)


## {Form: [nah, mittel, fern, mittlere Größe]} aus der GLB, einmal für alle Friedhöfe
static var _formen := {}

static func _netze() -> Dictionary:
	_sperre.lock()
	if _formen.is_empty():
		var szene := load(ORDNER + "grabsteine.glb") as PackedScene
		if szene != null:
			var wurzel := szene.instantiate()
			for k in wurzel.find_children("*", "MeshInstance3D", true, false):
				var teile := String(k.name).rsplit("_", true, 1)
				if not _formen.has(teile[0]):
					_formen[teile[0]] = [null, null, null, Vector3.ONE]
				_formen[teile[0]][int(teile[1])] = (k as MeshInstance3D).mesh
			wurzel.free()
			var mass: Dictionary = _lesen("grabsteine_mass")
			for f: String in _formen:
				var m: Array = mass[f]
				_formen[f][3] = Vector3(m[0], m[1], m[2])
	var aus := _formen
	_sperre.unlock()
	return aus


static func _werkstoffe(noise: Texture2D) -> void:
	_sperre.lock()
	if _stoffe.is_empty():
		for b: Vector2 in [Vector2(0.0, NAH), Vector2(NAH, MITTE), Vector2(MITTE, FERN), Vector2(MITTE, FERN_FLACH), Vector2.ZERO]:
			var m := ShaderMaterial.new()
			m.shader = load("res://shaders/loebtau_grab.gdshader")
			m.set_shader_parameter("noise_tex", noise)
			m.set_shader_parameter("korn_tex", TexLib.texture("plaster_a", "normal"))
			m.set_shader_parameter("band", b)
			_stoffe.append(m)
		_splitt = StandardMaterial3D.new()
		_splitt.albedo_texture = TexLib.texture("gravel", "albedo")
		_splitt.normal_enabled = true
		_splitt.normal_texture = TexLib.texture("gravel", "normal")
		_splitt.albedo_color = Color(0.95, 0.66, 0.52)      # rötlicher Splitt, Farbton aus dem Luftbild
		_splitt.roughness = 0.95
	_sperre.unlock()
