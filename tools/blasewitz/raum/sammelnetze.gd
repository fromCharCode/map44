extends SceneTree
## Rechnet die Sammelnetze der Blasewitzer Häuser (godot/scripts/haus_sammel.gd): je Haus und Stufe wenige Flächen statt einer je Werkstoff. Liest die importierten Modelle, ändert sie nicht und schreibt <Haus>.sammel.res daneben. Nur geänderte Häuser werden neu gerechnet.
##
##     godot --headless --path <kopie>/godot --script <kopie>/tools/blasewitz/raum/sammelnetze.gd [-- pruefen | -- alles]
##
## Vorher muss der Import gelaufen sein. pruefen: nur melden, was fehlt oder veraltet ist. alles: jede Datei neu rechnen.
## Kopflos hält Godot die Netzdaten im Hauptspeicher, das Auslesen kostet hier also nichts. Es muss aber im Hauptfaden geschehen: Arbeitsfäden warten
## dabei auf ihn. Lesen und Schreiben laufen deshalb hier, nur das Zusammenlegen auf allen Kernen.

const SAMMEL := preload("res://scripts/haus_sammel.gd")
const DIR := "res://assets/models/blasewitz/"
const VILLEN := preload("res://scripts/blasewitz_villen.gd")
const PLATZ := preload("res://scripts/blasewitz_platz.gd")
const ILGEN := preload("res://scripts/blasewitz_ilgen.gd")

var _liste: Array = []                                  # [GLB, Prüfsumme]
var _fehler := PackedStringArray()
var _meldung: Array = []                                # je Haus: "" oder Fehler
var _roh: Array = []                                    # je Haus: {Stufe: [[Felder der Fläche, Nummer des Werkstoffs, Gruppe, zeigt beide Seiten, Platz in der Zeichenfolge]]}, später {Stufe: {Gruppe: Felder}}
var _dateien: Array = []


func _initialize() -> void:
	var t0 := Time.get_ticks_msec()
	var leer := ImageTexture.create_from_image(Image.create(4, 4, false, Image.FORMAT_L8))
	PLATZ.werkstoffe(leer)
	ILGEN.werkstoffe(leer)
	if SAMMEL._bauen().is_empty():
		print("SAMMELNETZE ABBRUCH: landmark_stone.gdshader passt nicht mehr zu haus_sammel.gd")
		quit(1)
		return
	var wahl := OS.get_cmdline_user_args()
	var zahl := {"aktuell": 0, "neu": 0, "gelöscht": 0, "fehlerhaft": 0}
	for d in DirAccess.get_directories_at(DIR):
		if not FileAccess.file_exists(DIR + d + "/modelle.json"):       # nur Häuser, die blasewitz_villen.gd setzt
			continue
		for f in DirAccess.get_files_at(DIR + d):
			var p := DIR + d + "/" + f
			if f.ends_with(SAMMEL.ENDUNG) and not FileAccess.file_exists(p.trim_suffix(SAMMEL.ENDUNG) + ".glb"):
				zahl["gelöscht"] += 1
				print("ohne Modell: ", p)
				if not "pruefen" in wahl:
					DirAccess.remove_absolute(p)
			if not f.ends_with(".glb"):
				continue
			var md5 := SAMMEL.import_md5(p)
			if md5 != FileAccess.get_md5(p):
				zahl["fehlerhaft"] += 1
				print("FEHLER, Import fehlt oder ist veraltet: ", p)
				_fehler.append(p.trim_prefix(DIR) + ": Import fehlt oder ist veraltet")
				continue
			var z := p.trim_suffix(".glb") + SAMMEL.ENDUNG
			var da: Resource = ResourceLoader.load(z, "", ResourceLoader.CACHE_MODE_IGNORE) if FileAccess.file_exists(z) else null
			if da != null and da.get_meta("md5", "") == md5 and int(da.get_meta("fassung", 0)) == SAMMEL.FASSUNG and not "alles" in wahl:
				zahl["aktuell"] += 1
				continue
			_liste.append([p, md5])
	if "pruefen" in wahl:
		for e: Array in _liste:
			print("fehlt oder veraltet: ", e[0])
		var namen := _liste.slice(0, 5).map(func(e: Array) -> String: return String(e[0]).trim_prefix(DIR))
		print("SAMMELNETZE geprüft: aktuell %d, fehlt oder veraltet %d%s, ohne Modell %d, fehlerhaft %d%s" % [zahl["aktuell"], _liste.size(),
			" (%s)" % ", ".join(namen) if not namen.is_empty() else "", zahl["gelöscht"], zahl["fehlerhaft"], " (%s)" % "; ".join(_fehler) if not _fehler.is_empty() else ""])
		quit(1 if _liste.size() + zahl["gelöscht"] + zahl["fehlerhaft"] > 0 else 0)
		return
	_meldung.resize(_liste.size())
	_roh.resize(_liste.size())
	_dateien.resize(_liste.size())
	for i in _liste.size():
		_lesen(i)
	if not _liste.is_empty():
		WorkerThreadPool.wait_for_group_task_completion(WorkerThreadPool.add_group_task(_rechnen, _liste.size(), -1, true))
	for i in _liste.size():
		_schreiben(i)
	for i in _liste.size():
		if _meldung[i] == "":
			zahl["neu"] += 1
		else:
			zahl["fehlerhaft"] += 1
	for i in _liste.size():
		if _meldung[i] != "":
			_fehler.append("%s: %s" % [String(_liste[i][0]).trim_prefix(DIR), _meldung[i]])
	print("SAMMELNETZE neu %d, aktuell %d, gelöscht %d, fehlerhaft %d%s, %.1f s" % [zahl["neu"], zahl["aktuell"], zahl["gelöscht"], zahl["fehlerhaft"], " (%s)" % "; ".join(_fehler) if not _fehler.is_empty() else "", (Time.get_ticks_msec() - t0) / 1000.0])
	quit(1 if zahl["fehlerhaft"] > 0 else 0)


func _lesen(nr: int) -> void:
	var pfad: String = _liste[nr][0]
	var szene := load(pfad) as PackedScene
	if szene == null:
		_meldung[nr] = "lässt sich nicht laden"
		return
	_meldung[nr] = ""
	var root := szene.instantiate()
	var netze := {}
	var namen := {}                                     # in derselben Reihenfolge wie in blasewitz_villen.gd
	for n: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		for i in n.mesh.get_surface_count():
			if n.mesh.surface_get_material(i) != null:
				namen[String(n.mesh.surface_get_material(i).resource_name)] = true
		var st := String(n.name).rsplit("_", true, 1)[1]
		if st in SAMMEL.STUFEN or st == "kollision":
			if netze.has(st) or n.transform != Transform3D.IDENTITY:
				_meldung[nr] = "mehrere Teile oder verschobener Knoten"
			netze[st] = n.mesh
	root.free()
	if netze.size() != SAMMEL.STUFEN.size() + 1:
		_meldung[nr] = "Stufe fehlt"
	if _meldung[nr] != "":
		return
	var stoffe := PackedStringArray()
	_roh[nr] = {}
	VILLEN.werkstoffe(namen.keys())
	var folge := StadtteilBauten._mats.keys()
	for st: String in SAMMEL.STUFEN:
		var m: ArrayMesh = netze[st]
		var flaechen := []
		for i in m.get_surface_count():
			var nm := String(m.surface_get_material(i).resource_name)
			if not StadtteilBauten._mats.has(nm):
				_meldung[nr] = "Werkstoff %s unbekannt" % nm
				return
			var mat: Material = StadtteilBauten._mats[nm]
			var stein := mat is ShaderMaterial and nm != "GlasHaus"
			if SAMMEL._zeile(mat).is_empty():
				flaechen.append([m.surface_get_arrays(i), 0, nm, stein, 0])
				continue
			if not nm in stoffe:
				stoffe.append(nm)
			flaechen.append([m.surface_get_arrays(i), stoffe.find(nm), "Stein" if stein and st != "fern" else "Sammel", stein, folge.find(nm)])
		# Liegen Flächen genau in einer Ebene, ist die zuletzt gezeichnete zu sehen. Einzelne Flächen ordnet Godot nach Shader und
		# Werkstoff in der Reihenfolge, in der sie angelegt wurden. Im Sammelnetz gilt dieselbe Folge, sonst spränge das Bild beim Wechsel der Stufe
		flaechen.sort_custom(func(a: Array, b: Array) -> bool: return a[4] < b[4] if a[3] == b[3] else b[3])
		_roh[nr][st] = flaechen
	if stoffe.size() > 255:
		_meldung[nr] = "mehr als 255 Werkstoffe"
		return
	var datei := Resource.new()
	datei.set_meta("stoffe", stoffe)
	datei.set_meta("fassung", SAMMEL.FASSUNG)
	datei.set_meta("md5", _liste[nr][1])
	var reihe := {}                                     # Reihenfolge wie in haus_sammel.gd
	for st: String in SAMMEL.STUFEN + ["kollision"]:
		reihe[st] = netze[st]
	datei.set_meta("abdruck", SAMMEL.abdruck(reihe))
	datei.set_meta("kollision", (netze["kollision"] as Mesh).get_faces())
	_dateien[nr] = datei


func _rechnen(nr: int) -> void:
	if _meldung[nr] != "":
		return
	for st: String in SAMMEL.STUFEN:
		var gruppen := {"Stein": [], "Sammel": []}
		for f: Array in _roh[nr][st]:
			if f[2] == "Sammel" and f[3]:
				_gegenflaechen(f[0])
			if not gruppen.has(f[2]):
				gruppen[f[2]] = []
			gruppen[f[2]].append(f)
		for g: String in gruppen:
			gruppen[g] = _sammeln(gruppen[g])
		_roh[nr][st] = gruppen


## Der Steinshader zeigt beide Seiten einer Fläche, glatte Werkstoffe nur die Vorderseite. Das Sammelnetz zeigt nur Vorderseiten, sonst schlügen die Rückseiten
## von Pfosten und Leisten durch die Flächen, auf denen sie stehen. Stein bekommt deshalb in der Fernstufe zu jedem Dreieck die Gegenfläche dazu
func _gegenflaechen(q: Array) -> void:
	# Gepackte Felder werden beim Herausnehmen kopiert, deshalb am Ende zurückschreiben
	var ort: PackedVector3Array = q[Mesh.ARRAY_VERTEX]
	var norm: PackedVector3Array = q[Mesh.ARRAY_NORMAL]
	var index: PackedInt32Array = q[Mesh.ARRAY_INDEX]
	var ecken := ort.size()
	var zahl := index.size()
	for i in ecken:
		norm.append(-norm[i])
	for k in range(0, zahl, 3):
		index.append_array(PackedInt32Array([index[k] + ecken, index[k + 2] + ecken, index[k + 1] + ecken]))
	ort.append_array(ort.duplicate())
	q[Mesh.ARRAY_VERTEX] = ort
	q[Mesh.ARRAY_NORMAL] = norm
	q[Mesh.ARRAY_INDEX] = index
	for f: int in [Mesh.ARRAY_COLOR, Mesh.ARRAY_TEX_UV]:
		var w: Variant = q[f]
		w.append_array(w.duplicate())
		q[f] = w


func _schreiben(nr: int) -> void:
	if _meldung[nr] != "":
		return
	for st: String in SAMMEL.STUFEN:
		var neu := ArrayMesh.new()
		var schatten := ArrayMesh.new()
		for g: String in _roh[nr][st]:
			var a: Array = _roh[nr][st][g]
			if a.is_empty():
				continue
			# Lagen ungekürzt: Die Kurzform rundet auf die Hülle der Fläche, hier also auf das ganze Haus statt auf den einzelnen Werkstoff. In den Modellen
			# liegen manche Flächen weniger als einen Millimeter auseinander, mit der gröberen Rundung lägen dort andere vorn als in der Nahstufe
			var form := 0
			if g in SAMMEL.FLAECHEN:
				form |= Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT
			else:
				a[0][Mesh.ARRAY_CUSTOM0] = null
			neu.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a[0], [], {}, form)
			neu.surface_set_name(neu.get_surface_count() - 1, g)
			schatten.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a[1])
		neu.shadow_mesh = schatten
		_dateien[nr].set_meta(st, neu)
	_roh[nr] = null
	var fehler := ResourceSaver.save(_dateien[nr], String(_liste[nr][0]).trim_suffix(".glb") + SAMMEL.ENDUNG, ResourceSaver.FLAG_COMPRESS)
	_dateien[nr] = null
	if fehler != OK:
		_meldung[nr] = "nicht geschrieben (%d)" % fehler


## Hängt Flächen aneinander: [Felder des Netzes, Felder des Netzes für Tiefe und Schatten], leer ohne Fläche
func _sammeln(flaechen: Array) -> Array:
	if flaechen.is_empty():
		return []
	var ort := PackedVector3Array()
	var norm := PackedVector3Array()
	var farbe := PackedColorArray()
	var uv := PackedVector2Array()
	var stoff := PackedByteArray()
	var index := PackedInt32Array()
	for f: Array in flaechen:
		var q: Array = f[0]
		var ab := ort.size()
		ort.append_array(q[Mesh.ARRAY_VERTEX])
		norm.append_array(q[Mesh.ARRAY_NORMAL])
		farbe.append_array(q[Mesh.ARRAY_COLOR])
		uv.append_array(q[Mesh.ARRAY_TEX_UV])
		var z := PackedByteArray()
		z.resize((ort.size() - ab) * 4)
		z.fill(f[1])
		stoff.append_array(z)
		for k: int in q[Mesh.ARRAY_INDEX]:
			index.append(k + ab)
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = ort
	a[Mesh.ARRAY_NORMAL] = norm
	a[Mesh.ARRAY_COLOR] = farbe
	a[Mesh.ARRAY_TEX_UV] = uv
	a[Mesh.ARRAY_CUSTOM0] = stoff
	a[Mesh.ARRAY_INDEX] = index
	# Netz für Tiefe und Schatten: nur Lagen, gleiche Ecken einmal
	var nummer := {}
	var orte := PackedVector3Array()
	var neuer := PackedInt32Array()
	neuer.resize(ort.size())
	for k in ort.size():
		var n: int = nummer.get(ort[k], -1)
		if n < 0:
			n = orte.size()
			nummer[ort[k]] = n
			orte.append(ort[k])
		neuer[k] = n
	var si := PackedInt32Array()
	si.resize(index.size())
	for k in index.size():
		si[k] = neuer[index[k]]
	var s := []
	s.resize(Mesh.ARRAY_MAX)
	s[Mesh.ARRAY_VERTEX] = orte
	s[Mesh.ARRAY_INDEX] = si
	return [a, s]
