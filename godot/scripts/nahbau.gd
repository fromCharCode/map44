class_name Nahbau
extends Node
## Die Einzelteile der großen Bauwerke (Gesimse, Sprossen, Figuren) sind nur aus der Nähe zu sehen, weiter weg steht die Fernstufe.
## Ihre Netze liegen deshalb erst im Speicher, wenn die Kamera herankommt: Unter Metal belegt jeder Puffer mindestens 16 KB, und allein
## die Bauwerke der Altstadt haben davon 185 000, knapp 3 GB. Beim Bau der Kachel stehen dort nur Platzhalter (geruest.gd), aufnehmen()
## nimmt sie heraus, die Knoten bleiben mit Sichtweite und Werkstoffen stehen. Bis alle Netze wieder eingesetzt sind, bleibt die Fernstufe sichtbar, es entsteht nie eine Lücke.

const VORLAUF := 70.0                # so weit vor dem Stufenwechsel wird geladen
const NACHLAUF := 190.0              # so weit dahinter wird wieder freigegeben
const RECHENZEIT_US := 1200          # Netze einsetzen und freigeben je Bild, für alle Kacheln zusammen
const JE_BILD := 6                   # so viele Bauwerke je Kachel und Bild werden geprüft

enum { FERN, GEWUENSCHT, LAEDT, SETZT_EIN, NAH, GIBT_FREI }


class Bau:
	var datei := ""                  # Modell oder seine Teiledatei
	var root: Node3D
	var grob: MeshInstance3D
	var weg := NodePath()            # die Einzelteile hängen an der Fernstufe
	var ab := 0.0                    # hier wechselt die Fernstufe zu den Einzelteilen
	var mitte := Vector3.INF
	var teile: Array = []            # [Knoten, Kennung des Netzes, Werkstoffe je Fläche]
	var stand := FERN
	var stelle := 0
	var netze := {}
	var abstand := INF
	var beginn := 0


static var _wunsch: Array[Bau] = []
static var _laeuft: Bau = null
static var _bild := -1
static var _us := 0

var bauten: Array[Bau] = []
var _zeiger := 0
var _arbeit: Array[Bau] = []


static func aufnehmen(tile: Tile) -> void:
	## Im Kachel-Thread, wenn alle Module fertig sind
	var me := Nahbau.new()
	me.name = "Nahbau"
	for m: Node in tile._mods:
		for c in m.get_children():
			if c is Node3D and c.scene_file_path != "":
				me._bauwerk(c as Node3D)
				if c.has_meta(&"geruest"):
					c.remove_meta(&"geruest")
					var rest := Geruest.nachholen(c as Node3D)
					if rest > 0:
						print("Gerüst %s: %d Teile ohne Fernstufe sofort geladen" % [c.scene_file_path.get_file(), rest])
	if me.bauten.is_empty():
		me.free()
	else:
		tile._mods.append(me)


static func offen() -> int:
	return _wunsch.size() + (1 if _laeuft != null else 0)


func _bauwerk(root: Node3D) -> void:
	var b := Bau.new()
	b.datei = Geruest.teile_datei(root.scene_file_path) if root.has_meta(&"geruest") else root.scene_file_path
	b.root = root
	for n in root.find_children("grob*", "MeshInstance3D", true, false):
		b.grob = n as MeshInstance3D
	if b.grob == null or b.grob.visibility_range_begin <= 0.0:
		return
	b.ab = b.grob.visibility_range_begin
	var weg := NodePath("../" + String(b.grob.name))
	for n in b.grob.get_parent().get_children():
		var g := n as GeometryInstance3D
		if g == null or g.visibility_parent != weg:
			continue
		var netz: Mesh = null
		if g is MeshInstance3D:
			netz = (g as MeshInstance3D).mesh
		elif g is MultiMeshInstance3D and g.has_meta(&"lagen"):
			netz = (g as MultiMeshInstance3D).multimesh.mesh
		if netz == null or not (netz is Netzplatz or netz.resource_path.begins_with(b.datei + "::")):
			continue                                 # Figuren aus der gemeinsamen Bibliothek bleiben
		var stoffe: Array = []
		if g is MeshInstance3D:
			for i in (g as MeshInstance3D).get_surface_override_material_count():
				stoffe.append((g as MeshInstance3D).get_surface_override_material(i))
		b.teile.append([g, (netz as Netzplatz).kennung if netz is Netzplatz else netz.resource_path, stoffe])
		g.visibility_parent = NodePath()             # ohne Netz kennt der Renderer den Knoten nicht und meldet die Abhängigkeit als Fehler
		_netz_setzen(g, null)
	if b.teile.is_empty():
		return
	b.weg = weg
	b.grob.set_meta(&"nah_fehlt", true)
	b.grob.visibility_range_begin = 0.0
	bauten.append(b)


static func _netz_setzen(g: GeometryInstance3D, netz: Mesh) -> void:
	if netz == null:
		if g is MeshInstance3D:
			Ladetakt.freigeben((g as MeshInstance3D).mesh)
		elif (g as MultiMeshInstance3D).multimesh != null:
			Ladetakt.freigeben((g as MultiMeshInstance3D).multimesh.mesh)
	if g is MeshInstance3D:
		(g as MeshInstance3D).mesh = netz
		return
	var mm: MultiMesh = null                         # mitsamt den Lagen freigeben, ein MultiMesh ohne Netz meldet Fehler
	if netz != null:
		mm = MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = netz
		var lagen: Array = g.get_meta(&"lagen")
		mm.instance_count = lagen.size()
		mm.buffer = RenderUtil.puffer(lagen, Transform3D.IDENTITY, false, [], false, [])
	(g as MultiMeshInstance3D).multimesh = mm


func _process(_delta: float) -> void:
	if Engine.get_process_frames() != _bild:
		_bild = Engine.get_process_frames()
		_us = 0
		_laden()
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	for i in mini(JE_BILD, bauten.size()):
		_zeiger = (_zeiger + 1) % bauten.size()
		_pruefen(bauten[_zeiger], cam.global_position)
	while not _arbeit.is_empty() and _us < RECHENZEIT_US:
		var t0 := Time.get_ticks_usec()
		if _schritt(_arbeit[0]):
			_arbeit.pop_front()
		_us += Time.get_ticks_usec() - t0


func _pruefen(b: Bau, auge: Vector3) -> void:
	if not is_instance_valid(b.root) or not is_instance_valid(b.grob) or not b.grob.is_inside_tree():
		return
	if b.mitte == Vector3.INF:
		b.mitte = b.grob.global_transform * b.grob.get_aabb().get_center()
	b.abstand = b.mitte.distance_to(auge) - b.ab
	# Ein umbauter Hof zeigt von außen nur seine Fernstufe (landmarks.gd)
	var soll: bool = b.abstand < VORLAUF and not b.grob.get_meta(&"hof_zu", false)
	if b.stand == FERN and soll:
		b.stand = GEWUENSCHT
		_wunsch.append(b)
	elif b.stand == GEWUENSCHT and not soll:
		b.stand = FERN
		_wunsch.erase(b)
	elif b.stand == LAEDT and not b.netze.is_empty():
		b.stand = SETZT_EIN
		b.stelle = 0
		_arbeit.append(b)
	elif b.stand == NAH and b.abstand > NACHLAUF:
		b.stand = GIBT_FREI
		b.stelle = 0
		b.grob.set_meta(&"nah_fehlt", true)
		b.grob.visibility_range_begin = 0.0
		_arbeit.append(b)


func _schritt(b: Bau) -> bool:
	## Ein Netz einsetzen oder freigeben; wahr, wenn das Bauwerk fertig ist
	if not is_instance_valid(b.root) or not is_instance_valid(b.grob):
		b.netze = {}
		return true
	if b.stelle < b.teile.size():
		var t: Array = b.teile[b.stelle]
		b.stelle += 1
		if not is_instance_valid(t[0]):
			return false
		var g := t[0] as GeometryInstance3D
		if b.stand == GIBT_FREI:
			g.visibility_parent = NodePath()
			_netz_setzen(g, null)
			return false
		var netz: Mesh = b.netze.get(t[1])
		if netz == null:
			push_warning("Nahbau: Netz fehlt in " + b.datei)
			return false
		# Den Schatten wirft die Fernstufe: Das eigene Schattennetz wäre fast die Hälfte der Puffer
		if g.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF and netz is ArrayMesh:
			(netz as ArrayMesh).shadow_mesh = null
		_netz_setzen(g, netz)
		for i in (t[2] as Array).size():
			(g as MeshInstance3D).set_surface_override_material(i, t[2][i])
		g.visibility_parent = b.weg
		return false
	if b.stand == GIBT_FREI:
		b.stand = FERN
		return true
	b.stelle += 1
	if b.stelle < b.teile.size() + 3:                # die neuen Netze sind erst nach ein, zwei Bildern beim Renderer
		_us = RECHENZEIT_US
		return false
	b.netze = {}
	b.stand = NAH
	b.grob.remove_meta(&"nah_fehlt")
	if not b.grob.get_meta(&"hof_zu", false):
		b.grob.visibility_range_begin = b.ab
	if OS.has_environment("DRESDEN_TRACE"):
		print("Nahbau %s: %d Teile nach %d ms, %.0f m vor dem Wechsel" % [b.datei.get_file(), b.teile.size(), Time.get_ticks_msec() - b.beginn, b.abstand])
	return true


static func _laden() -> void:
	## Immer nur ein Modell zugleich, das nächste zuerst
	if _laeuft != null:
		match ResourceLoader.load_threaded_get_status(_laeuft.datei):
			ResourceLoader.THREAD_LOAD_IN_PROGRESS:
				return
			ResourceLoader.THREAD_LOAD_LOADED:
				var res := ResourceLoader.load_threaded_get(_laeuft.datei)
				if res is PackedScene:
					var st := (res as PackedScene).get_state()
					for i in st.get_node_count():
						for j in st.get_node_property_count(i):
							var v: Variant = st.get_node_property_value(i, j)
							if v is Mesh:
								_laeuft.netze[(v as Mesh).resource_path] = v
				else:
					_laeuft.netze = (res.get_meta("netze") as Dictionary).duplicate()
			_:
				push_warning("Nahbau: %s lädt nicht, die Fernstufe bleibt stehen" % _laeuft.datei)
		_laeuft = null
	var naechstes: Bau = null
	for i in range(_wunsch.size() - 1, -1, -1):
		var b := _wunsch[i]
		if not is_instance_valid(b.root):
			_wunsch.remove_at(i)
		elif naechstes == null or b.abstand < naechstes.abstand:
			naechstes = b
	if naechstes == null or World.quitting:
		return
	_wunsch.erase(naechstes)
	naechstes.stand = LAEDT
	naechstes.beginn = Time.get_ticks_msec()
	if ResourceLoader.load_threaded_request(naechstes.datei) == OK:
		_laeuft = naechstes


func _notification(was: int) -> void:
	if was == NOTIFICATION_PREDELETE:
		for b in bauten:
			_wunsch.erase(b)
