extends SceneTree
## Passen die Schadensfassungen zu den Fahrzeugmodellen (Entwickler, ohne Bild)? Verglichen wird die Prüfsumme des Ausgangsmodells,
## die der Bau in „source“ ablegt. Das Spiel selbst vergleicht nur den Umriss: Ändert sich am Wagen etwas innerhalb dieses Umrisses,
## setzt es beim ersten Treffer ohne Meldung die ältere Fassung ein.
##   godot --headless --path . -s res://scripts/dev/damage_sets.gd [-- --modelle=<Ordner assets/models einer anderen Kopie>]
## --modelle hält die Fassungen dieser Kopie gegen die Wagen eines anderen Stands: vor dem Zusammenführen zweier Zweige.
## Rückgabe 1, sobald eine Fassung veraltet ist oder fehlt. crash_paths.gd nennt dieselben Namen am Ende seines Laufs, wertet sie dort
## aber nicht als Fehler: Zwischen einem Umbau der Wagen und dem Bau ihrer Fassungen ist das der normale Zustand.

const MODELS := "res://assets/models/"
const SETS := MODELS + "cars/damage/"
const UNUSED := ["hatchback", "sedan", "van", "citycar", "taxi_player"]      # Altbestand ohne Schadensfassung, beult über das eigene Netz


func _initialize() -> void:
	var bad := 0
	var from := MODELS
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--modelle="):
			from = a.substr(10).trim_suffix("/") + "/"
	for r: Array in check(from):
		bad += int(r[1] != "aktuell")
		print("FASSUNG %-22s %s" % r)
	print("URTEIL %d Schadensfassungen passen nicht zum Modell" % bad)
	quit(1 if bad > 0 else 0)


## [[Modell, „aktuell“ | „VERALTET“ | „FEHLT“]]
static func check(from := MODELS) -> Array:
	var out: Array = []
	var cars := from + "cars/"
	var bus: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(SETS + "glass_bus.json"))
	for f in DirAccess.get_files_at(cars):
		var nm := f.get_basename()
		if f.get_extension() != "glb" or nm in UNUSED:
			continue
		if nm.begins_with("bus_") or nm.begins_with("lkw_"):                  # beulen über ihr Originalnetz, vermessen ist nur die Außenhaut
			out.append([nm, _state(cars + f, bus.get(f, {}))])
			continue
		var js := SETS + nm + ".json"
		var ok := FileAccess.file_exists(js) and FileAccess.file_exists(SETS + f)
		out.append([nm, _state(cars + f, JSON.parse_string(FileAccess.get_file_as_string(js)) if ok else {})])
	var trams := {}
	for k: String in bus:
		if k.contains(":"):
			trams[k.get_slice(":", 0)] = bus[k]
	for f: String in trams:
		out.append([f.get_basename(), _state(from + "props/" + f, trams[f])])
	return out


static func stale() -> PackedStringArray:
	var out := PackedStringArray()
	for r: Array in check():
		if r[1] != "aktuell":
			out.append(r[0])
	return out


static func _state(path: String, meta: Dictionary) -> String:
	if meta.is_empty() or not FileAccess.file_exists(path):
		return "FEHLT"
	var h := HashingContext.new()
	h.start(HashingContext.HASH_SHA1)
	h.update(FileAccess.get_file_as_bytes(path))
	return "aktuell" if h.finish().hex_encode() == meta.get("source", "") else "VERALTET"
