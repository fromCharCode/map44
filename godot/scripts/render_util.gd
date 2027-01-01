class_name RenderUtil
extends RefCounted
## Kleine Render-Hilfen.

const PAUSE_JE := 6                         # so viele MultiMeshes füllt ein Bau-Faden zwischen zwei Pausen
static var _aufrufe: Array = _faecher()     # Zähler je Faden für _pause()


## Nimmt alle Geometrie unter root aus der globalen Beleuchtung (SDFGI) heraus.
## Godot behandelt jede GeometryInstance3D standardmäßig als GI_MODE_STATIC: bewegte Objekte (Autos, Fußgänger,
## Bahnen) zwingen SDFGI dann ständig zum Neu-Voxelisieren, und zehntausende Kleinteile (Schilder, Poller, Laub)
## werden in die GI-Felder gerastert, ohne sichtbar zum indirekten Licht beizutragen. In Gelände, Gebäuden,
## Straßen und Mauern bleibt GI an.
static func gi_off(root: Node) -> void:
	if root == null:
		return
	var stack: Array = [root]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		if n is GeometryInstance3D:
			(n as GeometryInstance3D).gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		for c in n.get_children():
			stack.append(c)


## Sichtweite für ein Netz, das viele Dinge einer Zelle zusammenfasst. Godot misst visibility_range ab der Mitte der Hülle:
## In einer Zelle von 125 m verschwand ein Papierkorb am Rand mit 120 m Sichtweite schon 32 m vor der Kamera.
## half = halbe Ausdehnung der Hülle in der Ebene. Das nächste Teil bleibt so mindestens auf 65 % der Sichtweite sichtbar.
static func cell_range(want: float, half: float) -> float:
	return maxf(want, want * 0.65 + half)


static func half_extent(xfs: Array) -> float:
	if xfs.is_empty():
		return 0.0
	var o: Vector3 = (xfs[0] as Transform3D).origin
	var lo := Vector2(o.x, o.z)
	var hi := lo
	for x: Transform3D in xfs:
		var p := Vector2(x.origin.x, x.origin.z)
		lo = lo.min(p)
		hi = hi.max(p)
	return lo.distance_to(hi) * 0.5


static func mesh_half(mesh: Mesh) -> float:
	var s := mesh.get_aabb().size
	return Vector2(s.x, s.z).length() * 0.5


## Füllt ein MultiMesh mit EINEM RenderingServer-Aufruf (Puffer) statt je Instanz einem.
## Aufrufe aus dem Kachel-Thread landen in Godots Befehlswarteschlange und werden im Haupt-Thread abgearbeitet:
## 50 000–100 000 Einzelaufrufe je Kachel ergaben Ruckler von 100–200 ms.
## xfs: Array[Transform3D]; part_xf wird rechts angehängt (Teil-Versatz im Modell); colors/custom optional
## (nur wenn mm.use_colors / mm.use_custom_data vor dem Aufruf gesetzt sind). einzeln: Plätze werden im Spiel einzeln geändert.
static func fill_multimesh(mm: MultiMesh, xfs: Array, part_xf: Transform3D = Transform3D.IDENTITY, colors: Array = [], custom: Array = [], einzeln := false) -> void:
	## mm.mesh muss vorher gesetzt sein. Kommt das Netz erst nach dem Puffer, liest Godot ihn für die Hülle von der Grafikkarte zurück
	## (MeshStorage::_multimesh_set_mesh), und der Hauptfaden wartet, bis sie mit allem fertig ist
	if mm.mesh == null and OS.has_feature("editor"):
		push_warning("fill_multimesh: Netz vor dem Füllen setzen")
	var n := xfs.size()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.instance_count = n
	if n == 0:
		return
	# Im Bau-Thread: Die Renderer-Befehle (anlegen, Puffer füllen) führt der Hauptthread beim nächsten Bild aus.
	# Ohne Pause kommen dort Hunderte auf einmal an und das Bild stockt (gemessen 80–100 ms je Kachel).
	if Ladetakt.an:
		Ladetakt.viele(mm)
	else:
		_pause()
	if einzeln:
		# Wird später ein einzelner Platz geändert, braucht Godot eine Kopie im Hauptspeicher. Entsteht sie erst dann, liest es den Puffer von der
		# Grafikkarte zurück und wartet auf sie (MeshStorage::_multimesh_make_local). Ein Platz vor dem Puffer gesetzt legt sie gleich an
		mm.set_instance_transform(0, xfs[0])
	mm.buffer = puffer(xfs, part_xf, mm.use_colors, colors, mm.use_custom_data, custom)


## Eine Pause je PAUSE_JE Aufrufe eines Bau-Fadens. OS.delay_usec(350) dauert dort auf macOS rund 2,8 ms, je Aufruf eine kostete Sekunden.
## Jeder Faden zählt in seinem eigenen Fach. Das Feld behält seine Größe, deshalb braucht es keine Sperre: Träfen zwei Fäden dasselbe
## Fach, verschöbe sich nur eine Pause
static func _pause() -> void:
	var faden := OS.get_thread_caller_id()
	if faden == OS.get_main_thread_id():
		return
	var fach := posmod(faden, _aufrufe.size())
	_aufrufe[fach] += 1
	if _aufrufe[fach] % PAUSE_JE == 0:
		OS.delay_usec(350)


static func _faecher() -> Array:
	var a := []
	a.resize(64)
	a.fill(0)
	return a


## Eigenständige Kopie eines ShaderMaterial. duplicate(), get_property_list() und get_shader_uniform_list() fragen den Shader beim Renderer ab;
## im Kachelfaden wartet jede solche Abfrage auf den Hauptfaden (gemessen rund 26 Bilder je Kopie). Deshalb kommen die Namen aus dem Quelltext.
## Gesetzt wird nur, was in der Vorlage einen Wert hat, der Rest bleibt wie dort auf der Vorgabe des Shaders
static func kopie(vorlage: ShaderMaterial) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.resource_name = vorlage.resource_name
	m.render_priority = vorlage.render_priority
	m.next_pass = vorlage.next_pass
	for k in vorlage.get_meta_list():
		m.set_meta(k, vorlage.get_meta(k))
	if vorlage.shader == null:
		return m
	m.shader = vorlage.shader
	for k in uniformnamen(vorlage.shader.code):
		var wert: Variant = vorlage.get_shader_parameter(k)
		if wert != null:
			m.set_shader_parameter(k, wert)
	return m


## Namen aller Werte eines Shaders, die je Werkstoff gelten, samt eingebundener Dateien. global und instance uniform gehören nicht dazu
static func uniformnamen(code: String) -> PackedStringArray:
	var werte := RegEx.create_from_string("(?m)^[ \\t]*uniform[ \\t]+(?:(?:lowp|mediump|highp)[ \\t]+)?\\w+(?:[ \\t]*\\[[^\\]]*\\])?[ \\t]+(\\w+)")
	var dateien := RegEx.create_from_string("(?m)^[ \\t]*#include[ \\t]+\"([^\"]+)\"")
	var namen := PackedStringArray()
	var gelesen := {}
	var offen: Array[String] = [code]
	while not offen.is_empty():
		var text: String = offen.pop_back()
		for t in werte.search_all(text):
			namen.append(t.get_string(1))
		for t in dateien.search_all(text):
			var pfad := t.get_string(1)
			if gelesen.has(pfad):
				continue
			gelesen[pfad] = true
			var teil := load(pfad) as ShaderInclude
			if teil != null:
				offen.append(teil.code)
	return namen


## Instanzdaten als Zahlenfeld in der Anordnung, die MultiMesh.buffer erwartet
static func puffer(xfs: Array, part_xf: Transform3D, uc: bool, colors: Array, ud: bool, custom: Array) -> PackedFloat32Array:
	var n := xfs.size()
	var stride := 12 + (4 if uc else 0) + (4 if ud else 0)
	var buf := PackedFloat32Array()
	buf.resize(n * stride)
	var has_part := part_xf != Transform3D.IDENTITY
	var j := 0
	for i in n:
		var t: Transform3D = xfs[i]
		if has_part:
			t = t * part_xf
		var b := t.basis
		buf[j] = b.x.x
		buf[j + 1] = b.y.x
		buf[j + 2] = b.z.x
		buf[j + 3] = t.origin.x
		buf[j + 4] = b.x.y
		buf[j + 5] = b.y.y
		buf[j + 6] = b.z.y
		buf[j + 7] = t.origin.y
		buf[j + 8] = b.x.z
		buf[j + 9] = b.y.z
		buf[j + 10] = b.z.z
		buf[j + 11] = t.origin.z
		j += 12
		if uc:
			var c: Color = colors[i] if i < colors.size() else Color.WHITE
			buf[j] = c.r
			buf[j + 1] = c.g
			buf[j + 2] = c.b
			buf[j + 3] = c.a
			j += 4
		if ud:
			var cd: Color = custom[i] if i < custom.size() else Color(0, 0, 0, 0)
			buf[j] = cd.r
			buf[j + 1] = cd.g
			buf[j + 2] = cd.b
			buf[j + 3] = cd.a
			j += 4
	return buf
