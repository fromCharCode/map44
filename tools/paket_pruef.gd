extends SceneTree
## Prüft ein fertiges Spielpaket: Jeder Werkstoff aus res://assets/materials muss dort dieselben Werte haben wie im Projekt.
## Beim Export ohne Fenster gingen bis 0.6.0 alle Werte der .tres-Werkstoffe verloren (Blaues Wunder grau statt blau).
##   godot --headless --path godot --script ../tools/paket_pruef.gd -- --soll=<datei.json>                      Sollwerte aus dem Projekt schreiben
##   godot --headless --main-pack <Dresden.pck> --script tools/paket_pruef.gd -- --ist=<datei.json>             Paket dagegen prüfen (Ende 1 bei Abweichung)

const ORDNER := "res://assets/materials/"


func _init() -> void:
	var soll := ""
	var ist := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--soll="):
			soll = a.trim_prefix("--soll=")
		elif a.begins_with("--ist="):
			ist = a.trim_prefix("--ist=")
	if soll != "":
		var werte := {}
		for f in DirAccess.get_files_at(ORDNER):
			if f.get_extension() == "tres":
				werte[f] = _werte(ORDNER + f)
		FileAccess.open(soll, FileAccess.WRITE).store_string(JSON.stringify(werte, "\t"))
		print("Sollwerte: %d Werkstoffe" % werte.size())
		quit(0 if werte.size() > 0 else 1)
		return
	var erwartet: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ist))
	var falsch := 0
	for f: String in erwartet:
		var da := _werte(ORDNER + f)
		for k: String in erwartet[f]:
			if da.get(k, "fehlt") != erwartet[f][k]:
				falsch += 1
				print("FALSCH %s %s: %s statt %s" % [f, k, da.get(k, "fehlt"), erwartet[f][k]])
	print("Paketprüfung: %d Werkstoffe, %d falsche Werte" % [erwartet.size(), falsch])
	quit(1 if falsch > 0 or erwartet.is_empty() else 0)


static func _werte(pfad: String) -> Dictionary:
	var m := load(pfad) as ShaderMaterial
	var aus := {}
	if m == null or m.shader == null:
		return aus
	aus["shader"] = m.shader.resource_path
	for t in RegEx.create_from_string("(?m)^[ \\t]*uniform[ \\t]+\\w+[ \\t]+(\\w+)").search_all(m.shader.code):
		var w: Variant = m.get_shader_parameter(t.get_string(1))
		if w is Texture2D:
			w = (w as Texture2D).resource_path
		if w != null:
			aus[t.get_string(1)] = var_to_str(w)
	return aus
