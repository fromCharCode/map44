class_name Fahrgaeste
extends Node3D
## Sitzende Fahrgäste eines Raums in Bahn, Bus oder Bergbahn. Von Weitem sind es die einfachen Figuren der Weißen Flotte in wenigen
## gemeinsamen Netzen. Wer selbst einsteigt oder an der Tür steht, sitzt ihnen auf einen Meter gegenüber: Dort treten die Figuren der
## Fußgänger an ihre Stelle, in einer der Haltungen aus tools/peds/sitzen.py. Danach bewegen sich nur Brust und Kopf: Sie atmen und sehen sich um.

const HALTUNGEN := "res://assets/models/peds/sitzen.json"
const NAH := 6.0                 # ab hier sitzt die gute Figur
const FERN := 7.5                # und bleibt bis hier, damit sie beim Platzwechsel nicht hin und her springt
const HOECHSTENS := 8            # so viele gute Figuren zugleich, über alle Räume des Fahrzeugs
const STUFE_EINFACH := 9.0
# [Modell, Art wie in Peds.MODELS, Häufigkeit]. Am häufigsten die zwei mit Haarsträhnen und gewebtem Stoff, dazu alle mit Mütze, Hut,
# Tuch oder Locken. Die glatten Frisuren der übrigen sehen aus einem Meter wie Helme aus, und Röcke stünden im Sitzen ab
const FIGUREN := [["ped_frau1", "f", 5], ["ped_mann1", "m", 5], ["ped_frau5", "f", 2], ["ped_frau6", "f", 1], ["ped_mann3", "m", 2], ["ped_mann5", "m", 2], ["ped_senior", "a", 2]]
const FAHRER := ["ped_mann1", "ped_frau1", "ped_mann5"]
# Sichtweite der Stufen. Im Wagen ist fast immer jemand näher als 3 m, weiter hinten genügt die mittlere Stufe
const STUFEN := {"_mid": Vector2(3.2, 9.0), "_far": Vector2(9.0, 40.0), "_min": Vector2(0.0, 0.0)}

static var _daten := {}
static var _stoffe := {}         # Werkstoff der Fußgänger -> dasselbe mit Innenlicht
static var _los: Array = []      # Modelle nach Häufigkeit

var _sitze: Array = []           # [[Sitzfläche, Gier (0 = Blick nach +z), Fahrer?], …]
var _gruppen: Array = []         # [{netze: [MultiMesh], lage: [Transform3D], farben: [Color], sitz: [Nummer]}]
var _fein := {}                  # Sitznummer -> gute Figur
var _wer: Array = []             # je Sitz die gute Figur, die dort sitzen wird
var _saat := 0
var _leben := {}                 # Sitznummer -> Bewegung: {sk, brust, kopf, hals, …}
var _vor := 0.0                  # so weit sitzt die gute Figur weiter vorn als die einfache


## vor: Die einfachen Figuren lehnen sich nicht an, die guten brauchen den Platz bis zur Lehne
static func neu(an: Node3D, sitze: Array, saat: int, weit: float, vor: float) -> Fahrgaeste:
	var g := Fahrgaeste.new()
	g.name = "Gäste"
	g._sitze = sitze
	g._saat = saat
	g._vor = vor
	an.add_child(g)
	g._verteilen()
	g._einfache(weit)
	return g


## Wer sitzt wo? Auf den zwei Plätzen davor sitzt immer jemand anderes, Zwillinge nebeneinander fielen sofort auf
func _verteilen() -> void:
	if _los.is_empty():
		for f: Array in FIGUREN:
			for _k in int(f[2]):
				_los.append(f)
	var rng := RandomNumberGenerator.new()
	rng.seed = _saat * 15485863 + 5
	for i in _sitze.size():
		if (_sitze[i] as Array).size() > 2 and bool(_sitze[i][2]):
			var nm: String = FAHRER[rng.randi() % FAHRER.size()]
			_wer.append([nm, "f" if nm.begins_with("ped_frau") else "m"])
			continue
		var f: Array = _los[rng.randi() % _los.size()]
		while (i > 0 and f[0] == _wer[i - 1][0]) or (i > 1 and f[0] == _wer[i - 2][0]):
			f = _los[rng.randi() % _los.size()]
		_wer.append(f)


func _einfache(weit: float) -> void:
	Boats._gaeste_laden()
	var rng := RandomNumberGenerator.new()
	rng.seed = _saat * 7919 + 13
	var wer := {}
	for i in _sitze.size():
		var hal := "sitzt%d" % posmod(_saat + (i % 2) * (1 + _saat % 3), 4)          # zwei Haltungen je Raum, sonst wird es ein Zeichenaufruf je Gast
		if not wer.has(hal):
			wer[hal] = {"netze": [], "lage": [], "farben": [], "sitz": []}
		var g := float(_sitze[i][1]) + rng.randf_range(-0.10, 0.10)
		wer[hal]["lage"].append(Transform3D(Basis(Vector3.UP, g).scaled(Vector3.ONE * rng.randf_range(0.93, 1.03)), _sitze[i][0]))
		wer[hal]["farben"].append(Color(rng.randf() * rng.randf(), rng.randf(), rng.randf(), rng.randf()))
		wer[hal]["sitz"].append(i)
	for h: String in wer:
		var netze: Array = Boats._gast_netze.get(h, [])
		var gr: Dictionary = wer[h]
		for st in mini(netze.size(), 2):
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_custom_data = true
			mm.mesh = netze[st]                 # vor dem Füllen, sonst liest Godot den Puffer von der Grafikkarte zurück
			RenderUtil.fill_multimesh(mm, gr["lage"], Transform3D.IDENTITY, [], gr["farben"])
			var mi := MultiMeshInstance3D.new()
			mi.multimesh = mm
			mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.visibility_range_begin = 0.0 if st == 0 else STUFE_EINFACH
			mi.visibility_range_end = STUFE_EINFACH if st == 0 else weit
			mi.custom_aabb = SteamerModel.huelle(netze, gr["lage"])
			mi.material_override = _einfach_innen()
			add_child(mi)
			gr["netze"].append(mm)
		_gruppen.append(gr)


static func _einfach_innen() -> ShaderMaterial:
	if not _stoffe.has("einfach"):
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/ship_guest.gdshader")
		m.set_shader_parameter("innen", 1.0)
		_stoffe["einfach"] = m
	return _stoffe["einfach"]


## Gute Figuren rund um den Augpunkt setzen und weiter entfernte wieder wegräumen. Höchstens eine neue je Aufruf, das Anlegen dauert
## ein bis zwei Millisekunden. frei: so viele dürfen noch dazukommen. Rückgabe: Es kam eine dazu
func pflegen(auge: Vector3, frei: int) -> bool:
	var ich := global_transform.affine_inverse() * auge
	var best := -1
	var best_d := NAH
	var anders := false
	for i in _sitze.size():
		var d := ich.distance_to((_sitze[i][0] as Vector3) + Vector3(0.0, 0.6, 0.0))
		if _fein.has(i):
			if d > FERN:
				(_fein[i] as Node3D).queue_free()
				_fein.erase(i)
				_leben.erase(i)
				anders = true
		elif frei > 0 and d < best_d:
			best_d = d
			best = i
	if best >= 0:
		_fein[best] = _figur(best)
		anders = true
	if anders:
		_einfache_zeigen()
	return best >= 0


## Abstand des nächsten Gasts in einfacher Form (x) und der fernsten guten Figur (y) zum Auge, -1 = gibt es nicht
func spanne(auge: Vector3) -> Vector2:
	var ich := global_transform.affine_inverse() * auge
	var r := Vector2(-1.0, -1.0)
	for i in _sitze.size():
		var d := ich.distance_to((_sitze[i][0] as Vector3) + Vector3(0.0, 0.6, 0.0))
		if _fein.has(i):
			r.y = maxf(r.y, d)
		elif d < NAH and (r.x < 0.0 or d < r.x):
			r.x = d
	return r


## Die fernste gute Figur gibt ihren Platz im Kontingent frei, weil jemand Näheres noch die einfache Form hat
func fernste_weg(auge: Vector3) -> void:
	var ich := global_transform.affine_inverse() * auge
	var fern := -1
	var weit := -1.0
	for i: int in _fein:
		var d := ich.distance_to((_sitze[i][0] as Vector3) + Vector3(0.0, 0.6, 0.0))
		if d > weit:
			weit = d
			fern = i
	if fern >= 0:
		(_fein[fern] as Node3D).queue_free()
		_fein.erase(fern)
		_leben.erase(fern)
		_einfache_zeigen()


func raeumen() -> void:
	if _fein.is_empty():
		return
	for i: int in _fein:
		(_fein[i] as Node3D).queue_free()
	_fein.clear()
	_leben.clear()
	_einfache_zeigen()


func anzahl_fein() -> int:
	return _fein.size()


## Wo die gute Figur sitzt, schrumpft die einfache auf null. Der ganze Puffer geht neu an die Grafikkarte, einzelne Lagen zu setzen
## würde ihn vorher zurücklesen
func _einfache_zeigen() -> void:
	for gr: Dictionary in _gruppen:
		var orte: Array = []
		for k in (gr["sitz"] as Array).size():
			var x: Transform3D = gr["lage"][k]
			orte.append(Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), x.origin) if _fein.has(gr["sitz"][k]) else x)
		for mm: MultiMesh in gr["netze"]:
			mm.buffer = RenderUtil.puffer(orte, Transform3D.IDENTITY, false, [], true, gr["farben"])


func _figur(i: int) -> Node3D:
	var rng := RandomNumberGenerator.new()
	rng.seed = _saat * 104729 + i * 31 + 7
	var fahrer: bool = (_sitze[i] as Array).size() > 2 and bool(_sitze[i][2])
	var wer: Array = _wer[i]
	var g := float(_sitze[i][1])
	var n := Node3D.new()
	n.name = "Fahrgast_%d" % i
	n.position = (_sitze[i][0] as Vector3) + Vector3(sin(g), 0.0, cos(g)) * _vor
	n.basis = Basis(Vector3.UP, g + PI + rng.randf_range(-0.07, 0.07)).scaled(Vector3.ONE * (1.0 if fahrer else rng.randf_range(0.955, 1.03)))
	setzen(n, String(wer[0]), String(wer[1]), rng, 4 if fahrer else rng.randi() % 4, fahrer)
	_beleben(i, n, rng, fahrer)
	add_child(n)
	n.reset_physics_interpolation()
	return n


## Ausgangshaltung von Brust, Hals und Kopf merken, dazu je Knochen die Achsen der Figur in seinem eigenen Raum
func _beleben(i: int, n: Node3D, rng: RandomNumberGenerator, fahrer: bool) -> void:
	var sk := n.find_child("Skeleton3D", true, false) as Skeleton3D
	if sk == null:
		return
	var l := {"sk": sk, "t": rng.randf() * 20.0, "ruhig": 0.25 if fahrer else 1.0, "takt": rng.randf_range(1.35, 1.75), "gier": 0.0, "nick": 0.0, "ziel": Vector2.ZERO, "bis": rng.randf_range(0.5, 5.0), "k": []}
	for b: Array in [["Spine2", 0.0, 1.0], ["Neck", 0.45, -0.5], ["Head", 0.55, -0.5]]:
		var k := sk.find_bone(b[0])
		if k < 0:
			return
		var eltern := sk.get_bone_global_pose(sk.get_bone_parent(k)).basis.orthonormalized().inverse()
		(l["k"] as Array).append([k, sk.get_bone_pose_rotation(k), (eltern * Vector3.UP).normalized(), (eltern * Vector3.RIGHT).normalized(), float(b[1]), float(b[2])])
	_leben[i] = l


## Atmen und Umsehen. Wer weiter als 2,5 m weg sitzt, bewegt sich nur in jedem dritten Bild: Jede Änderung am Skelett rechnet das Netz neu
func bewegen(delta: float, auge: Vector3) -> void:
	var bild := Engine.get_process_frames()
	for i: int in _leben:
		var l: Dictionary = _leben[i]
		l["t"] += delta
		l["bis"] -= delta
		if float(l["bis"]) <= 0.0:
			# meist geradeaus oder aufs Telefon, ab und zu für ein paar Sekunden zur Seite
			var weg := randf() < 0.55
			l["ziel"] = Vector2(randf_range(-0.75, 0.75), randf_range(-0.10, 0.12)) * float(l["ruhig"]) if weg else Vector2(randf_range(-0.08, 0.08), 0.0)
			l["bis"] = randf_range(1.5, 4.0) if weg else randf_range(3.0, 9.0)
		if (bild + i) % 3 != 0 and auge.distance_squared_to((_fein[i] as Node3D).global_position) > 9.0:
			l["rest"] = float(l.get("rest", 0.0)) + delta
			continue
		var w := 1.0 - exp(-3.2 * (delta + float(l.get("rest", 0.0))))
		l["rest"] = 0.0
		l["gier"] = lerpf(l["gier"], (l["ziel"] as Vector2).x, w)
		l["nick"] = lerpf(l["nick"], (l["ziel"] as Vector2).y, w)
		var atem := sin(float(l["t"]) * float(l["takt"])) * 0.013
		var sk: Skeleton3D = l["sk"]
		for k: Array in l["k"]:
			var anteil: float = k[4]
			sk.set_bone_pose_rotation(k[0], Quaternion(k[2], float(l["gier"]) * anteil) * Quaternion(k[3], float(l["nick"]) * anteil + atem * float(k[5])) * (k[1] as Quaternion))


## Eine Figur unter n anlegen, Nullpunkt = Sitzfläche unter der Hüfte, Blick nach -z
static func setzen(n: Node3D, datei: String, art: String, rng: RandomNumberGenerator, haltung: int, fahrer := false) -> void:
	var pfad := Peds.DIR + datei + ".glb"
	if _daten.is_empty():
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(HALTUNGEN))
		_daten = (d as Dictionary)["figuren"] if d is Dictionary else {"": []}
	if not ResourceLoader.exists(pfad) or not _daten.has(datei):
		return
	var f := (load(pfad) as PackedScene).instantiate() as Node3D
	var anim := f.find_child("AnimationPlayer", true, false)
	if anim:
		anim.get_parent().remove_child(anim)
		anim.free()
	n.add_child(f)
	var sk := f.find_child("Skeleton3D", true, false) as Skeleton3D
	var h: Dictionary = (_daten[datei] as Array)[haltung]
	for b: String in h["q"]:
		var k := sk.find_bone(b)
		if k >= 0:
			var q: Array = h["q"][b]
			sk.set_bone_pose_rotation(k, Quaternion(q[0], q[1], q[2], q[3]).normalized())
	var hp: Array = h["hip"]
	sk.set_bone_pose_position(sk.find_bone("Hips"), Vector3(hp[0], hp[1], hp[2]))
	var arm := f.find_child("Armature", true, false)
	var ex: Dictionary = arm.get_meta("extras", {}) if arm else {}
	var stoff: Array = Peds.mats_of(f)
	if stoff.is_empty():
		stoff = [Peds.material()]
	var farben := _kleidung(art, rng, fahrer)
	farben["c_look"] = Vector4(float(ex.get("height", 1.75)), rng.randf(), float(ex.get("cut", 1.0)), float({"f": 0, "m": 1, "k": 2, "a": 3}[art]))
	var stufig := stoff.size() > 1
	for q: MeshInstance3D in f.find_children("*", "MeshInstance3D", true, false):
		var weite := Vector2(0.0, 3.2 if stufig else 40.0)
		for s: String in STUFEN:
			if String(q.name).ends_with(s):
				weite = STUFEN[s]
		if weite.y <= 0.0:
			q.get_parent().remove_child(q)
			q.free()
			continue
		q.visibility_range_begin = weite.x
		q.visibility_range_end = weite.y
		q.visibility_range_begin_margin = weite.x * 0.05
		q.visibility_range_end_margin = weite.y * 0.05
		q.custom_aabb = AABB(Vector3(-0.45, -0.55, -1.0), Vector3(0.9, 1.55, 1.4))
		q.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		q.lod_bias = 1.6
		for s in q.mesh.get_surface_count():
			q.set_surface_override_material(s, _innen(stoff[mini(s, stoff.size() - 1)]))
		for k: String in farben:
			q.set_instance_shader_parameter(k, farben[k])


static func _innen(m: ShaderMaterial) -> ShaderMaterial:
	if not _stoffe.has(m):
		var r := m.duplicate() as ShaderMaterial
		r.set_shader_parameter("innen", 1.0)
		_stoffe[m] = r
	return _stoffe[m]


## Farben wie bei den Fußgängern (Peds._dress), der Fahrer trägt Dunkelblau
static func _kleidung(art: String, rng: RandomNumberGenerator, fahrer: bool) -> Dictionary:
	var oben: Color = _aus(Peds.TOP_VIV, rng) if rng.randf() < 0.2 else _aus(Peds.TOP, rng)
	var unten: Color = _aus(Peds.BOTTOM, rng)
	if fahrer:
		oben = Color(0.13, 0.16, 0.24)
		unten = Color(0.10, 0.11, 0.14)
	var haar: Color = _aus(Peds.HAIR_OLD, rng) if art == "a" or (art == "m" and rng.randf() < 0.15) else _aus(Peds.HAIR, rng)
	var r := {"c_skin": _aus(Peds.SKIN, rng), "c_hair": haar, "c_top": oben, "c_bottom": unten, "c_shoes": _aus(Peds.SHOES, rng), "c_acc": _aus(Peds.ACC, rng),
			"c_top2": _aus(Peds.TOP2, rng)}
	for k: String in r:
		var l := (r[k] as Color).srgb_to_linear()
		r[k] = Vector3(l.r, l.g, l.b)
	return r


# --- Sitze ---------------------------------------------------------------------------------------------------------------

## Ausgearbeitete Sitze statt der einfachen des Wagens, solange jemand mitfährt oder an der Tür steht.
## plaetze: [[Ort auf dem Boden, 1 = Blick nach vorn oder −1 = nach hinten, Breite], …] im Raum von innen
static func sitze(innen: MeshInstance3D, plaetze: Array, stoff: Material) -> void:
	var mi := innen.get_node_or_null("Sitze") as MultiMeshInstance3D
	if mi == null and not plaetze.is_empty():
		var pfad := "res://assets/models/props/fahrgastsitz.glb"
		if not ResourceLoader.exists(pfad):
			return
		if not _stoffe.has("sitz"):
			var g := (load(pfad) as PackedScene).instantiate()
			_stoffe["sitz"] = (g.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
			g.free()
		var orte: Array = []
		var farben: Array = []
		var huelle := AABB(plaetze[0][0], Vector3.ZERO)
		for p: Array in plaetze:
			var o: Vector3 = p[0]
			orte.append(Transform3D(Basis(Vector3.UP, 0.0 if float(p[1]) > 0.0 else PI).scaled_local(Vector3(p[2], 1.0, 1.0)), o))
			farben.append(Color(o.x, o.y, o.z, 0.0 if float(p[1]) > 0.0 else 1.0))
			huelle = huelle.expand(o)
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		mm.mesh = _stoffe["sitz"]
		RenderUtil.fill_multimesh(mm, orte, Transform3D.IDENTITY, [], farben)
		mi = MultiMeshInstance3D.new()
		mi.name = "Sitze"
		mi.multimesh = mm
		mi.material_override = stoff
		mi.custom_aabb = huelle.grow(0.5).expand(huelle.position + Vector3(0.0, 1.2, 0.0))
		mi.gi_mode = innen.gi_mode
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		innen.add_child(mi)
		mi.reset_physics_interpolation()
	if mi:
		mi.visible = not plaetze.is_empty()
		innen.set_instance_shader_parameter("neue_sitze", 1.0 if mi.visible else 0.0)


## Im Wagen regnet es nicht: Kasten für den Regen in env_manager.gd (Gruppe „trocken“). Nur die vier nächsten zählen, deshalb meldet
## mitfahrt.gd allein den Wagen an, in dem jemand sitzt, und beim Aussteigen wieder ab
static func trocken(an: Node3D, raum: AABB) -> Node3D:
	var t := Node3D.new()
	t.name = "Trocken"
	t.transform = Transform3D(Basis.from_scale(raum.size), raum.get_center())
	t.add_to_group("trocken")
	an.add_child(t)
	return t


## Der Bus hat eigene Werkstoffe, seine Sitze teilen sich den Shader der Bahn
static func bus_stoff() -> ShaderMaterial:
	if not _stoffe.has("bus"):
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/tram_inner.gdshader")
		m.set_shader_parameter("strip", Vector2(0.68, 2.40))
		m.set_shader_parameter("half_width", 1.20)
		m.set_shader_parameter("floor_y", 0.35)
		m.set_shader_parameter("am_tag", 0.06)
		bezug(m, "bus")
		_stoffe["bus"] = m
	return _stoffe["bus"]


## Sitzbezug und die dazugehörigen Farben von Schale, Stangen und Haltebügel, nach Fotos der Fahrzeuge (tools/fahrgastraum/bezug.py)
static func bezug(m: ShaderMaterial, welcher: String) -> void:
	var pfad := "res://assets/textures/bezug_%s.png" % welcher
	if ResourceLoader.exists(pfad):
		m.set_shader_parameter("bezug", load(pfad))
	match welcher:
		"loewe":                 # NGT DX DD: schwarz glänzende Rahmen, hellgraue Stangen, Bügel aus Edelstahl
			m.set_shader_parameter("bezug_art", 1)
			m.set_shader_parameter("rapport", Vector2(0.84, 0.96))
			m.set_shader_parameter("fuge", 0.775)
			m.set_shader_parameter("schale_c", Vector3(0.012, 0.012, 0.014))
			m.set_shader_parameter("stange_c", Vector3(0.26, 0.28, 0.30))
			m.set_shader_parameter("buegel_c", Vector3(0.24, 0.24, 0.245))
			m.set_shader_parameter("buegel_metall", 0.55)
		"bus":                   # schwarze Schalen in gelben Rohren
			m.set_shader_parameter("bezug_art", 2)
			m.set_shader_parameter("rapport", Vector2(0.70, 0.70))
			m.set_shader_parameter("fuge", 0.755)
			m.set_shader_parameter("schale_c", Vector3(0.020, 0.021, 0.024))
			m.set_shader_parameter("buegel_c", Vector3(0.62, 0.36, 0.010))


static func _aus(farben: Array, rng: RandomNumberGenerator) -> Color:
	return farben[rng.randi() % farben.size()]
