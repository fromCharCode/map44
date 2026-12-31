@tool
extends EditorExportPlugin
## Zu jedem großen Bauwerk liegen Gerüst und Teiledatei im Paket (scripts/geruest.gd), das Modell selbst wäre doppelt

const ORT := "res://assets/geruest/"
const BEHALTEN := ["res://assets/models/moderne/fernsehturm.glb"]      # moderne_fern.gd liest das Modell selbst

var _weg := 0


func _get_name() -> String:
	return "Gerüste"


func _export_begin(_f: PackedStringArray, _d: bool, _p: String, _fl: int) -> void:
	_weg = 0


func _export_file(pfad: String, _typ: String, _f: PackedStringArray) -> void:
	if not pfad.ends_with(".glb") or pfad in BEHALTEN:
		return
	var name := ORT + pfad.trim_prefix("res://assets/models/").trim_suffix(".glb").replace("/", "__")
	if not FileAccess.file_exists(name + ".scn"):
		return
	if FileAccess.get_file_as_string(name + ".md5") != FileAccess.get_md5(pfad):
		push_error("Gerüst veraltet, scripts/dev/geruest_bauen.gd ausführen: " + pfad)
		return
	skip()
	_weg += 1


func _export_end() -> void:
	print("Gerüste: %d Modelle durch Gerüst und Teiledatei ersetzt" % _weg)
	if _weg == 0:
		push_error("Keine Gerüste im Paket, vorher scripts/dev/geruest_bauen.gd ausführen")
