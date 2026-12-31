extends Sports
## Sportplätze und Spielflächen in Löbtau Süd (Daten: tools/loebtau/sued/sport.py): farbiger Kunststoff- und Fallschutzbelag, der dem Gelände folgt,
## Linien, Ballfangzäune, Tore, Körbe und Ballspielnetze. Die Karte legt an diese Stellen einen Rasenplatz mit Mähstreifen. Aufgerufen von
## loebtau_sued.gd, das die Plätze der Karte vorher herausnimmt.

const BELAG_HOCH := 0.05          # über dem Gelände, das auf den Plätzen um höchstens 3 cm von der Ebene abweicht
const LINIE_HOCH := 0.066
const SICHT_LINIE := 260.0
const STAHL := Color(0.42, 0.43, 0.44)
# Belag: Textur für die Körnung, mittlere Leuchtdichte der Textur, Kachel in m, Anteil der Texturfarbe, Rauheit, Härte (Pfützen)
const BELAG := {
	"kunststoff": ["plaster_b", 0.669, 0.8, 0.0, 0.88, 0.7],          # feines, gleichmäßiges Korn; Asphalt zeigte Risse
	"kunstrasen": ["grass", 0.196, 1.4, 0.15, 0.95, 0.0],
	"sand": ["gravel", 0.217, 0.7, 0.1, 0.97, 0.0],
	"asphalt": ["asphalt_worn", 0.063, 2.4, 0.5, 0.92, 1.0],
	"beton": ["concrete", 0.112, 2.4, 0.4, 0.85, 1.0],
}

static var _belaege := {}
static var _gitter := {}                # Doppelstabmatte und Stahlnetz
static var _schloss := Mutex.new()

var _plaetze: Array = []


func errichten(t: Terrain, daten: Dictionary, noise: Texture2D) -> void:
	name = "SportLoebtauSued"
	_plaetze = daten.get("plaetze", [])
	var felder: Array = []
	for i in _plaetze.size():
		var m: Array = _plaetze[i]["mitte"]
		felder.append([100, m[0], m[1], 0.0, float(i), 0.0])
	build(t, {"pitches": felder})                 # sammelt Tore, Pfosten und Netze je Zelle und legt die Kollision an (sports.gd)
	for f: Dictionary in daten.get("flaechen", []):
		add_child(_flaeche(f["p"], BELAG_HOCH, _belag(f["art"], f["farbe"], noise), VIS))
	for f: Dictionary in daten.get("linien", []):
		add_child(_flaeche(f["p"], LINIE_HOCH, _anstrich(f["farbe"]), SICHT_LINIE))


func _pitch(_code: int, _c: Vector3, _ang: float, nummer: float, _w: float) -> void:
	var d: Dictionary = _plaetze[int(nummer)]
	for z: Array in d.get("zaun", []):
		_ballfang(_auf(z[0], z[1]), _auf(z[2], z[3]), float(z[4]), d.has("netzzaun"), float(z[5]) if z.size() > 5 else 0.0)
	for z: Array in d.get("tueren", []):
		_gittertuer(_auf(z[0], z[1]), _auf(z[2], z[3]), float(z[4]))
	for q: Array in d.get("tore", []):
		_tor(_auf(q[0], q[1]), float(q[2]), float(q[3]), float(q[4]))
	for q: Array in d.get("koerbe", []):
		_korb(_auf(q[0], q[1]), float(q[2]))
	for q: Array in d.get("netze", []):
		_spielnetz(_auf(q[0], q[1]), _auf(q[2], q[3]), float(q[4]))


func _auf(x: float, z: float) -> Vector3:
	return Vector3(x, terrain.height_at(x, z) + BELAG_HOCH, z)


func _flaeche(p: Array, hoch: float, stoff: Material, sicht: float) -> MeshInstance3D:
	## Fertige Dreiecke [x, z, x, z ...]; die Höhe kommt vom Gelände, wie es nach allen Eingriffen steht
	var n := p.size() / 2
	var punkte := PackedVector3Array()
	var normalen := PackedVector3Array()
	var uv := PackedVector2Array()
	punkte.resize(n)
	normalen.resize(n)
	uv.resize(n)
	for i in n:
		var x := float(p[i * 2])
		var z := float(p[i * 2 + 1])
		punkte[i] = Vector3(x, terrain.height_at(x, z) + hoch, z)
		normalen[i] = Vector3.UP
		uv[i] = Vector2(x, z)
	var teile := []
	teile.resize(Mesh.ARRAY_MAX)
	teile[Mesh.ARRAY_VERTEX] = punkte
	teile[Mesh.ARRAY_NORMAL] = normalen
	teile[Mesh.ARRAY_TEX_UV] = uv
	var netz := ArrayMesh.new()
	netz.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, teile)
	Ladetakt.netz(teile)
	netz.surface_set_material(0, stoff)
	var m := MeshInstance3D.new()
	m.mesh = netz
	m.visibility_range_end = sicht
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return m


func _ballfang(a: Vector3, b: Vector3, h: float, netz := false, ab := 0.0) -> void:
	## Ballfangzaun: Pfosten alle 3 m, dazwischen Stabgitter mit drei Holmen oder ein Stahlnetz, unten eng, darüber weit. ab: Unterkante über einer Tür
	var weit := Vector2(b.x - a.x, b.z - a.z).length()
	if weit < 0.1:
		return
	var laengs := Vector3((b.x - a.x) / weit, 0.0, (b.z - a.z) / weit)
	var quer := Vector3(-laengs.z, 0.0, laengs.x)
	var n := maxi(1, roundi(weit / 3.0))
	var dick := 0.05 if netz else 0.035
	for k in n + 1:
		_box(a.lerp(b, float(k) / float(n)), laengs, quer, dick, dick, h, STAHL)
	var holme: Array = ([h - 0.05] if ab == 0.0 else [ab, h - 0.05]) if netz else [0.06, h * 0.5, h - 0.05]
	for y: float in holme:
		for k in n:
			var m := a.lerp(b, (float(k) + 0.5) / float(n))
			_box(m + Vector3(0.0, y, 0.0), laengs, quer, weit / float(n) * 0.5, 0.02, 0.04, STAHL)
	var felder := [[ab, h, "matte", 0.2]]
	if netz:
		felder = [[ab, h, "netz", 0.48]] if ab > 0.0 else [[0.0, 2.0, "netz", 0.2], [2.0, h, "netz", 0.48]]
	for f: Array in felder:
		var u := Vector3(0.0, f[0], 0.0)
		var o := Vector3(0.0, f[1], 0.0)
		var hoch := float(f[1]) - float(f[0])
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for q: Array in [[a + u, 0.0, hoch], [b + o, weit, 0.0], [b + u, weit, hoch], [a + u, 0.0, hoch], [a + o, 0.0, 0.0], [b + o, weit, 0.0]]:
			st.set_normal(quer)
			st.set_uv(Vector2(q[1], q[2]) / float(f[3]))
			st.add_vertex(q[0])
			_col.append(q[0])
		var g := MeshInstance3D.new()
		g.mesh = st.commit()
		Ladetakt.menge(Ladetakt.NETZ * 2)
		g.mesh.surface_set_material(0, _zaungitter(f[2]))
		g.visibility_range_end = 220.0
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(g)


func _gittertuer(a: Vector3, b: Vector3, h: float) -> void:
	## Zweiflügelige Tür aus senkrechten Stäben zwischen den Pfosten a und b. Ein Flügel steht offen, damit der Platz zu betreten ist
	var weit := Vector2(b.x - a.x, b.z - a.z).length()
	var laengs := Vector3((b.x - a.x) / weit, 0.0, (b.z - a.z) / weit)
	var quer := Vector3(-laengs.z, 0.0, laengs.x)
	var breit := weit * 0.5 - 0.09
	for f: Array in [[a + laengs * 0.07, laengs], [b - laengs * 0.07, (-laengs * 0.17 + quer * 0.985).normalized()]]:
		var ux: Vector3 = f[1]
		var uz := Vector3(-ux.z, 0.0, ux.x)
		for i in 13:
			var dick := 0.025 if i in [0, 12] else 0.011
			_box(f[0] + ux * breit * float(i) / 12.0 + Vector3(0.0, 0.08, 0.0), ux, uz, dick, dick, h - 0.08, STAHL)
		for y: float in [0.08, h * 0.4, h - 0.05]:
			_box(f[0] + ux * breit * 0.5 + Vector3(0.0, y, 0.0), ux, uz, breit * 0.5, 0.02, 0.05, STAHL, true)


func _tor(c: Vector3, gier: float, breit: float, hoch: float) -> void:
	## Bolzplatztor aus Stahlrohr, 1 m tief. gier zeigt vom Feld weg
	var ux := Vector3(-sin(gier), 0.0, -cos(gier))
	var uz := Vector3(-ux.z, 0.0, ux.x)
	var weiss := Color(0.80, 0.80, 0.78)
	for s: float in [-1.0, 1.0]:
		var p := c + uz * breit * 0.5 * s
		_box(p, ux, uz, 0.04, 0.04, hoch, weiss, true)
		_box(p + ux, ux, uz, 0.03, 0.03, hoch * 0.6, STAHL, true)
		_box(p + ux * 0.5, ux, uz, 0.5, 0.03, 0.05, STAHL)
		_used_net = true
		_quad(_net, p, p + ux, p + ux + Vector3(0.0, hoch * 0.6, 0.0), p + Vector3(0.0, hoch, 0.0), Color(0.3, 0.3, 0.3, 0.32))
	_box(c + Vector3(0.0, hoch - 0.04, 0.0), ux, uz, 0.04, breit * 0.5, 0.08, weiss)
	var r := uz * breit * 0.5
	_net_quad(c + ux - r, c + ux + r, hoch * 0.6, Color(0.3, 0.3, 0.3, 0.32))
	_quad(_net, c - r + Vector3(0.0, hoch, 0.0), c + r + Vector3(0.0, hoch, 0.0), c + ux + r + Vector3(0.0, hoch * 0.6, 0.0), c + ux - r + Vector3(0.0, hoch * 0.6, 0.0),
		Color(0.3, 0.3, 0.3, 0.32))


func _korb(c: Vector3, gier: float) -> void:
	## Basketballkorb: Mast am Feldrand, Ausleger, Brett 1,8 x 1,05 m, Ring in 3,05 m Höhe. gier zeigt ins Feld
	var ux := Vector3(-sin(gier), 0.0, -cos(gier))
	var uz := Vector3(-ux.z, 0.0, ux.x)
	_box(c, ux, uz, 0.07, 0.07, 3.5, STAHL, true)
	_box(c + ux * 0.55 + Vector3(0.0, 3.3, 0.0), ux, uz, 0.55, 0.05, 0.1, STAHL)
	_box(c + ux * 1.12 + Vector3(0.0, 2.9, 0.0), ux, uz, 0.02, 0.9, 1.05, Color(0.80, 0.80, 0.78))
	var mitte := c + ux * 1.37 + Vector3(0.0, 3.05, 0.0)
	for i in 12:
		var w := TAU * (float(i) + 0.5) / 12.0
		var r := ux * cos(w) + uz * sin(w)
		_box(mitte + r * 0.225, r, Vector3(-r.z, 0.0, r.x), 0.01, 0.062, 0.02, Color(0.62, 0.17, 0.04))


func _spielnetz(a: Vector3, b: Vector3, oben: float) -> void:
	var laengs := (b - a) * Vector3(1.0, 0.0, 1.0)
	laengs = laengs.normalized()
	var quer := Vector3(-laengs.z, 0.0, laengs.x)
	for p: Vector3 in [a, b]:
		_box(p, laengs, quer, 0.05, 0.05, oben + 0.1, Color(0.66, 0.66, 0.64), true)
	_net_quad(a + Vector3(0.0, oben - 1.0, 0.0), b + Vector3(0.0, oben - 1.0, 0.0), 1.0, Color(0.1, 0.1, 0.1, 0.4))


static func _belag(art: String, farbe: Array, noise: Texture2D) -> Material:
	var k := "%s %s" % [art, farbe]
	var w: Array = BELAG[art]
	var struktur := TexLib.texture(w[0], "albedo")
	var normalen := TexLib.texture(w[0], "normal")
	# Unter der Sperre wird nur gelesen und abgelegt: Laden und Setzen der Werte warten auf den Grafikserver
	_schloss.lock()
	var m: ShaderMaterial = _belaege.get(k)
	_schloss.unlock()
	if m != null:
		return m
	m = ShaderMaterial.new()
	m.shader = load("res://shaders/landmark_boden.gdshader")
	for q: Array in [["noise_tex", noise], ["struktur", struktur], ["normalen", normalen], ["farbe", Vector3(farbe[0], farbe[1], farbe[2])], ["mittel", w[1]], ["kachel", w[2]],
			["buntheit", w[3]], ["rau", w[4]], ["hart", w[5]], ["relief", 0.7]]:
		m.set_shader_parameter(q[0], q[1])
	_schloss.lock()
	if _belaege.has(k):
		m = _belaege[k]
	else:
		_belaege[k] = m
	_schloss.unlock()
	return m


static func _anstrich(farbe: Array) -> Material:
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(farbe[0], farbe[1], farbe[2]).linear_to_srgb()
	m.roughness = 0.8
	return m


static func _zaungitter(art: String) -> StandardMaterial3D:
	## Doppelstabmatte: Stäbe alle 5 cm, waagerecht alle 20 cm, eine Kachel misst 20 x 20 cm. Stahlnetz: vier mal vier quadratische Maschen je Kachel
	_schloss.lock()
	var da: StandardMaterial3D = _gitter.get(art)
	_schloss.unlock()
	if da != null:
		return da
	var netz := art == "netz"
	var farbe := Color(0.52, 0.52, 0.50) if netz else Color(0.40, 0.41, 0.42)
	var bild := Image.create(64, 64, true, Image.FORMAT_RGBA8)
	bild.fill(Color(farbe, 0.0))
	for x in 64:
		for y in 64:
			if x % 16 < 2 or (y % 16 < 2 if netz else y < 4):
				bild.set_pixel(x, y, farbe)
	bild.generate_mipmaps()
	var m := StandardMaterial3D.new()
	m.albedo_texture = ImageTexture.create_from_image(bild)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	m.roughness = 0.6
	_schloss.lock()
	if not _gitter.has(art):
		_gitter[art] = m
	m = _gitter[art]
	_schloss.unlock()
	return m
