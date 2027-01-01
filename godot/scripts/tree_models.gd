class_name TreeModels
extends RefCounted
## Baum- und Strauchmodelle: Netze mit drei Detailstufen, gemeinsame Materialien, Artenwahl aus den Kacheldaten und
## Aufbau der Fernbäume einer Kachel.
##
## Entfernungskette je Baum (Stufe "hoch"): L0 bis ~21 m, L1 bis ~56 m, L2 bis ~110 m, dahinter ein Viereck mit
## aufgenommenen Ansichten (shaders/tree_far.gdshader). Die Überblendung rechnet der Vertex-Shader aus der Entfernung,
## benachbarte Stufen mit komplementärem Punktmuster, das TAA glättet. TreeLOD hält dazu je Stufe die Bäume bereit, die
## in ihrer Reichweite stehen.

const DIR := "res://assets/models/vegetation/"
## Reihenfolge = Schicht im Fernbild (veg_far_*.res); nur anhängen, sonst neu aufnehmen (veg_impostor.gd)
const TREES := ["linde_a", "linde_b", "ahorn_a", "ahorn_b", "platane_a", "kastanie_a", "eiche_a", "birke_a", "pappel_a",
	"kiefer_a", "fichte_a", "obst_a", "obst_b", "buche_a", "linde_park", "eiche_park", "kastanie_park"]
const HEIGHT := [18.0, 9.5, 16.0, 9.0, 20.0, 15.0, 19.0, 15.0, 26.0, 20.0, 17.0, 4.8, 4.0, 26.0, 18.0, 19.0, 15.0]
const RADIUS := [5.6, 2.9, 5.7, 2.9, 7.6, 5.9, 7.6, 3.3, 6.8, 3.9, 3.1, 2.1, 1.5, 4.8, 5.6, 7.6, 5.9]
## Höhen, in denen ein Modell glaubwürdig bleibt. Darunter und darüber stimmen Stammhöhe und Blattgröße nicht mehr: Eine auf
## 8 m verkleinerte Birke mit ihren hängenden Zweigen sieht aus wie eine Palme.
const SPANNE := [Vector2(11.0, 32.0), Vector2(4.5, 13.0), Vector2(10.5, 28.0), Vector2(4.5, 13.0), Vector2(9.0, 38.0), Vector2(8.0, 27.0),
	Vector2(11.0, 36.0), Vector2(10.5, 26.0), Vector2(15.0, 42.0), Vector2(9.0, 36.0), Vector2(4.0, 34.0), Vector2(3.2, 8.5), Vector2(2.4, 6.0),
	Vector2(17.0, 42.0), Vector2(11.0, 32.0), Vector2(11.0, 36.0), Vector2(8.0, 27.0)]
## Breiter oder schmaler als so wird keine Krone gezogen (Faktor auf das Verhältnis des Modells)
const BREITE := Vector2(0.78, 1.28)
enum {LINDE, LINDE_J, AHORN, AHORN_J, PLATANE, KASTANIE, EICHE, BIRKE, PAPPEL, KIEFER, FICHTE, OBST, OBST_J, BUCHE, LINDE_P, EICHE_P, KASTANIE_P}
## An Straßen und auf Plätzen sind große Bäume aufgeastet, unter der Krone bleiben rund 4,5 m frei. Frei stehende in Parks und auf
## Wiesen behalten ihre Äste bis fast zum Boden: Straßenform -> Parkform (frei())
const PARK := {LINDE: LINDE_P, EICHE: EICHE_P, KASTANIE: KASTANIE_P}
const PARK_GATTUNG := ["", "tree_linden", "tree_linden_b", "tree_maple_b", "tree_plane_b", "tree_small"]      # nur daraus entstehen Linde, Eiche und Kastanie
const KREUZ := [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)]
## Rindenschicht je Art (bark in veg_trees.py), für die Helligkeit der Rinde in den Fernbildern
const RINDE := [0, 0, 1, 6, 2, 1, 3, 4, 0, 5, 5, 6, 6, 6, 0, 3, 1]
## Laubschicht je Art (leaf in veg_trees.py), für die Helligkeit des Laubs in den Fernbildern (LAUBART in veg.gdshaderinc)
const LAUBSCHICHT := [0, 0, 1, 1, 2, 3, 4, 5, 6, 7, 8, 9, 0, 10, 0, 4, 3]
## Arten je Eintrag des Baumkatasters (tools/vegetation.py MODEL_BY_GENUS), die wahrscheinlichste zuerst. tree_small und
## tree_small_b sammeln alle kleinen Gattungen (Kirsche, Eberesche, Weißdorn), nur wenige davon sind Birken.
const GATTUNG := {"tree_linden": [LINDE, LINDE_J], "tree_linden_b": [EICHE, PAPPEL, LINDE, LINDE_J],
	"tree_maple": [AHORN, AHORN_J], "tree_maple_b": [AHORN, LINDE, EICHE, LINDE_J, AHORN_J],
	"tree_plane": [PLATANE, AHORN_J], "tree_plane_b": [KASTANIE, AHORN_J, OBST],
	"tree_small": [OBST, OBST_J, LINDE_J, LINDE], "tree_small_b": [OBST, OBST_J, AHORN_J, BIRKE, AHORN]}
const SHRUBS := ["strauch_a", "strauch_b", "strauch_c", "weide_a", "hecke_a", "farn_a", "beetkante_a", "buchs_a", "schnitt_hoch", "schnitt_tief", "heilig_a", "polster_grau", "polster_rot",
	"kamelie_a"]
## Bodenpflanzen aus einzelnen Blättern (tools/blender/veg_boden.py) und ihre Stufengrenzen in Metern (Beginn und Ende der
## Überblendung zu L1, zu L2 und ins Nichts)
const BODEN := ["nessel_a", "ampfer_a", "efeu_a", "efeu_stamm"]
const BODEN_BAND := [6.5, 8.0, 14.0, 17.0, 38.0, 48.0]
## Stammhalbmesser der Arten, an denen Efeu hochklettert (dbh in veg_trees.py); efeu_stamm ist für 0,30 m gebaut
const EFEU_STAMM := {0: 0.30, 2: 0.28, 5: 0.33, 6: 0.42, 8: 0.48, 13: 0.27}
## Blätter längs einer Karte je Detailstufe: Die Karten werden von Stufe zu Stufe größer, die Blätter sollen es nicht (veg_korn)
const BLATTZAHL := [16.0, 21.0, 30.0]
const BLATTZAHL_STRAUCH := [7.0, 9.0, 13.0]
const FAR_CELL := 250.0
const FERNBILDER := 24             # Platz für Arten im Fernbild, gleich dims[] in tree_far.gdshaderinc
const NEAR_CELL := 50.0
const FAR_END := 2600.0
const FAR_CAST := 520.0
const GARTEN_TON := Vector3(1.27, 1.26, 1.55)  # gleicht den Körper an das mittlere Bild des Laubnetzes an, gemessen in 90 bis 150 m
const KANTE := 0.25               # Anteil der Höhe, in dem der Körper einer freiwachsenden Hecke ausfranst
const SHRUB_CAST := 28.0
## Einzelne Pflanzen ohne Fernbild: Die gröbste Stufe bleibt bis zum Horizont
const EINZEL := [Vector4(0, 0, 22, 30), Vector4(22, 30, 60, 75), Vector4(60, 75, 1e6, 1e6)]
const AUSBLENDEN := 20.0          # Meter
const STREU_FLACH := Vector2(0.04, 0.02)
const KRONE_ANTEIL := 0.6          # größter Kronenradius als Anteil der Baumhöhe
const KRONE_MAX := 14.0            # und in Metern
const LATERNE := 1.5              # Mindestabstand eines Baums zur Laterne
## Überblendungen je Qualitätsstufe: [L0->L1 von, bis, L1->L2 von, bis, L2->fern von, bis]
## Ab ~100 m ist eine Krone in 1080p kleiner als ihre aufgenommene Ansicht (192 Punkte), das Viereck zeigt dort dasselbe
const BANDS := [[5.0, 9.0, 24.0, 32.0, 52.0, 66.0], [12.0, 17.0, 38.0, 48.0, 76.0, 94.0], [18.0, 25.0, 50.0, 62.0, 100.0, 122.0]]
## Schattenwurf: bis x das Netz L1, bis y L2, dahinter das Viereck zur Sonne. y liegt vor der dritten Kaskade der Sonne
## (90 m auf "hoch"): Deren Raster ist mit ~20 cm gröber als die aufgenommene Ansicht.
const CAST := [Vector2(-1.0, 30.0), Vector2(11.0, 48.0), Vector2(16.0, 72.0)]

## Flächen ohne Bäume (Spielkoordinaten). Zwingerhof: Die Laserdaten halten sechs Aufbauten von 3 bis 4 m für Bäume.
## Brühlsche Terrasse, Rand über dem Terrassenufer: Brüstung und Rundung, im Luftbild steht dort keine Krone
const KEINE_BAEUME := [[Vector2(258.2, -223.0), Vector2(226.4, -204.4), Vector2(174.4, -295.9), Vector2(204.4, -314.4), Vector2(188.1, -341.9),
	Vector2(189.1, -356.4), Vector2(203.2, -361.5), Vector2(214.6, -371.3), Vector2(227.3, -366.0), Vector2(243.9, -338.9), Vector2(282.7, -362.6),
	Vector2(334.9, -270.9), Vector2(298.7, -249.0), Vector2(316.1, -219.7), Vector2(314.7, -205.3), Vector2(300.2, -199.0), Vector2(287.3, -188.9),
	Vector2(274.5, -194.3)],
	[Vector2(690.0, -349.0), Vector2(746.0, -338.0), Vector2(746.0, -326.0), Vector2(737.0, -326.0), Vector2(733.0, -334.0), Vector2(690.0, -339.0)]]

static var _lods := {}              # Name -> [Mesh, Mesh, Mesh]
static var _tex := {}
static var _near: Array[ShaderMaterial] = []
static var _shrub: Array[ShaderMaterial] = []
static var _hecke: Array[ShaderMaterial] = []      # feine und mittlere Stufe der Schnitthecken, fast ohne Farbunterschied je Stück
static var _einzel: Array[ShaderMaterial] = []      # einzelne Pflanzen ohne Fernbild (park_gardens.gd)
static var _weit := {}               # [Sichtweite, Heckenkörper] -> gröbste Strauchstufe, die an ihrem Ende ausblendet (garten_lod.gd)
static var _koerper := {}            # Heckenmodell -> schlichter Körper für die Ferne
static var _heckenschatten: ShaderMaterial
static var _boden: Array[ShaderMaterial] = []
static var _solid: ShaderMaterial
static var _far: ShaderMaterial
static var _far_schatten: ShaderMaterial
static var _far_quad: ArrayMesh
static var _elbe := PackedVector2Array()
static var _elbe_plane := Vector3(0, 0, -8.4)
static var bands: Array = BANDS[2]
static var cast: Vector2 = CAST[2]
static var quality := 2


## Im Haupt-Thread vor dem ersten Kachelaufbau (Dressing.prewarm): Netze, Texturen und Materialien laden.
static func prewarm() -> void:
	if _far != null:
		return
	for nm in TREES + SHRUBS + BODEN:
		raw_lods(nm)
	for l in 3:
		_near.append(_near_mat())
		_near[l].set_shader_parameter("blattzahl", BLATTZAHL[l])
		_shrub.append(_near_mat())
		_shrub[l].set_shader_parameter("blattzahl", BLATTZAHL_STRAUCH[l])
		# Sträucher und Hecken sind flach: Gestreutes Sonnenlicht käme dort auch im Hausschatten an und die Hecke leuchtete
		_shrub[l].set_shader_parameter("streu", STREU_FLACH)
		_einzel.append(_near_mat())
		_einzel[l].set_shader_parameter("blattzahl", BLATTZAHL[l])
		_einzel[l].set_shader_parameter("band", EINZEL[l])
		_einzel[l].set_shader_parameter("shadow_band", Vector2(0, 1e6) if l == 2 else Vector2(-1, -1))
		var bm := ShaderMaterial.new()
		bm.shader = load("res://shaders/bodenpflanze.gdshader")
		bm.set_shader_parameter("blatt_col", load(DIR + "veg_boden_col.png"))
		bm.set_shader_parameter("blatt_nrm", load(DIR + "veg_boden_nrm.png"))
		bm.set_shader_parameter("streu", STREU_FLACH)
		_boden.append(bm)
	for l in 2:
		_hecke.append(_shrub[l].duplicate())
		_hecke[l].set_shader_parameter("gleich", 1.0)
	_solid = _near_mat()
	_far = ShaderMaterial.new()
	_far.shader = load("res://shaders/tree_far.gdshader")
	if ResourceLoader.exists(DIR + "veg_far_col.res"):
		_far.set_shader_parameter("far_col", tex("veg_far_col"))
		_far.set_shader_parameter("far_nrm", tex("veg_far_nrm"))
		var info: Array = tex("veg_far_col").get_meta("dims", [])      # je Modell [Mitte y, Radius] der Aufnahme
		var dims := PackedVector4Array()
		for i in FERNBILDER:
			var m: Array = info[i] if i < info.size() else [8.0, 9.0]
			dims.append(Vector4(float(m[0]), float(m[1]), 1.0 if i == KIEFER or i == FICHTE else 0.0, RINDE[i] + 10.0 * LAUBSCHICHT[i] if i < RINDE.size() else 0.0))
		_far.set_shader_parameter("dims", dims)
	_far_schatten = _far.duplicate()
	_far_schatten.shader = load("res://shaders/tree_far_schatten.gdshader")
	_far_quad = _quad()
	set_quality(2)
	var d = JSON.parse_string(FileAccess.get_file_as_string(DataPaths.file("elbe.json")))
	if d is Dictionary:
		for p in d.get("pts", []):
			_elbe.append(Vector2(p[0], p[1]))
		var pl: Array = d.get("plane", [0, 0, -8.4])
		_elbe_plane = Vector3(pl[0], pl[1], pl[2])


## Vor dem Herunterfahren: statisch gehaltene Texturen und Materialien loslassen (siehe main.gd _release_statics)
static func release() -> void:
	_lods.clear()
	_tex.clear()
	_near.clear()
	_shrub.clear()
	_hecke.clear()
	_einzel.clear()
	_weit.clear()
	_koerper.clear()
	_heckenschatten = null
	_boden.clear()
	_solid = null
	_far = null
	_far_schatten = null
	_far_quad = null


static func tex(nm: String) -> Texture2DArray:
	if not _tex.has(nm):
		_tex[nm] = load(DIR + nm + ".res")
	return _tex[nm]


static func raw_lods(nm: String) -> Array:
	if _lods.has(nm):
		return _lods[nm]
	var res: Array = []
	var ps := load(DIR + nm + ".glb") as PackedScene
	if ps != null:
		var root := ps.instantiate()
		for l in 3:
			var mi := root.get_node_or_null("L%d" % l) as MeshInstance3D
			if mi != null:
				res.append(mi.mesh)
		root.free()
	_lods[nm] = res
	return res


static func _near_mat() -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/tree_near.gdshader")
	for t in ["leaf_col", "leaf_nrm", "bark_col", "bark_nrm"]:
		m.set_shader_parameter(t, tex("veg_" + t))
	return m


static func near_material(lod: int) -> ShaderMaterial:
	return _near[lod]


static func shrub_material(lod: int) -> ShaderMaterial:
	return _shrub[lod]


static func hecken_material(lod: int) -> ShaderMaterial:
	return _hecke[lod]


static func einzel_material(lod: int) -> ShaderMaterial:
	return _einzel[lod]


## Gröbste Strauchstufe, die auf den letzten AUSBLENDEN Metern vor sicht verschwindet. koerper: für die Netze von hecken_koerper().
## Nur im Hauptfaden aufrufen
static func shrub_weit(sicht: float, koerper := false) -> ShaderMaterial:
	var k := [sicht, koerper]
	if not _weit.has(k):
		_weit[k] = _shrub[2].duplicate()
		if koerper:
			_weit[k].set_shader_parameter("koerper", 1.0)
			_weit[k].set_shader_parameter("gleich", 1.0)
		_weit_band(k)
	return _weit[k]


## Körper einer freiwachsenden Hecke (Kleingärten): Er löst das Laubnetz erst auf den letzten AUSBLENDEN Metern vor ab ab und trägt
## den Laubton der Netze, nicht den der Schnitthecken. Nur im Hauptfaden aufrufen
static func garten_weit(ab: float, sicht: float) -> ShaderMaterial:
	var k := ["garten", ab, sicht]
	if not _weit.has(k):
		_weit[k] = _shrub[2].duplicate()
		_weit[k].set_shader_parameter("koerper", 1.0)
		_weit[k].set_shader_parameter("koerper_kante", KANTE)
		_weit[k].set_shader_parameter("koerper_ton", GARTEN_TON)
		_weit_band(k)
	return _weit[k]


## Ein Heckenkörper ist bis zu 8 m lang, seine Mitte also bis zu 4 m weiter weg als das nächste Heckenstück. Er kommt so viel früher,
## sonst wären die Stücke dort schon ausgeblendet und die Hecke hätte Löcher
static func _weit_band(k: Array) -> void:
	if k[0] is String:
		_weit[k].set_shader_parameter("band", Vector4(k[1] - AUSBLENDEN - 4.0, k[1] - 4.0, k[2] - AUSBLENDEN, k[2]))
		return
	var b: Vector4 = _shrub[2].get_shader_parameter("band")
	var vor := 4.0 if k[1] else 0.0
	_weit[k].set_shader_parameter("band", Vector4(b.x - vor, b.y - vor, k[0] - AUSBLENDEN, k[0]))


## Heckenstück für die Ferne: Quader der Größe 1, 10 Dreiecke statt 90 bis 212 je Meter. Ein Blatt ist dort so klein wie ein Bildpunkt.
## Lücken und Büschel der Schnittfläche zeichnet tree_near.gdshader (koerper) aus Rauschen in wahren Metern
## frei = freiwachsende Hecke: Die Deckfläche liegt tiefer, die Seiten ragen darüber und fransen im Shader aus (KANTE)
static func hecken_koerper(modell: String, frei := false) -> ArrayMesh:
	if not _koerper.has(modell):
		var schicht: PackedVector2Array = raw_lods(modell)[2].surface_get_arrays(0)[Mesh.ARRAY_TEX_UV2]
		var i := 0
		while i < schicht.size() - 1 and fposmod(schicht[i].x, 1.0) < 0.35:       # Blattschicht und Farbton stehen im Kern des Modells
			i += 1
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for n: Vector3 in [Vector3.UP, Vector3.BACK, Vector3.FORWARD, Vector3.RIGHT, Vector3.LEFT]:
			var u := Vector3.RIGHT if absf(n.x) < 0.5 else Vector3.BACK
			var v := Vector3.UP if absf(n.y) < 0.5 else Vector3.BACK
			var ecken := [-u - v, u - v, u + v, -u + v]
			for j: int in ([0, 1, 2, 0, 2, 3] if u.cross(v).dot(n) < 0.0 else [0, 2, 1, 0, 3, 2]):
				var p: Vector3 = (n + ecken[j]) * 0.5 + Vector3(0.0, 0.5, 0.0)
				if frei and n.y > 0.5:
					p.y = 1.0 - KANTE
				st.set_normal(n)
				st.set_uv2(Vector2(schicht[i].x, p.y))
				st.set_color(Color((0.42 + 0.5 * p.y) * 0.92, 0.5, 0.0, 0.0))
				st.add_vertex(p)
		_koerper[modell] = st.commit()
	return _koerper[modell]


static func heckenschatten(sicht: float) -> ShaderMaterial:
	if _heckenschatten == null:
		_heckenschatten = ShaderMaterial.new()
		_heckenschatten.shader = load("res://shaders/gartenschatten.gdshader")
		_heckenschatten.set_shader_parameter("ende", Vector2(sicht - 1.5 * AUSBLENDEN, sicht))
	return _heckenschatten


static func boden_material(lod: int) -> ShaderMaterial:
	return _boden[lod]


## Knoten für eine Gruppe gleicher Bodenpflanzen. extent = halbe Diagonale der Gruppe, stufen = welche Detailstufen
static func boden_knoten(model: String, xfs: Array, extent: float, stufen: Array = [0, 1, 2]) -> Array:
	var out: Array = []
	var lods := raw_lods(model)
	for l: int in stufen:
		if l >= lods.size():
			continue
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = lods[l]
		RenderUtil.fill_multimesh(mm, xfs)
		var inst := MultiMeshInstance3D.new()
		inst.multimesh = mm
		inst.material_override = _boden[l]
		inst.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF      # niedrig: die Kontaktverdunklung (SSAO) genügt
		inst.visibility_range_begin = maxf([0.0, BODEN_BAND[0], BODEN_BAND[2]][l] * 0.6 - extent, 0.0)
		inst.visibility_range_end = [BODEN_BAND[1], BODEN_BAND[3], BODEN_BAND[5]][l] + extent
		out.append(inst)
	return out


## Dasselbe für ganze Kacheln: Die Gruppen entstehen erst in der Nähe der Kamera (nahteile.gd)
static func boden_legen(nah: Nahteile, model: String, xfs: Array, extent: float) -> void:
	var lods := raw_lods(model)
	for l in mini(lods.size(), 3):
		var t := Nahteile.Teil.new()
		# Efeu am Stamm: Die ferne Stufe hat 32 übergroße Blätter, vor heller Rinde sah das aus wie schwarze Flecken
		t.netz = lods[1] if l == 2 and model == "efeu_stamm" else lods[l]
		t.stoff = _boden[l]
		t.von = maxf([0.0, BODEN_BAND[0], BODEN_BAND[2]][l] * 0.6 - extent, 0.0)
		t.bis = [BODEN_BAND[1], BODEN_BAND[3], BODEN_BAND[5]][l] + extent
		nah.legen(t, xfs)


## Wo Efeu den Waldboden überzieht (0..1): Teppiche von zwanzig bis vierzig Metern
static func efeu_feld(x: float, z: float) -> float:
	return smoothstep(0.48, 0.68, 0.5 + 0.25 * (sin(x * 0.11 + 1.3 + sin(z * 0.09) * 1.7) + sin(z * 0.10 + 0.7 + sin(x * 0.07 + 0.4) * 2.1)))


## Lage auf geneigtem Boden: Der Teppich folgt dem Hang
static func am_boden(terrain: Terrain, x: float, z: float, yaw: float, s: float) -> Transform3D:
	var e := 0.5
	var up := Vector3(terrain.height_at(x - e, z) - terrain.height_at(x + e, z), 2.0 * e, terrain.height_at(x, z - e) - terrain.height_at(x, z + e)).normalized()
	var b := Basis(Quaternion(Vector3.UP, up)) * Basis(Vector3.UP, yaw)
	return Transform3D(b * Basis.from_scale(Vector3(s, s, s)), Vector3(x, terrain.height_at(x, z) - 0.005, z))


static func solid_material() -> ShaderMaterial:
	return _solid


static func far_material() -> ShaderMaterial:
	return _far


## Modellteile ohne Entfernungsblende (umgefahrener Baum als eigener Körper, Breakables)
static func solid_parts(sp: int) -> Array:
	var m := (raw_lods(TREES[sp])[1] as Mesh).duplicate() as Mesh
	m.surface_set_material(0, _solid)
	return [{"mesh": m, "xf": Transform3D.IDENTITY}]


static func set_camera(p: Vector3) -> void:
	for m in _near:
		m.set_shader_parameter("cam_pos", p)
	for m in _shrub + _hecke + _einzel + _weit.values():
		m.set_shader_parameter("cam_pos", p)
	if _heckenschatten != null:
		_heckenschatten.set_shader_parameter("cam_pos", p)
	for m in _boden:
		m.set_shader_parameter("cam_pos", p)
	if _far != null:
		_far.set_shader_parameter("cam_pos", p)
		_far_schatten.set_shader_parameter("cam_pos", p)


## Richtung zur Sonne für die Lücken in der Krone; Länge 0 (nachts) bis 1
static func set_sonne(s: Vector3) -> void:
	for m in _near + _einzel + [_far]:
		(m as ShaderMaterial).set_shader_parameter("sonne", s)


## Punktmuster der Überblendung bewegt (mit zeitlicher Glättung) oder fest
static func set_jitter(on: bool) -> void:
	for m in _near + _shrub + _hecke + _einzel + _weit.values() + _boden + [_solid, _far]:
		(m as ShaderMaterial).set_shader_parameter("jitter", 1.0 if on else 0.0)


static func set_quality(q: int) -> void:
	quality = clampi(q, 0, 2)
	bands = BANDS[quality]
	cast = CAST[quality]
	var b := bands
	_near[0].set_shader_parameter("band", Vector4(0, 0, b[0], b[1]))
	_near[1].set_shader_parameter("band", Vector4(b[0], b[1], b[2], b[3]))
	_near[2].set_shader_parameter("band", Vector4(b[2], b[3], b[4], b[5]))
	_far.set_shader_parameter("band", Vector4(b[4], b[5], FAR_END - 250.0, FAR_END))
	_near[0].set_shader_parameter("shadow_band", Vector2(-1, -1))
	_near[1].set_shader_parameter("shadow_band", Vector2(0, cast.x))
	_near[2].set_shader_parameter("shadow_band", Vector2(maxf(cast.x, 0.0), cast.y))
	_far_schatten.set_shader_parameter("shadow_band", Vector2(cast.y, FAR_CAST))
	# Sträucher und Hecken: gleiche Kette auf kürzere Entfernung, danach ausblenden
	var k: float = [0.6, 0.8, 1.0][clampi(q, 0, 2)]
	_shrub[0].set_shader_parameter("band", Vector4(0, 0, 12 * k, 16 * k))
	_shrub[1].set_shader_parameter("band", Vector4(12 * k, 16 * k, 34 * k, 42 * k))
	_shrub[2].set_shader_parameter("band", Vector4(34 * k, 42 * k, 1e6, 1e6))
	for l in _hecke.size():
		_hecke[l].set_shader_parameter("band", _shrub[l].get_shader_parameter("band"))
	for s: Array in _weit:
		_weit_band(s)
	var g := BODEN_BAND
	_boden[0].set_shader_parameter("band", Vector4(0, 0, g[0] * k, g[1] * k))
	_boden[1].set_shader_parameter("band", Vector4(g[0] * k, g[1] * k, g[2] * k, g[3] * k))
	_boden[2].set_shader_parameter("band", Vector4(g[2] * k, g[3] * k, g[4] * k, g[5] * k))
	_shrub[0].set_shader_parameter("shadow_band", Vector2(-1, -1))
	# Schatten nur im Nahbereich und mit dem gröbsten Netz; weiter weg genügt die Kontaktverdunklung (SSAO)
	_shrub[1].set_shader_parameter("shadow_band", Vector2(-1, -1))
	for m in _hecke:
		m.set_shader_parameter("shadow_band", Vector2(-1, -1))
	_shrub[2].set_shader_parameter("shadow_band", Vector2(0, SHRUB_CAST * k))


static func _quad() -> ArrayMesh:
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = PackedVector3Array([Vector3(-9, 0, 0), Vector3(9, 0, 0), Vector3(9, 26, 0), Vector3(-9, 26, 0)])
	a[Mesh.ARRAY_NORMAL] = PackedVector3Array([Vector3.UP, Vector3.UP, Vector3.UP, Vector3.UP])
	a[Mesh.ARRAY_TEX_UV] = PackedVector2Array([Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)])
	a[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 2, 0, 2, 3])
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	m.custom_aabb = AABB(Vector3(-13, -1, -13), Vector3(26, 30, 26))      # dreht sich zur Kamera und zur Sonne
	m.surface_set_material(0, _far)
	return m


static func hash01(a: float, b: float) -> float:
	return fposmod(sin(a * 12.9898 + b * 78.233) * 43758.5453, 1.0)


# --- Elbauen ------------------------------------------------------------------------------------------------------

static func elbe_plane() -> Vector3:
	## Wasserspiegel der Elbe als Ebene: a * x + b * z + c
	return _elbe_plane


static func elbe_near(center: Vector2, r: float) -> PackedVector2Array:
	var out := PackedVector2Array()
	for p in _elbe:
		if absf(p.x - center.x) < r and absf(p.y - center.y) < r:
			out.append(p)
	return out


## 0..1: Elbwiese (niedrig über dem Fluss, nah am Lauf). pts = elbe_near() der Umgebung
static func meadow(x: float, y: float, z: float, pts: PackedVector2Array) -> float:
	if pts.is_empty():
		return 0.0
	var over := y - (_elbe_plane.x * x + _elbe_plane.y * z + _elbe_plane.z)
	if over > 8.5:
		return 0.0
	var d := 1e12
	var q := Vector2(x, z)
	for p in pts:
		d = minf(d, q.distance_squared_to(p))
	return clampf((8.5 - over) / 2.0, 0.0, 1.0) * clampf((620.0 - sqrt(d)) / 80.0, 0.0, 1.0)


# --- Artenwahl ----------------------------------------------------------------------------------------------------

static func _mix(r: float, table: Array) -> int:
	for i in range(0, table.size(), 2):
		r -= float(table[i + 1])
		if r <= 0.0:
			return table[i]
	return table[table.size() - 2]


## Art aus den Kacheldaten: t = [x, z, y, Höhe, Nadel, Kronenradius, Modellname der Pipeline?, geprüft?, frei?]. geprüft = true setzt ein
## Viertelskript, wenn der Standort nachgemessen ist: Der Stamm ist dann auch im Parkstreifen fest (dressing.gd), und es gibt keine
## Baumscheibe (baumscheiben.gd). frei = true (siehe frei()) wählt die Parkform. Der Name steht für
## eine Gattungsgruppe des Baumkatasters (tools/vegetation.py MODEL_BY_GENUS); ohne Eintrag entscheiden Höhe, Standort
## (Wald, Elbaue, offen) und ein Zufall, der auf ~60 m zusammenhängt, damit Gruppen gleicher Art entstehen.
static func pick(t: Array, forest: float, aue: float) -> int:
	var genau := TREES.find(String(t[6])) if t.size() > 6 else -1
	if genau >= 0:                               # von Hand gesetzter Baum: das Feld nennt das Modell selbst, etwa "birke_a"
		return genau
	var sp := _art(t, forest, aue)
	if t.size() > 8 and t[8]:
		return PARK.get(sp, sp)
	return sp


static func _art(t: Array, forest: float, aue: float) -> int:
	var x: float = t[0]
	var z: float = t[1]
	var h: float = t[3]
	var r := hash01(x, z)
	var g := fposmod(hash01(floorf(x / 60.0), floorf(z / 60.0)) + (r - 0.5) * 0.45, 1.0)
	var hint := String(t[6]) if t.size() > 6 else ""
	if int(t[4]) == 1:
		if forest > 0.45:
			return KIEFER if g < 0.74 and h > 7.0 else FICHTE
		return KIEFER if g < 0.38 and h > 10.0 else FICHTE
	if GATTUNG.has(hint):
		return _form(t, GATTUNG[hint])
	return _alter(_nach_ort(h, r, g, forest, aue), h, r)


## Steht der Baum frei, also ohne Fahrbahn unter der Krone, nicht im Pflaster und nicht im geschlossenen Bestand? Trägt das Ergebnis
## als neuntes Feld ein. rand = Meter vom Stamm bis zum Rand der nächsten Fahrbahn (INF, wenn keine nah ist). Das Baumkataster allein
## sagt es nicht: Dort stehen auch Bäume aus Parks und Schulhöfen. Läuft im Kachel-Thread, solange die Bodenmaske da ist
static func frei(t: Array, rand: float, terrain: Terrain) -> void:
	if int(t[4]) == 1 or float(t[3]) < 8.0 or t.size() > 8 or rand < float(t[5]) + 1.5:
		return
	if t.size() > 6 and not String(t[6]) in PARK_GATTUNG:
		return
	# Der Bewuchs unter einer Krone gilt immer als Wald, auch bei einem einzelnen Baum. Erst 12 m weiter zeigt sich, ob er einen Rand hat
	var x: float = t[0]
	var z: float = t[1]
	var offen := 0
	for o: Vector2 in KREUZ:
		offen += 1 if terrain.cover_at(x + o.x * 12.0, z + o.y * 12.0).g < 0.45 else 0
	if offen < 2:
		return
	var belag := 0
	for o: Vector2 in KREUZ:
		var m := terrain.mask_at(x + o.x * 2.5, z + o.y * 2.5)
		belag += 1 if maxf(m.r, maxf(m.g, m.b)) > 0.5 else 0
	if belag > 2:
		return
	if t.size() == 6:
		t.append("")
	if t.size() == 7:
		t.append(false)
	t.append(true)


static func _nach_ort(h: float, r: float, g: float, forest: float, aue: float) -> int:
	if h < 3.4:
		return OBST_J
	if h < 6.5:
		return OBST if r < 0.6 else OBST_J
	if aue > 0.4 and h > 9.0:
		return _mix(g, [PAPPEL, 0.55, EICHE, 0.15, AHORN, 0.15, LINDE, 0.15])
	if forest > 0.45:
		if h > 15.0:
			return _mix(g, [BUCHE, 0.36, EICHE, 0.20, AHORN, 0.14, LINDE, 0.10, BIRKE, 0.12, KIEFER, 0.08])
		return _mix(g, [BIRKE, 0.26, AHORN_J, 0.28, LINDE_J, 0.26, AHORN, 0.12, LINDE, 0.08])
	if h < 12.0:
		return _mix(g, [LINDE_J, 0.27, AHORN_J, 0.27, BIRKE, 0.16, OBST, 0.16, KASTANIE, 0.07, LINDE, 0.07])
	return _mix(g, [LINDE, 0.24, AHORN, 0.22, EICHE, 0.14, KASTANIE, 0.13, BIRKE, 0.11, PLATANE, 0.08, PAPPEL, 0.08])


## Art, deren Modell der gemessenen Höhe und Kronenbreite am nächsten kommt. Die Waldbuche mit ihrem 11 m hohen Stamm
## gehört nicht dazu: Freistehende Bäume im Kataster tragen Äste bis unten.
static func _form(t: Array, arten: Array) -> int:
	var h: float = t[3]
	var krone: float = t[5]
	var best: int = arten[0]
	var kosten := INF
	for i in arten.size():
		var sp: int = arten[i]
		var sn: Vector2 = SPANNE[sp]
		var k := i * 0.06 + absf(log(h / float(HEIGHT[sp])))
		k += 6.0 * absf(log(h / clampf(h, sn.x, sn.y)))
		if krone > 1.05:
			k += 1.2 * absf(log(krone * float(HEIGHT[sp]) / (h * float(RADIUS[sp]))))
		# Nachbarn im Umkreis von 60 m entscheiden im Zweifel gleich, sonst wechselt die Art innerhalb einer Baumreihe
		k += 0.20 * hash01(floorf(float(t[0]) / 60.0) + i * 7.0, floorf(float(t[1]) / 60.0) + i * 3.0)
		if k < kosten:
			kosten = k
			best = sp
	return best


## Passt die Höhe nicht zum Modell, das junge oder das ausgewachsene Gegenstück nehmen
static func _alter(sp: int, h: float, r: float) -> int:
	var sn: Vector2 = SPANNE[sp]
	if h < sn.x:
		match sp:
			LINDE, EICHE, PAPPEL: return LINDE_J
			AHORN, KASTANIE, PLATANE: return AHORN_J
			BIRKE: return AHORN_J if r < 0.5 else LINDE_J
			BUCHE: return LINDE if h > 11.0 else LINDE_J
	elif h > sn.y:
		match sp:
			LINDE_J, OBST: return LINDE if h > 11.0 else LINDE_J
			AHORN_J: return AHORN
			BIRKE, KASTANIE, AHORN: return EICHE
	return sp


static func scale_for(t: Array, sp: int) -> Vector2:
	## (Breite, Höhe) relativ zum Modell
	var h: float = t[3]
	var s := clampf(h / float(HEIGHT[sp]), 0.45, 1.75)
	var r := hash01(float(t[1]), float(t[0]))
	var w := lerpf(0.86, 1.16, r)
	if t.size() > 6 and String(t[6]) != "" and float(t[5]) > 1.05:
		w = clampf(float(t[5]) / (float(RADIUS[sp]) * s), BREITE.x, BREITE.y)       # gemessener Kronenradius (Kataster)
	return Vector2(s * w, s)


## Fehlerkennungen aus der Baumliste einer Kachel nehmen, dazu Bäume, in deren Krone eine Laterne stünde (Laserscan und
## Laternenkataster weichen um ein bis zwei Meter voneinander ab, die Laterne hat Vorrang). Ändert die Liste selbst:
## Dressing (Stämme, Kollision) und TreeLOD zählen die Bäume nach derselben Nummer.
## Hier wird auch der Kronenradius begrenzt: Das Baumkataster enthält Kommafehler (455,5 m bei einem 22 m hohen Baum)
static func bereinige(trees: Array, lamps: Array = []) -> void:
	var masten := {}
	for l in lamps:
		var p := Vector2(l[0], l[1])
		for o in [Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1)]:
			var k := Vector2i(((p + o * LATERNE) / (2.0 * LATERNE)).floor())
			if not masten.has(k):
				masten[k] = PackedVector2Array()
			masten[k].append(p)
	for i in range(trees.size() - 1, -1, -1):
		var p := Vector2(trees[i][0], trees[i][1])
		trees[i][5] = minf(trees[i][5], minf(KRONE_ANTEIL * float(trees[i][3]), KRONE_MAX))
		for q in masten.get(Vector2i((p / (2.0 * LATERNE)).floor()), PackedVector2Array()):
			if p.distance_squared_to(q) < LATERNE * LATERNE:
				trees.remove_at(i)
				break
	for poly in KEINE_BAEUME:
		var ring := PackedVector2Array(poly)
		for i in range(trees.size() - 1, -1, -1):
			var p := Vector2(trees[i][0], trees[i][1])
			if absf(p.x - ring[0].x) < 200.0 and absf(p.y - ring[0].y) < 200.0 and Geometry2D.is_point_in_polygon(p, ring):
				trees.remove_at(i)


## Ab dieser Abweichung zählt das fertige Gelände statt der Fußhöhe aus den Kartendaten
const FUSS_SPIEL := 0.3
const MAUER_NAH := 2.0              # so nah an einer Stützmauer kann der Laserscan Mauerkrone und Baum verwechseln
const MAUER_DICKE := 1.7            # halbe Dicke der Terrassenmauern (walls.gd), darunter ist das Gelände abgesenkt

static func auf_gelaende(trees: Array, terrain: Terrain, barriers: Array) -> void:
	## Die Kartendaten tragen die Fußhöhe aus dem Rohraster. Treppen, Terrassen und Straßen werden im Spiel eingeebnet,
	## Bäume rücken von Hauswänden ab: Erst das fertige Gelände sagt, wo der Fuß steht. Ausnahme sind Bäume auf einer
	## Mauerkrone, unter ihnen liegt das Gelände am Mauerfuß.
	var mauern := {}                 # Rasterzelle (4 m) -> Mauerstücke [a, b] in Reichweite
	for br: Dictionary in barriers:
		if not String(br.get("kind", "")) in ["retaining_wall", "city_wall"]:
			continue
		var pts: Array = br["pts"]
		for i in pts.size() - 1:
			var a := Vector2(pts[i][0], pts[i][1])
			var b := Vector2(pts[i + 1][0], pts[i + 1][1])
			var rc := Rect2(a, Vector2.ZERO).expand(b).grow(MAUER_NAH)
			for cx in range(floori(rc.position.x / 4.0), floori(rc.end.x / 4.0) + 1):
				for cz in range(floori(rc.position.y / 4.0), floori(rc.end.y / 4.0) + 1):
					var c := Vector2i(cx, cz)
					if not mauern.has(c):
						mauern[c] = []
					mauern[c].append([a, b])
	for i in range(trees.size() - 1, -1, -1):
		var t: Array = trees[i]
		var p := Vector2(t[0], t[1])
		var fuss := float(t[2])
		var spitze := fuss + float(t[3])
		var scan := t.size() < 7 or String(t[6]) == ""        # aus dem Laserscan: Die Spitze ist gemessen, der Fuß nur der nächste Rasterpunkt
		var y := terrain.height_at(p.x, p.y)
		var stufe := {}
		var zelle := Vector2i((p / 4.0).floor())
		if mauern.has(zelle):
			stufe = _mauerstufe(p, mauern[zelle], terrain)
		# Fuß unten an der Mauer, Spitze knapp über der oberen Ebene: Das ist die Brüstung und kein Baum
		if scan and not stufe.is_empty() and fuss < stufe["oben"] - 2.5 and spitze > stufe["oben"] - 1.0 and spitze < stufe["oben"] + 2.5:
			trees.remove_at(i)
			continue
		if absf(fuss - y) <= FUSS_SPIEL:
			continue
		var weit := absf(fuss - y) > 1.0
		if not stufe.is_empty() and stufe["abstand"] < MAUER_DICKE:
			if scan:                     # hinter die Mauerkrone auf die obere Ebene
				p = stufe["platz"]
				t[0] = p.x
				t[1] = p.y
				y = terrain.height_at(p.x, p.y)
			elif absf(fuss - stufe["oben"]) < absf(fuss - stufe["unten"]):
				y = stufe["oben"]
		if scan and weit:
			if spitze - y < 2.5:
				trees.remove_at(i)
				continue
			t[3] = spitze - y
			t[5] = minf(0.3 * float(t[3]) + 0.9, 8.5)      # Kronenradius wie in tools/vegetation.py
		t[2] = y


static func _mauerstufe(p: Vector2, stuecke: Array, terrain: Terrain) -> Dictionary:
	## Höhen beiderseits der nächsten Stützmauer; leer, wenn keine nah genug ist oder sie weniger als 2,5 m hält
	var nah := MAUER_NAH
	var fuss := Vector2.ZERO
	var quer := Vector2.ZERO
	for st: Array in stuecke:
		var q := Geometry2D.get_closest_point_to_segment(p, st[0], st[1])
		if p.distance_to(q) < nah:
			nah = p.distance_to(q)
			fuss = q
			quer = (st[1] - st[0]).normalized().orthogonal()
	if quer == Vector2.ZERO:
		return {}
	var l := terrain.height_at(fuss.x + quer.x * 3.0, fuss.y + quer.y * 3.0)
	var r := terrain.height_at(fuss.x - quer.x * 3.0, fuss.y - quer.y * 3.0)
	if absf(l - r) < 2.5:
		return {}
	return {"oben": maxf(l, r), "unten": minf(l, r), "abstand": nah, "platz": fuss + quer * (2.2 if l > r else -2.2)}


# --- Fernbäume einer Kachel -----------------------------------------------------------------------------------------

## Baut die Fernbäume einer Kachel (ein MultiMesh je 250-m-Zelle, alle Arten zusammen; läuft im Arbeits-Thread) und
## liefert die Daten für TreeLOD: pos, sp, xf je Baum, mm/mi = Fernbild, insts = fertige Knoten,
## cells = Nahzellen {Vector2i: {Art: [Baumnummern]}}.
static func build_tile(trees: Array, terrain: Terrain) -> Dictionary:
	var pos := PackedVector3Array()
	var sp := PackedInt32Array()
	var xfs: Array = []
	var mm_ref: Array = []
	var mm_idx := PackedInt32Array()
	var cells := {}
	var far := {}
	var insts: Array = []
	var efeu := {}                 # Nahzelle -> [Lagen am Stamm, Lagen am Boden]
	var elbe := elbe_near(terrain.center, 1700.0)
	for t in trees:
		var x: float = t[0]
		var z: float = t[1]
		var p := Vector3(x, float(t[2]) - 0.06, z)
		var forest := terrain.cover_at(x, z).g
		var s := pick(t, forest, meadow(x, p.y, z, elbe))
		var sc := scale_for(t, s)
		var i := pos.size()
		pos.append(p)
		sp.append(s)
		xfs.append(Transform3D(Basis(Vector3.UP, hash01(x, z) * TAU).scaled(Vector3(sc.x, sc.y, sc.x)), p))
		mm_ref.append(null)
		mm_idx.append(0)
		var ck := Vector2i(floori(x / NEAR_CELL), floori(z / NEAR_CELL))
		if not cells.has(ck):
			cells[ck] = {}
		if not (cells[ck] as Dictionary).has(s):
			cells[ck][s] = []
		(cells[ck][s] as Array).append(i)
		var fk := Vector2i(floori(x / FAR_CELL), floori(z / FAR_CELL))
		if not far.has(fk):
			far[fk] = []
		(far[fk] as Array).append(i)
		# Efeu am Stamm: im Teppich an den meisten alten Bäumen, sonst nur vereinzelt
		if forest > 0.45 and EFEU_STAMM.has(s) and float(t[3]) > 11.0:
			var e := hash01(z * 0.37, x * 0.61)
			if e < 0.05 + 0.50 * efeu_feld(x, z):
				if not efeu.has(ck):
					efeu[ck] = [[], []]
				var dick: float = float(EFEU_STAMM[s]) / 0.30 * sc.x
				efeu[ck][0].append(Transform3D(Basis(Vector3.UP, e * 97.0).scaled(Vector3(dick, sc.y * lerpf(0.8, 1.3, fposmod(e * 53.0, 1.0)), dick)), p))
				for q in 4:
					var a := e * 41.0 + q * 1.7
					var w := 0.30 * dick + 0.42 + 0.12 * (q % 2)
					efeu[ck][1].append(am_boden(terrain, x + cos(a) * w, z + sin(a) * w, a * 3.0, 0.85 + 0.1 * (q % 3)))
	if not efeu.is_empty():
		var nah := Nahteile.new()
		for ck in efeu:
			boden_legen(nah, "efeu_stamm", efeu[ck][0], NEAR_CELL * 0.7)
			boden_legen(nah, "efeu_a", efeu[ck][1], NEAR_CELL * 0.7)
		insts.append(nah)
	for fk in far:
		var list: Array = far[fk]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		mm.mesh = _far_quad
		var bx: Array = []
		var cd: Array = []
		for k in list.size():
			var i: int = list[k]
			bx.append(xfs[i])
			cd.append(Color(float(sp[i]), 0.0, 0.0, 0.0))
			mm_ref[i] = mm
			mm_idx[i] = k
		RenderUtil.fill_multimesh(mm, bx, Transform3D.IDENTITY, [], cd, true)          # umgefahrene Bäume: TreeLOD.remove_tree
		var inst := MultiMeshInstance3D.new()
		inst.multimesh = mm
		inst.visibility_range_end = FAR_END + FAR_CELL
		inst.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		insts.append(inst)
		# Schatten als eigener Knoten: Sein Shader schreibt die Tiefe, im Bild würde das die frühe Tiefenprüfung kosten
		var sh := MultiMeshInstance3D.new()
		sh.multimesh = mm
		sh.material_override = _far_schatten
		sh.visibility_range_end = FAR_CAST + FAR_CELL
		sh.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		sh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		insts.append(sh)
	return {"pos": pos, "sp": sp, "xf": xfs, "mm": mm_ref, "mi": mm_idx, "cells": cells, "insts": insts}
