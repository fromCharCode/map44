class_name Geruest
## Bauwerke in zwei Dateien: Das Gerüst enthält Fernstufen und Platzhalter (netzplatz.gd), die Teiledatei die Netze der Einzelteile. Der
## Kachelbau lädt nur das Gerüst. Vorher gingen für die Altstadt 83 000 Grafikpuffer mit knapp 3 GB zur Grafikkarte und wurden gleich
## wieder verworfen (nahbau.gd), unter Vulkan stand das Bild dabei immer wieder für Zehntelsekunden.
## scripts/dev/geruest_bauen.gd erzeugt beide Dateien. Fehlen sie oder ist das Modell neuer, gilt das Modell selbst.

const ORT := "res://assets/geruest/"
const ORDNER := ["altstadt", "neustadt", "moderne", "kirchen", "pillnitz", "landmarks"]

# Häuser mit Sammeldatei (haus_sammel.gd): Mittel- und Fernstufe kommen von dort, das Modell braucht nur seine Nahstufe. Sonst gingen für eine
# Blasewitzer Kachel 26 000 Grafikpuffer umsonst hin und zurück
const HAEUSER := "blasewitz"

static var _stand := {}             # Modelldatei -> taugt das Gerüst?
static var _sperre := Mutex.new()


static func name_von(datei: String) -> String:
	return ORT + datei.trim_prefix("res://assets/models/").trim_suffix(".glb").replace("/", "__")


static func teile_datei(datei: String) -> String:
	return name_von(datei) + ".teile.res"


## Gibt es das Modell, als Datei oder (im fertigen Spiel) nur noch als Gerüst?
static func da(datei: String) -> bool:
	datei = datei.simplify_path()
	return ResourceLoader.exists(datei) or ResourceLoader.exists(name_von(datei) + ".scn")


## Datei, aus der ein Haus aus HAEUSER zu laden ist
static func haus(datei: String) -> String:
	datei = datei.simplify_path()
	return name_von(datei) + ".scn" if _gilt(datei) else datei


## Wie load(datei).instantiate()
static func szene(datei: String) -> Node3D:
	datei = datei.simplify_path()
	if not _gilt(datei):
		return (load(datei) as PackedScene).instantiate() as Node3D
	var root := (load(name_von(datei) + ".scn") as PackedScene).instantiate() as Node3D
	root.scene_file_path = datei
	root.set_meta(&"geruest", true)
	return root


static func _gilt(datei: String) -> bool:
	_sperre.lock()
	if not _stand.has(datei):
		var ok := ResourceLoader.exists(name_von(datei) + ".scn") and not OS.has_environment("MAP44_OHNE_GERUEST")
		if ok and OS.has_feature("editor") and FileAccess.get_file_as_string(name_von(datei) + ".md5") != FileAccess.get_md5(datei):
			push_warning("Gerüst veraltet, scripts/dev/geruest_bauen.gd ausführen: " + datei)
			ok = false
		_stand[datei] = ok
	var r: bool = _stand[datei]
	_sperre.unlock()
	return r


## Platzhalter, die nicht unter nahbau.gd fallen, sofort durch ihr Netz ersetzen: Es darf nie ein Teil fehlen
static func nachholen(root: Node3D) -> int:
	var n := 0
	var netze := {}
	for k in root.find_children("*", "GeometryInstance3D", true, false):
		var mi := k as MeshInstance3D
		var mm := (k as MultiMeshInstance3D).multimesh if k is MultiMeshInstance3D else null
		var p := (mi.mesh if mi != null else (mm.mesh if mm != null else null)) as Netzplatz
		if p == null:
			continue
		if netze.is_empty():
			netze = (load(teile_datei(p.datei)) as Resource).get_meta("netze")
		var stoffe: Array = []
		if mi != null:
			for i in mi.get_surface_override_material_count():
				stoffe.append(mi.get_surface_override_material(i))
			mi.mesh = netze[p.kennung]
			for i in stoffe.size():
				mi.set_surface_override_material(i, stoffe[i])
		else:
			mm.mesh = netze[p.kennung]
		n += 1
	return n
